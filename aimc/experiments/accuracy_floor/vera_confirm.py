"""Confirm the new operating points on VerA (the only Verilog-A compiler to trust). One tile instance of the trained layer (q0, block 0, columns 0..3),
b = 6, the first mapping pass, a fresh YLSB (4 rms of exact partial sums on 64 calibration vectors), the 'never free' noise overrides, seed 11,
9 vectors. VerA runs tb/tb_aimc_tile.va text (copied here, instance line given the overrides) with a shim of lib/aimc_defs.vh in front of it; the C engine
(engine.Tile, no reseed) runs the same stimulus, and the two are compared code by code.
  python3 vera_confirm.py prepare          writes work/vera/<case>/ (no simulation)
  python3 vera_confirm.py run CASE         runs VerA (5 to 11 minutes, 1 process) and compares, results/vera/<case>.json
"""
import json, math, os, re, subprocess, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
import engine, floor as F
from engine import AIMC
CASES = {  'c01h': ('c01_tall_seg', 16, 'Q'),  # case: (view, NR, family)
 'c01': ('c01_tall_seg', 16, 'Q'), 'n07': ('n07_cap_bp_pipe', 16, 'A'), 'a08': ('a08_pwm_time', 16, 'A'), 'a01': ('a01_xbar_tia', 16, 'A')}
SEED = 11

def weights_codes(net_, view, nr, fam):
    """Integer mantissas of q0 block 0 cols 0..3, and activation pass codes for 9 vectors (3 vseed x 3 k) from held-out text."""
    Wq, wfs = F.M.quant_w(net_.P['q0'], 'int4')
    m = np.rint(Wq / wfs[None, :] * 7).astype(int)[:nr, :4]
    cap = {}
    tok, _ = F.M.batch(net_.va, 16, np.random.default_rng(99))
    def lin(name, X, W):
        if name == 'q0':
            cap['x'] = X.reshape(-1, X.shape[-1])
        return X @ W
    F.M.forward(net_.P, tok, lin=lin)
    c, fs, n = F.quant_x(cap['x'][:512], 6)
    pins, sc, off = F.digits(c, 6, fam, 'off')
    P = pins[0][:, :nr]                                              # first pass, first NR rows
    return m, P, off, sc

def prepare():
    n = F.Net(1)
    for case, (view, nr, fam) in CASES.items():
        m, P, off, sc = weights_codes(n, view, nr, fam)
        hashed = case.endswith('h')
        if hashed:                                                    # hash weights of the view itself (data macros untouched, so no big tables)
            from run_codesign import MEval
            from vamini import load
            mods, macros = load(engine.SRC, engine.INC, {'ARCH_' + view.upper(): '1', 'NR': '16'})
            me = MEval(macros); wf = me.fn('`WMANT(a_, b_, c_)')
            m = np.array([[int(wf(i, j, 1)) for j in range(4)] for i in range(nr)])
        Pk = P[:64]
        vs = P[64:73]                                                # nine stimulus vectors, the calibration is another 64
        xv = vs - 8 if fam == 'Q' else vs
        ycal = (Pk - (8 if fam == 'Q' else 0)) @ m
        ylsb = float(max(4 * math.sqrt(np.mean(ycal.astype(float) ** 2)) / 128, 0.05))
        base = F.range_params(view, ylsb, nr, {}, engine.Tile(view).typ_defaults())
        d = os.path.join(engine.WORK, 'vera', case); os.makedirs(d, exist_ok=True)
        t = engine.shim(nr, 4, full=not hashed)
        wrow = lambda i: ' : '.join(f'(i) == {r} ? {sum((int(m[r, j]) + 8) << (4 * j) for j in range(4))}' for r in range(nr)) + ' : 0'
        words = ' : '.join(f'(i) == {r} ? {sum(int(vs[k, r]) << (4 * k) for k in range(7))}' for r in range(nr)) + ' : 0'
        words2 = ' : '.join(f'(i) == {r} ? {sum(int(vs[k, r]) << (4 * (k - 7)) for k in range(7, 9))}' for r in range(nr)) + ' : 0'
        t = t.replace('(mlw[(i) * `NC + (j)])', '((((`WROW_(i)) >> (4 * (j))) % 16) - 8)')
        assert t.count('`define YLSB  (ylsb__)') >= 1
        t = t.replace('`define YLSB  (ylsb__)', f'`define YLSB  ({ylsb!r})')
        tables = (f'`define WROW_(i) ({wrow(0)})\n'
                  f'`define XW0_(i) ({words})\n`define XW1_(i) ({words2})\n'
                  '`ifndef FMT_ML\n`define XCODE(i, k, s) ((((((s) - 1) * 3 + (k)) < 7 ? `XW0_(i) : `XW1_(i)) >> (4 * ((((s) - 1) * 3 + (k)) % 7))) % 16)\n`endif\n')
        t = re.sub(r'^`ifndef FMT_ML\n`define XCODE\(i, k, s\) \(`HC\(\(i\) \+ 2000.*\n`endif\n', '', t, flags=re.M)
        t = re.sub(r'^`define XCODE\(i, k, s\) \(\(\(i\) \* 5.*$', '', t, flags=re.M)
        t = t.replace('// One start pulse', tables + '// One start pulse')
        open(os.path.join(d, 'aimc_defs.vh'), 'w').write(t)
        over = {k: v for k, v in base.items()}
        tb = open(os.path.join(AIMC, 'tb', 'tb_aimc_tile.va')).read()
        ov = ', '.join(f'.{k}({v!r})' for k, v in over.items())
        tb2 = tb.replace('  aimc_tile dut    (', f'  aimc_tile #(.seed({SEED}){", " + ov if ov else ""}) dut    (')
        assert tb2 != tb
        open(os.path.join(d, 'tb.va'), 'w').write(tb2)
        json.dump(dict(view=view, nr=nr, fam=fam, ylsb=ylsb, over=over, seed=SEED, vs=vs.tolist(), m=m.tolist(), scale=int(sc[0]), off=int(off)),
                  open(os.path.join(d, 'case.json'), 'w'))
        print(case, view, 'ylsb', round(ylsb, 4), 'overrides', over)

