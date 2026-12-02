"""Column of the corrected Free tile: 64 free_cells (32 on line A, 32 on line B with A_i/B_i swapped), line reset TG, 6 bootstrapped samplers per line, C_h.
usage: python3 col.py gen | run [bench-prefix] | report     (gen writes cells and benches; run simulates; report writes col_results.json)"""
import json, math, os, random, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from gen import shcomp, shbench
from cells import m, c, v, b, wctl, free_cell, N, P, NL, PL
import design as D

H = os.path.dirname(os.path.abspath(__file__))
K = D.K
OPT = '.options reltol=1e-6 vntol=1e-9 abstol=1e-15 method=gear maxord=2'
FS = 32*217                                    # full-scale units per line (all x = 31, all |w| = 7)
CPAR = 46.7e-15*K                              # line parasitic: the proposal's 8.7 % shielded-MOM share of the cell caps, so it scales with them
F_SAMP, F_BOOT_CAP, F_RST = round(320*K), 30e-15*K, round(360*K)
CFIN_P = 58.4e-18                              # PMOS slvt gate cap per fin at V_cm, tt27 [sim col_moscap] (the proposal's 67 aF is 15 % high)
NCH_FINS = round(0.9*D.CH/CFIN_P)              # C_h = 90 % static PMOS slvt MOS cap (stands in for the comparator gates too) + 10 % MOM (the CDAC)


def i_src(name, func, p, n): return ('core:bsource', name, {'src': 'I', 'func': func}, {'p': p, 'n': n})
def pwl(pts): return 'pwl(' + ' '.join(f'{t*1e12:.3f}p {x:.6g}' for t, x in pts) + ')'


def steps(t_vals, v0, edge=10e-12):
    """[(t, value)] -> pwl points: holds value until t, then ramps over edge"""
    pts, cur = [(0, v0)], v0
    for t, x in t_vals:
        if x != cur: pts += [(t, cur), (t+edge, x)]; cur = x
    return pwl(pts) if len(pts) > 1 else v0


