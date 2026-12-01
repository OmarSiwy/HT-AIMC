"""Delay-stage decks for n03_tdac (ngspice, single-section include). Used by derive.py via results/stage_sim.json.
  python3 sim_stage.py explore | corners      (inside nix develop; scratch for decks is $P2_SCRATCH)
Stage = inverter A, gate-controlled shunt MOS caps (12 partial-product caps of weight 2^(a+b), S=D=ctrl: 0 V = on, VDD = off), inverter B."""
import itertools, json, os, re, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
AIMC = HERE.parents[1]
sys.path.insert(0, str(AIMC / 'flow'))
try:
    import flow
except ImportError:
    flow = None
LIB = Path(os.environ.get('PDK_ROOT', '.')) / 'sky130A/libs.tech/ngspice/sky130.lib.spice'
SCR = Path(os.environ.get('P2_SCRATCH', '/tmp'))
EXP = [a + b for a in range(4) for b in range(3)]
def cell_parts(sz, card, sram_tx):
    """um^2 from card rule footprints (prim.device_area), not a layout: one delay line, its 12 AND gates, one cell (2 lines + 4-bit weight)."""
    import prim
    g = card['rules']
    A = lambda w, l: prim.device_area(w, l, 0, g['poly_overhang_of_gate']['value'], g['sd_extension_end']['value'], g['diff_space']['value'], g['poly_space_min']['value'])
    wm, lm = g['nfet_wmin_std']['value'], g['poly_width_min']['value']
    inv = lambda w: A(w, lm) + A(sz['r'] * w, lm)
    line = inv(sz['wa']) + inv(sz['wb']) + sum(A(wm * 2 ** k, sz['lc']) + A(wm * 2 ** k, sz['lp']) for k in EXP)
    nand = 12 * 6 * A(wm, lm)
    return dict(line=line, nand=nand, sram=4 * sram_tx * A(wm, lm), cell=2 * (line + nand) + 4 * sram_tx * A(wm, lm), dev=A, inv=inv, wm=wm, lm=lm)
def with_wire(sz, card):
    """stage-to-stage wire: card met1 dense capacitance x cell side (square cell)."""
    return {**sz, 'cw': card['wires']['met1']['magic_dense']['c_total_aF_per_um'] * 1e-18 * cell_parts(sz, card, 6)['cell'] ** 0.5}
WL = [2 ** (a + b) for a in range(4) for b in range(3)]           # partial-product weights, sum 105

def products(x, w):
    return [((x >> a) & 1) & ((w >> b) & 1) for a in range(4) for b in range(3)]