def run(case):
    d = os.path.join(engine.WORK, 'vera', case)
    c = json.load(open(os.path.join(d, 'case.json')))
    view, nr, fam = c['view'], c['nr'], c['fam']
    log = os.path.join(HERE, 'results', 'vera', case + '.log'); os.makedirs(os.path.dirname(log), exist_ok=True)
    defs = ['-D', 'ARCH_' + view.upper(), '-D', f'NR={nr}']
    t0 = time.time()
    with open(log, 'w') as fh:
        p = subprocess.run(['vera', '--run', '--optimize=ReleaseFast', '-I', d, '-I', os.path.join(AIMC, 'lib'), '-I', os.path.join(AIMC, 'arch'),
                            '-I', os.path.join(AIMC, 'tb'), *defs, os.path.join(d, 'tb.va')], stdout=fh, stderr=subprocess.STDOUT, cwd=d, timeout=1800)
    dt = time.time() - t0
    got = {}
    for ln in open(log):
        m = re.match(r'mvm vseed=(\d+) vec=(\d+) col=(\d+) got=(-?\d+) want=(\S+) ok=(\d)', ln)
        if m:
            got[((int(m[1]) - 1) * 3 + int(m[2]), int(m[3]))] = (int(m[4]), float(m[5]))
    vs, mm = np.array(c['vs']), np.array(c['m'])
    hashed = case.endswith('h')
    tile = engine.Tile(view, shimmed=True, nr=nr, nc=4, full=not hashed)
    # per stream: the tb runs 3 vectors per tile instance (psweep restarts the run with a fresh seed state)
    diff = []
    for s in range(3):
        tile.reset(SEED, ylsb=c['ylsb'], w=None if hashed else mm.ravel(), params=c['over'])
        codes = tile.run(vs[3 * s:3 * s + 3])
        for k in range(3):
            for j in range(4):
                g = got.get((3 * s + k, j))
                if g is None:
                    diff.append((3 * s + k, j, 'missing', int(codes[k, j])))
                elif g[0] != int(codes[k, j]):
                    diff.append((3 * s + k, j, g[0], int(codes[k, j])))
    json.dump(dict(case=case, view=view, rc=p.returncode, seconds=dt, n=len(got), n_vectors=27 if False else len(vs), mismatches=diff,
                   ylsb=c['ylsb'], over=c['over'], log=log), open(os.path.join(HERE, 'results', 'vera', case + '.json'), 'w'), indent=1)
    print(case, 'rc', p.returncode, f'{dt:.0f} s', 'codes', len(got), 'mismatches', len(diff), diff[:6])

if __name__ == '__main__':
    if sys.argv[1] == 'prepare':
        prepare()
    else:
        run(sys.argv[2])