def cells():
    free_cell('col_cell', cmin=D.CMIN, ksw=1.0)   # the proposal's bottom-plate switch sizes, K x caps
    # Abo-Gray bootstrapped NMOS lvt switch. CK high = track. Boot devices: the proposal's 60 fins x K.
    k = K
    f = lambda x: max(1, round(x*k))
    shcomp('col_boot', 'bootstrapped NMOS lvt sampling switch (Abo-Gray), %d fins, C_boot %.0f fF MOS cap; CK high = track' % (F_SAMP, F_BOOT_CAP*1e15),
           [('CK', 'in'), ('IN', 'inout'), ('OUT', 'inout'), ('VDD', 'inout'), ('VSS', 'inout')],
           [m(NL, 'MS', F_SAMP, 'OUT', 'G', 'IN', 'VSS'),
            m(N, 'MCB', round(F_BOOT_CAP/0.067e-15), 'X', 'T', 'X', 'VSS'),      # C_boot as NMOS slvt MOS cap, gate on the top plate (V_gs = VDD always)
            m(PL, 'MTOP', f(12), 'T', 'G', 'VDD', 'T'),      # hold: charges T to VDD (G = 0); track: off (G = T)
            m(NL, 'MBOT', f(16), 'X', 'GB', 'VSS', 'VSS'),   # hold: bottom plate to 0
            m(NL, 'MIN', f(12), 'X', 'G', 'IN', 'VSS'),      # track: bottom plate to the input
            m(PL, 'MTG', f(16), 'G', 'Z', 'T', 'T'),         # track: top plate onto the switch gate
            m(NL, 'MZ', f(16), 'Z', 'CK', 'VSS', 'VSS'), m(PL, 'MPZ', f(4), 'Z', 'CK', 'VDD', 'VDD'),
            m(NL, 'MG', f(20), 'G', 'GOFF', 'VSS', 'VSS'),   # hold: switch gate to 0 (super-cutoff, V_gs = -V_line)
            # CHANGES to Abo-Gray (found in simulation here; col.md has the numbers):
            # (1) Z is pulled up to T, not only to VDD, at turn-off: a small replica gate G2 (MTG2; MG2 empties it at once) drives MPZ2 (T -> Z), and MG waits for it
            #     (GOFF = NOR(CK, CK delayed 4 inverters)). With Z only at VDD, MTG stays on for V_in > |V_tp| (always: V_cm is 0.3-0.38 V), MG drains C_boot with the
            #     gate, and the bottom plate drags the line down through MIN by up to 10 mV while the switch is still on.
            # (2) MBOT is driven by NOT(G): it holds the bottom plate at 0 while C_boot charges the gate at turn-on (else the bottom plate floats below ground and the
            #     gate creeps up over ~60 ps), and lets go of it only after MIN has opened at turn-off.
            m(PL, 'MTG2', f(1), 'G2', 'Z', 'T', 'T'), m(NL, 'MG2', f(2), 'G2', 'CKB', 'VSS', 'VSS'), m(PL, 'MPZ2', f(4), 'Z', 'G2', 'T', 'T'),
            m(PL, 'MGBP', 2, 'GB', 'G', 'VDD', 'VDD'), m(NL, 'MGBN', 1, 'GB', 'G', 'VSS', 'VSS'),
            m(PL, 'MIP', 6, 'CKB', 'CK', 'VDD', 'VDD'), m(NL, 'MIN2', 3, 'CKB', 'CK', 'VSS', 'VSS'),
            m(PL, 'MD1P', 2, 'C1', 'CKB', 'VDD', 'VDD'), m(NL, 'MD1N', 1, 'C1', 'CKB', 'VSS', 'VSS'), m(PL, 'MD2P', 2, 'C2', 'C1', 'VDD', 'VDD'), m(NL, 'MD2N', 1, 'C2', 'C1', 'VSS', 'VSS'),
            m(PL, 'MD3P', 2, 'C3', 'C2', 'VDD', 'VDD'), m(NL, 'MD3N', 1, 'C3', 'C2', 'VSS', 'VSS'),
            m(PL, 'MO1', 8, 'GO1', 'CK', 'VDD', 'VDD'), m(PL, 'MO2', 8, 'GOFF', 'C3', 'GO1', 'VDD'), m(NL, 'MO3', 2, 'GOFF', 'CK', 'VSS', 'VSS'), m(NL, 'MO4', 2, 'GOFF', 'C3', 'VSS', 'VSS')])
    shcomp('col_rst', 'line reset TG to V_cm, %d N + %d P lvt' % (F_RST, F_RST), [('RST', 'in'), ('RSTB', 'in'), ('LINE', 'inout'), ('VCM', 'inout'), ('VDD', 'inout'), ('VSS', 'inout')],
           [m(NL, 'MN', F_RST, 'LINE', 'RST', 'VCM', 'VSS'), m(PL, 'MP', F_RST, 'LINE', 'RSTB', 'VCM', 'VDD')])
    shcomp('col_ch', 'hold capacitor C_h = %.0f fF: static PMOS slvt MOS cap (%d fins, S=D=B=VDD) + 10 %% MOM' % (D.CH*1e15, NCH_FINS), [('H', 'inout'), ('VDD', 'inout'), ('VSS', 'inout')],
           [m(P, 'MC', NCH_FINS, 'VDD', 'H', 'VDD', 'VDD'), c('CM', f'{0.1*D.CH*1e15:.2f}f', 'H', 'VSS')])
    shcomp('col_chl', 'hold capacitor C_h = %.0f fF, linear (comparison)' % (D.CH*1e15), [('H', 'inout'), ('VDD', 'inout'), ('VSS', 'inout')],
           [c('CM', f'{D.CH*1e15:.2f}f', 'H', 'VSS')])


def moscap_bench(corner):
    """gate cap per fin vs gate voltage: PMOS slvt with S=D=B=VDD (C_h), NMOS slvt with S=D=B=0 (C_boot sees V_gs = VDD)"""
    lib, T, vdd, vcm = D.CORNERS[corner]; tr = 700e-12
    d = [v('VDD', vdd, 'vdd'), v('VG', pwl([(0, 0), (50e-12, 0), (50e-12+tr, vdd), (60e-12+tr, vdd)]), 'g'), v('VG2', pwl([(0, 0), (50e-12, 0), (50e-12+tr, vdd), (60e-12+tr, vdd)]), 'g2'),
         m(P, 'MP', 1000, 'vdd', 'g', 'vdd', 'vdd'), m(N, 'MN', 1000, '0', 'g2', '0', '0')]
    sl = vdd/tr; outs = {}
    for x in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6):
        if x < vdd: tx = 50e-12+tr*x/vdd; outs[f'cp_fin_aF_{int(x*1000)}mV'] = (f'-at(i(VG), {tx*1e12:.2f}p)/{sl:.6g}/1000*1e18', ''); outs[f'cn_fin_aF_{int(x*1000)}mV'] = (f'-at(i(VG2), {tx*1e12:.2f}p)/{sl:.6g}/1000*1e18', '')
    shbench(f'col_moscap_{corner}', 'MOS cap per fin vs gate voltage (PMOS slvt S=D=B=VDD; NMOS slvt S=D=B=0)', d, {corner: (lib, T)}, outs,
            [f'.temp {T}', OPT, f'.tran 0.5p {(70e-12+tr)*1e12:.0f}p'], corner_default=corner)