def deck(corner, temp, vdd, sz, x, w, dvt=None):
    """DUT chain: driver (p=0), DUT stage, load stage; rising and falling input edges. dvt: {device: dV} injected on the DUT devices' gate."""
    dvt = dvt or {}
    q = products(x, w)
    # each inverter's devices get their own gate node so a delta can be injected
    L = []
    W = lambda k: f"{k:g}"
    lc = sz['lc']; wa = sz['wa']; wb = sz['wb']; c0 = sz.get('c0', 0)
    def dev(name, d, g, s, typ, w, l=0.15):
        ad = w * 0.265; pd = 2 * (w + 0.265)
        bulk = '0' if typ == 'n' else 'vdd'
        m = 'sky130_fd_pr__nfet_01v8' if typ == 'n' else 'sky130_fd_pr__pfet_01v8'
        if sz.get('lvt') and typ == 'n': m = 'sky130_fd_pr__nfet_01v8_lvt'
        if sz.get('lvtp') and typ == 'p': m = 'sky130_fd_pr__pfet_01v8_lvt'
        return f"X{name} {d} {g} {s} {bulk} {m} w={w:g} l={l:g} nf=1 ad={ad:.4f} pd={pd:.3f} as={ad:.4f} ps={pd:.3f}"
    def stage(pref, inn, out, pat, dv=None):
        a = f'{pref}a'
        dv = dv or {}
        for nm, g, t in (('AN', f'{pref}gAN', 'n'), ('AP', f'{pref}gAP', 'p'), ('BN', f'{pref}gBN', 'n'), ('BP', f'{pref}gBP', 'p')):
            src = {'A': inn, 'B': a}[nm[0]]
            L.append(f"V{pref}{nm} {g} {src} {'-' if t == 'n' else ''}{dv.get(nm, 0):g}" if False else f"V{pref}{nm} {src} {g} {dv.get(nm, 0):g}")
        L.append(dev(f'{pref}AN', a, f'{pref}gAN', '0', 'n', wa))
        L.append(dev(f'{pref}AP', a, f'{pref}gAP', 'vdd', 'p', sz['r'] * wa))
        L.append(dev(f'{pref}BN', out, f'{pref}gBN', '0', 'n', wb))
        L.append(dev(f'{pref}BP', out, f'{pref}gBP', 'vdd', 'p', sz['r'] * wb))
        L.append(f"Cx{pref} {a} 0 {sz.get('c0', 0):g}")
        for k, wt in enumerate(WL):
            ctl = '0' if pat[k] else 'vdd'; ctlb = 'vdd' if pat[k] else '0'
            if sz['lc']: L.append(f"X{pref}C{k} {ctl} {a} {ctl} 0 sky130_fd_pr__nfet_01v8 w={0.42 * wt:g} l={lc:g} nf=1")
            if sz.get('lp'): L.append(f"X{pref}D{k} {ctlb} {a} {ctlb} vdd sky130_fd_pr__pfet_01v8 w={0.42 * wt:g} l={sz['lp']:g} nf=1")
    for nn in ('n1', 'n2', 'n3'): L.append(f"Cw{nn} {nn} 0 {sz.get('cw', 0):g}")
    stage('s0', 'in', 'n1', [0] * 12)
    stage('s1', 'n1', 'n2', q, dvt)
    stage('s2', 'n2', 'n3', [0] * 12)
    stage('s3', 'n3', 'n4', [0] * 12)
    return f"""* n03 stage chain {corner} {temp} {vdd} x{x} w{w}
.include "{flow_section(corner)}"
.options temp={temp} tnom=27 scale=1u
.param vdd={vdd}
VDD vdd 0 {vdd}
VIN in 0 PULSE(0 {vdd} 1n 40p 40p 6n 12n)
""" + "\n".join(L) + f"""
.options method=gear reltol=1e-4 abstol=1e-12
.tran 2p 13n 0 2p
.meas tran tr_rise trig v(n1) val={vdd/2} rise=1 targ v(n2) val={vdd/2} rise=1
.meas tran tr_fall trig v(n1) val={vdd/2} fall=1 targ v(n2) val={vdd/2} fall=1
.meas tran iq0 avg i(vdd) from=0.0n to=0.9n
.meas tran eop2 integ i(vdd) from=0.9n to=12.9n
.end
"""
_sec = {}
def flow_section(corner):
    f = SCR / f'sec_{corner}.spice'
    if not f.exists():
        f.write_text(flow.section_text(LIB, corner))
    return f

def run(corner, temp, vdd, sz, x, w, dvt=None, keep=None):
    d = Path(tempfile.mkdtemp(dir=SCR))
    (d / 'deck.sp').write_text(deck(corner, temp, vdd, sz, x, w, dvt))
    # one thread per simulator (BRIEF2): the kit's spinit asks for 8; same replacement as flow/kit/build.py, and OpenMP pinned as well
    ini = (LIB.parent / 'spinit').read_text()
    assert 'num_threads=8' in ini
    (d / '.spiceinit').write_text(ini.replace('num_threads=8', 'num_threads=1'))
    r = subprocess.run(['ngspice', '-b', 'deck.sp'], cwd=d, capture_output=True, text=True, timeout=600, env={**os.environ, 'OMP_NUM_THREADS': '1'})
    t = r.stdout
    m = dict(re.findall(r'^\s*(\w+)\s*=\s*([-\d.eE+]+)', t, re.M))
    if 'tr_rise' not in m:
        raise SystemExit(f'deck failed {d}\n' + (t + r.stderr)[-2500:])
    return {k: float(v) for k, v in m.items()}

DV = 5e-3                                                        # V, injected gate shift (finite difference)
def characterize(sz, c, pts=((0, 0), (15, 7)), ex=None):
    """tau0, tau_lsb per edge polarity and the delay sensitivity to each device's V_T at p = 0 and p = 105 (s/V)."""
    jobs = {('nom', p): (p, None) for p in pts}
    for d in ('AN', 'AP', 'BN', 'BP'):
        for p in ((0, 0), (15, 7)):
            jobs[(d, p)] = (p, {d: DV})
    res = dict(zip(jobs, ex.map(lambda j: run(*c, sz, *j[0], j[1]), jobs.values())))
    out = {'sz': sz, 'corner': list(c), 'nom': {f'{p[0] * p[1]}': res[('nom', p)] for p in pts}, 'sens': {}}
    for d in ('AN', 'AP', 'BN', 'BP'):
        for p in ((0, 0), (15, 7)):
            for e in ('tr_rise', 'tr_fall'):
                out['sens'][f'{d}/{p[0] * p[1]}/{e}'] = (res[(d, p)][e] - res[('nom', p)][e]) / DV
    return out

