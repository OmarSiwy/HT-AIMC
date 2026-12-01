"""Cross-checks of the forward path (register -> forwarding buffer -> wire -> next register), changed sta.py / dflow.py. python3 xcheck2.py OUT.json
(a) ABC stime on a mapped one-buffer netlist (inv_2 driver, set_load = wire + pin) against sta.py's table lookups. ABC times combinational logic with a lumped load only: no flop clk-to-q, no wire R, no setup.
(b) ngspice on the whole path, kit transistor netlists without layout parasitics, wire as 10 RC sections, against the STA's clk-to-D arrival (setup excluded)."""
import os, sys, re, json, subprocess, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dflow as DF, sta as S, syn
spec = importlib.util.spec_from_file_location('kitflow', os.path.join(HERE, '..', '..', 'flow', 'flow.py')); KF = importlib.util.module_from_spec(spec); spec.loader.exec_module(KF)
from pathlib import Path
LIB, SC = Path(syn.PDK) / 'libs.tech/ngspice/sky130.lib.spice', open(syn.PDK + '/libs.ref/sky130_fd_sc_hd/spice/sky130_fd_sc_hd.spice').read()
P = 'sky130_fd_sc_hd__'
def arc(l, cell, o, sl, cl, inv):
    """worst-edge (delay, slew) by input edge: list for output rise, fall, from the input slews of the edge that causes it"""
    t = l.cells[P + cell]['pins'][o]['arcs'][0]['t']
    i = (1, 0) if inv else (0, 1)
    return [(S.flut(t[k], sl[j], cl), S.flut(t[q], sl[j], cl)) for k, q, j in (('cell_rise', 'rise_transition', i[0]), ('cell_fall', 'fall_transition', i[1]))]
def abc(corner, buf, load_fF):
    lib = syn.trimmed(corner, 0.0); b = os.path.join(S.SCR, f'xc2_{corner}_{buf}')
    open(b + '.v', 'w').write(f'module m (a, y); input a; output y; {P}{buf} u (.A(a), .X(y)); endmodule\n')
    open(b + '.constr', 'w').write(f'set_driving_cell {P}inv_2\nset_load {load_fF}\n')
    o = subprocess.run(['yosys-abc', '-c', f'read_lib {lib}; read_constr {b}.constr; read -m {b}.v; topo; stime -p'], capture_output=True, text=True, timeout=300)
    m = re.findall(r'Delay\s*=\s*([\d.]+)\s*ps', o.stdout)
    assert m, o.stdout[-800:] + o.stderr[-400:]
    return float(m[-1])
def sub(c):
    return re.search(r'\.subckt %s%s .*?\n\.ends' % (P, c), SC, re.S).group(0), re.search(r'\.subckt %s%s (.*)' % (P, c), SC).group(1).split()
def spice(sec, T, V, buf, L_um, pin_fF, edge):
    d = ['* fwd', KF.section_text(LIB, sec)]
    ff, fp = sub('dfxtp_2'); b, bp = sub(buf); d += [ff, b]
    m = dict(VPWR='vdd', VPB='vdd', VGND='0', VNB='0')
    d += [f'Vdd vdd 0 {V}', f'Vck ck 0 pulse(0 {V} 4n 0.166n 0.166n 9.8n 20n)', f'Vd d 0 ' + (f'pwl(0 0 14n 0 14.1n {V})' if edge == 'rise' else f'pwl(0 {V} 14n {V} 14.1n 0)'),
          'X1 ' + ' '.join(dict(m, CLK='ck', D='d', Q='q')[p] for p in fp) + f' {P}dfxtp_2', 'X2 ' + ' '.join(dict(m, A='q', X='w0')[p] for p in bp) + f' {P}{buf}']
    n, cs, rs = 10, DF.C_UM * L_um * 1e3 / 10, DF.R_UM * 1e3 * L_um / 10
    for i in range(n):
        d += [f'R{i} w{i} w{i + 1} {rs}', f'C{i}a w{i} 0 {cs / 2}f', f'C{i}b w{i + 1} 0 {cs / 2}f']
    d += [f'Cp w{n} 0 {pin_fF}f', f'.temp {T}', '.tran 2p 34n', '.control', 'run', f'meas tran td trig v(ck) val={V / 2} rise=2 targ v(w{n}) val={V / 2} {edge}=LAST', '.endc', '.end']
    f = os.path.join(S.SCR, f'xc2_{sec}_{buf}_{edge}.sp'); open(f, 'w').write('\n'.join(d))
    subprocess.run(['ngspice', '-b', '-o', f + '.log', f], capture_output=True, timeout=600)
    v = re.search(r'td\s*=\s*([-\d.e+]+)', open(f + '.log').read())
    assert v, open(f + '.log').read()[-600:]
    return float(v.group(1)) * 1e12
if __name__ == '__main__':
    R = dict(abc=[], spice=[])
    for corner in ('tt_25', 'ss_m40'):
        l = DF.lib(corner)
        for buf in ('buf_1', 'buf_2', 'buf_4', 'buf_6', 'buf_8'):
            for cl in (50.0, 120.0):
                ci = l.cells[P + buf]['pins']['A']['cap']
                a = arc(l, 'inv_2', 'Y', (0.0, 0.0), ci, True)
                b = arc(l, buf, 'X', (a[0][1], a[1][1]), cl / 1e3, False)
                mine = 1e3 * max(a[0][0] + b[0][0], a[1][0] + b[1][0]); ab = abc(corner, buf, cl)
                R['abc'].append(dict(corner=corner, buf=buf, load_fF=cl, abc_ps=ab, sta_ps=mine)); print('ABC', corner, buf, cl, 'abc %.1f sta %.1f (%+.1f %%)' % (ab, mine, 100 * (mine / ab - 1)), flush=True)
    for corner, sec, T, V in (('tt_25', 'tt', 25, 1.8), ('ss_m40', 'ss', -40, 1.6)):
        l = DF.lib(corner)
        for buf, L in (('buf_4', 486.0), ('buf_8', 486.0)):
            cl, pin = DF.C_UM * L + 0.0017, 0.0017
            ci = l.cells[P + buf]['pins']['A']['cap']
            t = [x['t'] for x in l.cells[P + 'dfxtp_2']['pins']['Q']['arcs'] if x['type'] == 'rising_edge'][0]
            q = [(S.flut(t[k], 0.1, ci), S.flut(t[s], 0.1, ci)) for k, s in (('cell_rise', 'rise_transition'), ('cell_fall', 'fall_transition'))]
            b = arc(l, buf, 'X', (q[0][1], q[1][1]), cl, False)
            rc = 0.69 * 0.5 * DF.R_UM * L * cl
            for e, name in ((0, 'rise'), (1, 'fall')):
                mine, sp = 1e3 * (q[e][0] + b[e][0] + rc), spice(sec, T, V, buf, L, pin * 1e3, name)
                R['spice'].append(dict(corner=corner, buf=buf, edge=name, wire_um=L, sta_ps=mine, spice_ps=sp)); print('SPICE', corner, buf, name, 'sta %.0f spice %.0f (sta %+.0f %%), wire RC term %.0f ps' % (mine, sp, 100 * (mine / sp - 1), 1e3 * rc), flush=True)
    json.dump(R, open(sys.argv[1], 'w'), indent=1)