W_HIST = [0.14, 0.26, 0.21, 0.16, 0.10, 0.06, 0.03, 0.03]


def vectors(n, seed=1):
    """n network-like vectors (64 rows of (x, w)), then the extremes"""
    rnd = random.Random(seed); V = []
    for _ in range(n):
        V.append([(max(-31, min(31, round(rnd.gauss(0, 10)))), rnd.choices(range(8), W_HIST)[0]*rnd.choice((1, -1))) for _ in range(64)])
    A = lambda xa, xb, w=7: [(xa, w)]*32 + [(xb, w)]*32
    V += [A(31, 31), A(-31, -31), A(31, 0), A(-31, 0), A(0, 31), A(31, -31), A(0, 0), A(31, 31, -7)]   # +FS, -FS, A only, A only -, B only, both lines up with zero sum, zero, w negative
    return V


def ssum(vec): return sum(x*w for x, w in vec)


def front(d, corner, sched, lin_ch=False):
    """everything but the cells: supplies, line parasitic, line reset, 6 samplers per line, C_h and its pre-reset, energy integrators. sched: [(t, R, E, sample)].
    RST high in [t, t+R). On sampling cycles: C_h pre-reset in [t, t+R-35p) (the SAR channel's job, here a real 700 + 700 fin lvt TG), then channel 0's CK high
    in [t+R-25p, t+R+E): it closes while the line is still held at V_cm, so the bootstrap's start-up charge is absorbed by the line reset."""
    lib, T, vdd, vcm = D.CORNERS[corner]
    d += [v('VDD', vdd, 'vdd'), v('VCM', vcm, 'vcm'), c('CPARA', f'{CPAR*1e15:.2f}f', 'la', '0'), c('CPARB', f'{CPAR*1e15:.2f}f', 'lb', '0')]
    rst, ck, prc = [(0, vdd)], [], [(0, vdd)]
    for t, R, E, smp in sched:
        rst += [(t, vdd), (t+R-10e-12, 0)]
        if smp: ck += [(t+R-25e-12, vdd), (t+R+E, 0)]; prc += [(t+4e-12, vdd), (t+R-35e-12, 0)]
    # edges staggered by 1-4 ps: coincident breakpoints stall gear at these tolerances
    d += [v('VRST', steps(rst[1:], vdd), 'rst'), v('VRSTB', steps([(a+1e-12, vdd-x) for a, x in rst[1:]], 0), 'rstb'), v('VCK', steps(ck, 0), 'ck0'),
          v('VPRC', steps(prc[1:], vdd), 'prc'), v('VPRCB', steps([(a+1e-12, vdd-x) for a, x in prc[1:]], 0), 'prcb')]
    for ln in ('a', 'b'):
        L = 'l'+ln; hs = 'hp' if ln == 'a' else 'hn'
        d += [('./col_rst', f'XR{ln}', {}, {'RST': 'rst', 'RSTB': 'rstb', 'LINE': L, 'VCM': 'vcm', 'VDD': 'vdd', 'VSS': '0'}),
              ('./col_boot', f'XS0{ln}', {}, {'CK': 'ck0', 'IN': L, 'OUT': hs, 'VDD': 'vdd', 'VSS': '0'}),
              ('./col_chl' if lin_ch else './col_ch', f'XH{ln}', {}, {'H': hs, 'VDD': 'vdd', 'VSS': '0'}),
              m(NL, f'MPRN{ln}', 700, hs, 'prc', 'vcm', '0'), m(PL, f'MPRP{ln}', 700, hs, 'prcb', 'vcm', 'vdd'),
              ('core:res', f'RDC{ln}', {'value': '1e9'}, {'p': hs, 'n': 'vcm'})]   # DC path for the operating point (droop it adds: < 0.2 uV over 750 ps)
        for j in range(1, D.NCH): d.append(('./col_boot', f'XS{j}{ln}', {}, {'CK': '0', 'IN': L, 'OUT': 'vcm', 'VDD': 'vdd', 'VSS': '0'}))   # off channels: hold side at V_cm (stand-in for their held values)
    # energy integrators (1 pF: volts = pJ): VDD as -v*i; V_cm and the clocks as VDD x the charge they source (a CMOS driver / buffer from VDD). Pre-reset not counted (the SAR's).
    for e, f in (('evdd', '-v(vdd)*i(VDD)'), ('evcm', f'{vdd}*max(0, -i(VCM))'), ('eclk', f'{vdd}*(max(0, -i(VRST)) + max(0, -i(VRSTB)) + max(0, -i(VCK)))')):
        d += [i_src('B'+e.upper(), f, '0', e), c('C'+e.upper(), '1p', e, '0'), ('core:res', 'R'+e.upper(), {'value': '1e15'}, {'p': e, 'n': '0'})]
    return '.ic v(evdd)=0 v(evcm)=0 v(eclk)=0'


