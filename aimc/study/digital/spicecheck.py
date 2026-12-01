"""Liberty against transistors (kit SPICE netlists, ngspice, single section include): leakage over all input states, and energy + delay of a switching cell.
python3 spicecheck.py OUT.json. Cells with few states only; one ngspice process at a time."""
import os, re, sys, json, itertools, subprocess
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[0] = os.path.join(HERE, '..', '..', 'flow')
from flow import section_text          # flow/flow.py
import importlib.util
spec = importlib.util.spec_from_file_location('dsta', os.path.join(HERE, 'sta.py')); S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
PDK = Path(os.environ['PDK_ROOT']) / 'sky130A'
LIB = PDK / 'libs.tech/ngspice/sky130.lib.spice'
SC = (PDK / 'libs.ref/sky130_fd_sc_hd/spice/sky130_fd_sc_hd.spice').read_text()
LD = PDK / 'libs.ref/sky130_fd_sc_hd/lib'
def lib(n): return S.Lib(str(LD / f'sky130_fd_sc_hd__{n}.lib'))
def sub(c):
    m = re.search(r'\.subckt sky130_fd_sc_hd__%s (.*?)\n(.*?)\n\.ends' % re.escape(c), SC, re.S)
    return m.group(0), m.group(1).split()
def ng(name, deck):
    f = os.path.join(S.SCR, name + '.sp'); open(f, 'w').write(deck)
    subprocess.run(['ngspice', '-b', '-o', f + '.log', f], capture_output=True, timeout=900)
    return open(f + '.log').read()
def val(log, k):
    m = re.search(r'%s\s*=\s*([-+\d.e]+)' % re.escape(k), log, re.I)
    assert m, log[-1500:]
    return float(m.group(1))

LEAK = {'inv_1': ['A'], 'nand2_1': ['A', 'B'], 'nor2_1': ['A', 'B'], 'xnor2_1': ['A', 'B'], 'maj3_1': ['A', 'B', 'C'], 'fa_1': ['A', 'B', 'CIN'], 'buf_4': ['A']}
def leak(sec, T, V):
    d, names = ['* leak', section_text(LIB, sec)], []
    for c, inp in LEAK.items():
        t, ports = sub(c); d.append(t)
        for st in itertools.product('01', repeat=len(inp)):
            k = c.replace('_', '') + 's' + ''.join(st)
            con = [('vh' if st[inp.index(p)] == '1' else '0') if p in inp else 'n' + k if p in ('VPWR', 'VPB') else '0' if p in ('VGND', 'VNB') else f'o{k}{p.lower()}' for p in ports]
            d += [f'X{k} {" ".join(con)} sky130_fd_sc_hd__{c}', f'V{k} n{k} 0 {V}']
            names.append((c, k))
    d += [f'Vh vh 0 {V}', f'.temp {T}', '.options gmin=1e-15 abstol=1e-16', '.control', 'op'] + [f'print i(v{k})' for _, k in names] + ['.endc', '.end']
    log = ng(f'lk_{sec}_{T}_{V}', '\n'.join(d))
    r = {}
    for c, k in names:
        r.setdefault(c, []).append(-val(log, f'i(v{k})') * V)
    return {c: 1e9 * sum(v) / len(v) for c, v in r.items()}

# one toggling input, the other inputs held so that the output toggles
SW = [('xnor2_1', 'A', {'B': 0}, 'Y'), ('maj3_1', 'A', {'B': 1, 'C': 0}, 'X'), ('nand2_1', 'A', {'B': 1}, 'Y'), ('buf_4', 'A', {}, 'X'), ('fa_1', 'A', {'B': 0, 'CIN': 1}, 'COUT')]
def switch(sec, T, V, cell, pin, hold, out, cl_fF, slew):
    """average supply energy per output edge (fJ) without the load's C V^2 / 2, and the two 50 % delays (ps); input ramp 20-80 % time = slew (ns)"""
    t, ports = sub(cell)
    con = ['in' if p == pin else ('vdd' if hold[p] else '0') if p in hold else 'vdd' if p in ('VPWR', 'VPB') else '0' if p in ('VGND', 'VNB') else p.lower() for p in ports]
    tr = slew / 0.6
    o = out.lower()
    loads = [f'C{p} {p.lower()} 0 {cl_fF}f' for p in ports if p not in hold and p != pin and p not in ('VPWR', 'VPB', 'VGND', 'VNB')]
    P = 12
    d = ['* sw', section_text(LIB, sec), t, f'Vdd vdd 0 {V}', f'Vin in 0 pulse(0 {V} 2n {tr}n {tr}n {P/2 - tr}n {P}n)', f'X1 {" ".join(con)} sky130_fd_sc_hd__{cell}'] + loads + \
        [f'.temp {T}', '.options reltol=1e-4', f'.tran 2p {2 * P + 2}n', '.control', 'run', f'meas tran q integ i(vdd) from={P + 1}n to={2 * P + 1}n',
         f'meas tran d1 trig v(in) val={V/2} rise=2 targ v({o}) val={V/2} cross=3', f'meas tran d2 trig v(in) val={V/2} fall=2 targ v({o}) val={V/2} cross=4', '.endc', '.end']
    log = ng(f'sw_{cell}_{sec}', '\n'.join(d))
    e_edge = -val(log, 'q') * V / 2 * 1e15
    return e_edge - 0.5 * len(loads) * cl_fF * V * V, val(log, 'd1') * 1e12, val(log, 'd2') * 1e12