if __name__ == '__main__':
    import concurrent.futures as cf, math
    import prim
    card = json.load(open(AIMC / 'flow/kit/sky130A/card.json'))
    with cf.ThreadPoolExecutor(3) as ex:
        if sys.argv[1] == 'explore':
            allr = []
            for wa, wb, l in ((2, 1, .25), (2, 2, .25), (4, 2, .25), (4, 2, .5), (4, 2, 1.0), (8, 4, .5), (8, 4, 1.0)):
                sz = dict(wa=wa, wb=wb, r=2.5, lc=l, lp=l)
                o = characterize(sz, ('tt', 27, 1.8), ex=ex); allr.append(o)
                s = lambda d: prim.avt_at(card['mismatch']['nfet_01v8' if d[1] == 'N' else 'pfet_01v8'], (wa if d[0] == 'A' else wb) * (1 if d[1] == 'N' else 2.5), .15)['avt_single_Vum'] / math.sqrt((wa if d[0] == 'A' else wb) * (1 if d[1] == 'N' else 2.5) * .15)
                row = {}
                for e in ('tr_rise', 'tr_fall'):
                    t0 = o['nom']['0'][e]; tl = (o['nom']['105'][e] - t0) / 105
                    s0 = math.sqrt(sum((o['sens'][f'{d}/0/{e}'] * s(d)) ** 2 for d in ('AN', 'AP', 'BN', 'BP')))
                    s1 = math.sqrt(sum(((o['sens'][f'{d}/105/{e}'] - o['sens'][f'{d}/0/{e}']) * s(d)) ** 2 for d in ('AN', 'AP', 'BN', 'BP')))
                    row[e] = f"t0 {t0 * 1e12:.0f}p tl {tl * 1e12:.2f}p e0 {s0 / t0 * 100:.2f}% e1 {s1 / 105 / tl * 100:.2f}%"
                print(wa, wb, l, row, flush=True)
            json.dump(allr, open(HERE / 'results/stage_explore.json', 'w'), indent=1)
        if sys.argv[1] == 'corners':
            wa, wb, l, out = float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
            sz = with_wire(dict(wa=wa, wb=wb, r=2.5, lc=l, lp=l), card)
            rec = {'sz': sz, 'points': {}}
            pts = [(c, T, v) for c in ('tt', 'ss', 'ff', 'sf', 'fs') for T in (-40, 27, 125) for v in (1.62, 1.8, 1.95, 1.98)]
            P = ((0, 0), (7, 7), (15, 7))
            full = [('tt', 27, 1.8), ('ss', -40, 1.62), ('ff', 125, 1.98), ('sf', -40, 1.62), ('fs', -40, 1.62)]
            jobs = [(c, p) for c in pts for p in P]
            for (c, p), r in zip(jobs, ex.map(lambda j: run(*j[0], sz, *j[1]), jobs)):
                rec['points'].setdefault('/'.join(map(str, c)), {})[f'{p[0] * p[1]}'] = r
            for c in full:
                rec['points']['/'.join(map(str, c))]['sens'] = characterize(sz, c, ex=ex)['sens']
            json.dump(rec, open(HERE / 'results' / out, 'w'), indent=1)
        if sys.argv[1] == 'linearity':
            var = [dict(wa=wa, wb=wb, r=2.5, lc=l, lp=l, c0=c0) for wa, wb, l, c0 in
                   [(2, 1, .5, 0), (2, 2, .5, 0), (2, 4, .5, 0), (2, 8, .5, 0), (2, 2, .5, 50e-15), (2, 2, .5, 100e-15), (2, 4, .5, 100e-15), (4, 4, .5, 0), (4, 8, 1.0, 0), (4, 4, 1.0, 100e-15)]]
            cs = [('tt', 27, 1.8), ('ff', -40, 1.8), ('ss', -40, 1.62)]
            P = ((0, 0), (7, 7), (15, 7))
            jobs = [(i, c, p) for i in range(len(var)) for c in cs for p in P]
            res = dict(zip(jobs, ex.map(lambda j: run(*j[1], with_wire(var[j[0]], card), *j[2]), jobs)))
            out = []
            for i, sz in enumerate(var):
                row = {}
                for c in cs:
                    for e in ('tr_rise', 'tr_fall'):
                        t0, tm, tf = (res[(i, c, p)][e] for p in P)
                        y1, y2 = (tm - t0) / 49, (tf - t0) / 105
                        akn = (y2 - y1) / (1 - 49 / 105)
                        row[f'{c[0]}/{e[3:]}'] = dict(t0=t0, tl=y2 - akn, kn=akn / (y2 - akn))
                out.append(dict(sz=sz, cell_um2=cell_parts(sz, card, 6)['cell'], res=row))
                print(sz, {k: f"t0 {v['t0'] * 1e12:.0f} tl {v['tl'] * 1e12:.2f} kn {v['kn']:+.3f}" for k, v in row.items()}, flush=True)
            json.dump(out, open(HERE / 'results/linearity.json', 'w'), indent=1)