def column(d, corner, sched, lin_ch=False):
    """front end + 64 cells with ideal 3-level row wires. sched: [(t, R, E, vector, sample)]. Wires rest at mid, step at t+R+2p (10 ps edges); weights change at t+3p."""
    lib, T, vdd, vcm = D.CORNERS[corner]; mid = vdd/2
    ic = front(d, corner, [(t, R, E, smp) for t, R, E, _, smp in sched], lin_ch)
    for r in range(64):
        con = {'LINE': 'la' if r < 32 else 'lb', 'VDD': 'vdd', 'VSS': '0'}
        wv = [wctl(vec[r][1]) for _, _, _, vec, _ in sched]
        for net in wv[0]:
            lv = [vdd if o[net] == 'vdd' else 0.0 for o in wv]
            if len(set(lv)) == 1: con[net] = wv[0][net]
            else: n = f'w{r}_{net.lower()}'; con[net] = n; d.append(v(f'VW{r}_{net}', steps([(s[0]+3e-12, x) for s, x in zip(sched, lv)], lv[0]), n))
        for i in range(5):
            wa, wb = [], []
            for t, R, E, vec, smp in sched:
                x = vec[r][0]; bit = (abs(x) >> i) & 1
                ua = (vdd if x > 0 else 0.0) if bit else mid
                wa += [(t+2e-12, mid), (t+R+2e-12, ua)]; wb += [(t+2e-12, mid), (t+R+2e-12, vdd-ua if bit else mid)]
            na, nb = f'a{r}_{i}', f'b{r}_{i}'
            d += [v(f'VA{r}_{i}', steps(wa, mid), na), v(f'VB{r}_{i}', steps(wb, mid), nb)]
            con[f'A{i}'], con[f'B{i}'] = (na, nb) if r < 32 else (nb, na)
        d.append(('./col_cell', f'XC{r}', {}, con))
    return ic


SAVE = '.save v(la) v(lb) v(hp) v(hn) v(ck0) v(rst) v(evdd) v(evcm) v(eclk) v(xs0a.g) v(xs0b.g) v(xs0a.t) v(xs0a.x)'


def lin_bench(corner, nrand=24, lin_ch=False):
    """linearity: one sample per cycle (R 80 ps, E 120 ps, hold 40 ps)"""
    lib, T, vdd, vcm = D.CORNERS[corner]; R, E, Hd = 80e-12, 120e-12, 40e-12; Tc = R+E+Hd
    V = vectors(nrand); sched = [(k*Tc, R, E, vec, True) for k, vec in enumerate(V)]
    d = []; ic = column(d, corner, sched, lin_ch)
    tag = f'col_lin_{corner}' + ('_linch' if lin_ch else '')
    shbench(tag, f'column linearity: {len(V)} vectors, sampled v(hp)-v(hn) against the signed sum; sums {[ssum(x) for x in V]}', d, {corner: (lib, T)},
            {'vd_last': (f'at(v(hp)-v(hn), {(len(V)*Tc-2e-12)*1e12:.1f}p)', 'V')}, [f'.temp {T}', OPT, ic, SAVE, f'.tran 0.2p {len(V)*Tc*1e12:.0f}p'], corner_default=corner)
    json.dump(dict(Tc=Tc, R=R, E=E, sums=[ssum(x) for x in V], nrand=nrand), open(os.path.join(H, '.schemify', tag+'.json'), 'w'))