def flop(sec, T, V, toggling):
    """dfxtp_1 supply energy per clock (fJ), 10 fF on Q: D static, or D toggling every clock (then 1/2 C V^2 of Q per clock is taken off)."""
    t, ports = sub('dfxtp_1')
    con = [{'CLK': 'ck', 'D': 'd', 'Q': 'q', 'VPWR': 'vdd', 'VPB': 'vdd', 'VGND': '0', 'VNB': '0'}[p] for p in ports]
    d = ['* ff', section_text(LIB, sec), t, f'Vdd vdd 0 {V}', f'Vck ck 0 pulse(0 {V} 2n 0.166n 0.166n 2.834n 6n)', f'Vd d 0 pulse(0 {V} 5n 0.166n 0.166n 5.834n 12n)' if toggling else 'Vd d 0 0',
         f'X1 {" ".join(con)} sky130_fd_sc_hd__dfxtp_1', 'C1 q 0 10f', f'.temp {T}', '.tran 2p 38n', '.control', 'run', 'meas tran q integ i(vdd) from=13n to=37n', '.endc', '.end']
    return -val(ng(f'ff_{sec}_{int(toggling)}', '\n'.join(d)), 'q') * V / 4 * 1e15 - (0.5 * 10 * V * V if toggling else 0)

if __name__ == '__main__' and sys.argv[1] == 'flop':
    R = {}
    for sec, T, V, ln in [('tt', 25, 1.8, 'tt_025C_1v80'), ('ss', -40, 1.6, 'ss_n40C_1v60')]:
        c = lib(ln).cells['sky130_fd_sc_hd__dfxtp_1']['pins']
        ck = c['CLK']['pw'][0]['t']; q = c['Q']['pw'][0]['t']
        e0 = 1e3 * (S.flut(ck['rise_power'], .1, None) + S.flut(ck['fall_power'], .1, None))
        eq = 1e3 * (S.flut(q['rise_power'], .1, .01) + S.flut(q['fall_power'], .1, .01)) / 2
        R[f'{sec}/{T}/{V}'] = dict(liberty_clk_idle_fJ=e0, liberty_q_edge_internal_fJ=eq, liberty_toggling_total_fJ=e0 + eq, spice_idle_fJ=flop(sec, T, V, False), spice_toggling_fJ=flop(sec, T, V, True))
        print(sec, R[f'{sec}/{T}/{V}'], flush=True)
    json.dump(R, open(sys.argv[2], 'w'), indent=1)
    sys.exit()

if __name__ == '__main__':
    R = dict(leak={}, switch=[])
    for sec, T, V, ln in [('tt', 25, 1.8, 'tt_025C_1v80'), ('ff', 100, 1.95, 'ff_100C_1v95'), ('ff', 125, 1.95, None), ('ff', 125, 1.98, None), ('ss', 100, 1.6, 'ss_100C_1v60')]:
        sp = leak(sec, T, V)
        lb = {c: lib(ln).cells['sky130_fd_sc_hd__' + c]['leak'] for c in LEAK} if ln else {}
        R['leak'][f'{sec}/{T}/{V}'] = dict(spice=sp, liberty=lb)
        print('leak nW', sec, T, V, {c: (round(sp[c], 3), round(lb[c], 3) if lb else None) for c in LEAK}, flush=True)
    for sec, T, V, ln in [('tt', 25, 1.8, 'tt_025C_1v80'), ('ss', -40, 1.6, 'ss_n40C_1v60')]:
        L = lib(ln)
        for cell, pin, hold, out in SW:
            cl, sl = 10.0, 0.1
            e, d1, d2 = switch(sec, T, V, cell, pin, hold, out, cl, sl)
            pins = L.cells['sky130_fd_sc_hd__' + cell]['pins']
            el, dl = 0.0, []
            for p, q in pins.items():
                if q['dir'] != 'output': continue
                pw = [x['t'] for x in q['pw'] if x['rel'] == pin and 'rise_power' in x['t']]
                el += sum((S.flut(x['rise_power'], sl, cl / 1e3) + S.flut(x['fall_power'], sl, cl / 1e3)) / 2 for x in pw) / len(pw) * 1e3
                if p == out:
                    dl = [max(S.flut(a['t'][k], sl, cl / 1e3) for a in q['arcs'] if a['rel'] == pin and k in a['t']) * 1e3 for k in ('cell_rise', 'cell_fall')]
            R['switch'].append(dict(corner=f'{sec}/{T}/{V}', cell=cell, load_fF=cl, spice_fJ=e, liberty_fJ=el, spice_ps=[d1, d2], liberty_ps_rise_fall=dl))
            print(R['switch'][-1], flush=True)
    json.dump(R, open(sys.argv[1], 'w'), indent=1)