def samp_bench(corner, S=FS):
    """sampler: tracking settle (E = 300 ps), charge injection, droop over 750 ps while the line resets and evaluates the opposite vector (other channels' cycles), both signs and zero"""
    lib, T, vdd, vcm = D.CORNERS[corner]; R, E, Rh, Eh = 80e-12, 300e-12, 50e-12, 70e-12
    A = lambda s: [(31 if s > 0 else -31 if s < 0 else 0, 7)]*64
    sched, t, marks = [], 0.0, []
    for s in (1, 0, -1):
        sched.append((t, R, E, A(s), True)); marks.append((s, t)); t += R+E
        n = round(750e-12/(Rh+Eh))
        for _ in range(n): sched.append((t, Rh, Eh, A(-s if s else 1), False)); t += Rh+Eh
    d = []; ic = column(d, corner, sched)
    tag = f'col_samp_{corner}'
    shbench(tag, 'column sampler: tracking settle, charge injection and droop over 750 ps at both signs', d, {corner: (lib, T)},
            {'vd_end': (f'at(v(hp)-v(hn), {(t-2e-12)*1e12:.1f}p)', 'V')}, [f'.temp {T}', OPT, ic, SAVE, f'.tran 0.2p {t*1e12:.0f}p'], corner_default=corner)
    json.dump(dict(R=R, E=E, Rh=Rh, Eh=Eh, marks=marks, S=S, tend=t), open(os.path.join(H, '.schemify', tag+'.json'), 'w'))


def qs_bench(corner, dl=0.2, lin_ch=False):
    """sampler on a lumped line: the 32 cells as one cap (32 x 217 C_min) from the line to an ideal step, both lines, the real front end. Fast; for iterating the sampler."""
    lib, T, vdd, vcm = D.CORNERS[corner]; cc = 32*217*D.CMIN; R, E, Hd = 80e-12, 120e-12, 200e-12; Tc = R+E+Hd
    sched = [(k*Tc, s) for k, s in enumerate((1, -1, 0.05, -0.05))]
    d = []; ic = front(d, corner, [(t, R, E, True) for t, s in sched], lin_ch)
    stp = lambda sg: [p for t, s in sched for p in ((t+2e-12, 0.0), (t+R+2e-12, sg*s*dl*1.66))]
    d += [v('VSA', steps(stp(1), 0.0), 'sa'), v('VSB', steps(stp(-1), 0.0), 'sb'), c('CCa', f'{cc*1e15:.2f}f', 'la', 'sa'), c('CCb', f'{cc*1e15:.2f}f', 'lb', 'sb')]
    shbench(f'col_qs_{corner}', 'sampler on a lumped line (cells as one cap to an ideal step)', d, {corner: (lib, T)}, {'vd': (f'at(v(hp)-v(hn), {(Tc-2e-12)*1e12:.1f}p)', 'V')},
            [f'.temp {T}', OPT, ic, SAVE + ' v(xs0a.z) v(xs0b.t) v(xs0a.g2)', f'.tran 0.2p {len(sched)*Tc*1e12:.0f}p'], corner_default=corner)


# ---- running and reading ----
SCH = os.path.expanduser('~/Documents/Projects/EDA-Tools/Schematic/Schemify-zig')


def run(bench, corner):
    r = subprocess.run(['nix', 'develop', '--command', 'bash', '-c', f'cd {H}; {SCH}/zig-out/bin/schemify --project {H} run {bench}.shbench --dialect ngspice --corner {corner}'],
                       cwd=SCH, capture_output=True, text=True)
    o = r.stdout; vals = {}; h = None
    for ln in o.splitlines():
        s = ln.split()
        if s[:1] == ['design']: h = s[1][:16]
        if s[:1] == ['value']: vals[s[1]] = float(s[2]) if s[2] not in ('nan', '-nan') else float('nan')
    if h is None or 'done' not in o: print(bench, corner, 'FAILED\n', o[-2000:], r.stderr[-2000:])
    return vals, (os.path.join(H, '.schemify', 'runs', h, '0') if h else None)


def raw(path):
    """ngspice binary raw -> {name: [values]}"""
    data = open(os.path.join(path, 'out.raw'), 'rb').read(); i = data.index(b'Binary:\n') + 8; hdr = data[:i].decode('latin1').splitlines()
    nv = int(next(l for l in hdr if l.startswith('No. Variables')).split(':')[1]); npnt = int(next(l for l in hdr if l.startswith('No. Points')).split(':')[1])
    k = hdr.index('Variables:'); names = [hdr[k+1+j].split()[1].lower() for j in range(nv)]
    arr = struct.unpack(f'{nv*npnt}d', data[i:i+8*nv*npnt])
    return {n: arr[j::nv] for j, n in enumerate(names)}


def at(t, y, t0):
    lo, hi = 0, len(t)-1
    while hi-lo > 1:
        mid = (lo+hi)//2
        if t[mid] <= t0: lo = mid
        else: hi = mid
    return y[lo] + (y[hi]-y[lo])*(t0-t[lo])/(t[hi]-t[lo]) if t[hi] != t[lo] else y[lo]


def fit(s, y):
    n = len(s); ms, my = sum(s)/n, sum(y)/n; g = sum((a-ms)*(b-my) for a, b in zip(s, y))/sum((a-ms)**2 for a in s)
    return g, my-g*ms


def ana_lin(path, tag):
    P = json.load(open(os.path.join(H, '.schemify', tag+'.json'))); r = raw(path); t = r['time']
    Tc, R, E, S = P['Tc'], P['R'], P['E'], P['sums']; nr = P['nrand']
    f = lambda n, x: at(t, r[n], x)
    vd = [f('v(hp)', (k+1)*Tc-2e-12) - f('v(hn)', (k+1)*Tc-2e-12) for k in range(len(S))]
    vtr = [f('v(hp)', k*Tc+R+E-1e-12) - f('v(hn)', k*Tc+R+E-1e-12) for k in range(len(S))]
    g, o = fit(S, vd); res = [(y-g*s-o)/g for s, y in zip(S, vd)]
    gr, orr = fit(S[:nr], vd[:nr]); resr = [(y-gr*s-orr)/gr for s, y in zip(S[:nr], vd[:nr])]
    En = {e: [(f(f'v({e})', (k+1)*Tc) - f(f'v({e})', k*Tc))*1e-12 for k in range(len(S))] for e in ('evdd', 'evcm', 'eclk')}
    Er = {e: sum(x[:nr])/nr for e, x in En.items()}
    vgs = [f('v(xs0a.g)', k*Tc+R+E-1e-12) - f('v(la)', k*Tc+R+E-1e-12) for k in range(len(S))]
    ext = [(f('v(la)', k*Tc+R+E-1e-12), f('v(lb)', k*Tc+R+E-1e-12)) for k in range(len(S))]
    return dict(vu_V=g, offset_V=o, vu_random_only_V=gr, err_rms_units=math.sqrt(sum(x*x for x in resr)/nr), err_max_random_units=max(map(abs, resr)),
                err_rms_all_units=math.sqrt(sum(x*x for x in res)/len(res)), err_max_all_units=max(map(abs, res)),
                resid_extremes_units=[round(x, 2) for x in res[nr:]], resid_extremes_vs_random_fit_units=[round((y-gr*s-orr)/gr, 2) for s, y in zip(S[nr:], vd[nr:])],
                inj_diff_mean_V=sum(a-b for a, b in zip(vd, vtr))/len(S), inj_diff_minmax_V=(min(a-b for a, b in zip(vd, vtr)), max(a-b for a, b in zip(vd, vtr))),
                E_J={e: x for e, x in Er.items()}, E_col_J=sum(Er.values()), E_extremes_J=[sum(En[e][k] for e in En) for k in range(nr, len(S))],
                vgs_on_minmax=(min(vgs), max(vgs)), line_minmax=(min(min(a) for a in ext), max(max(a) for a in ext)), sums=S, vd=vd)


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'gen'
    if cmd == 'gen':
        cells()
        for k in D.CORNERS: moscap_bench(k); lin_bench(k); lin_bench(k, lin_ch=True); samp_bench(k)
    if cmd == 'qs':
        cells(); qs_bench(sys.argv[2]); vals, p = run(f'col_qs_{sys.argv[2]}', sys.argv[2]); print(vals, p)
    if cmd == 'test':
        cells(); lin_bench('tt27', nrand=2)
    if cmd == 'moscap':
        with ThreadPoolExecutor(4) as ex: res = list(ex.map(lambda k: (k, run(f'col_moscap_{k}', k)[0]), D.CORNERS))
        for k, r in res: print(k, {a: round(x, 2) for a, x in r.items()})
