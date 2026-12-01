"""Execute every aimc_tile view's own event code (vamini) and predict what
`vera --run tb/tb_aimc_tile.va` prints: per-vector codes, ok verdicts, latency,
issue interval, energy, TOPS and TOPS/W on the testbench's 50 ps grid.
Also runs a Monte Carlo of the typical corner (many tile seeds and vectors).

Writes sim/results/mirror.json and prints a table.
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from vamini import load, lint, Exec

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INC = [os.path.join(ROOT, d) for d in ('lib', 'arch', 'tb')]
# the 18 baseline views on data format A; the co-designed views (c*, d*) run in run_codesign.py
ARCHS = sorted(f for f in os.listdir(os.path.join(ROOT, 'arch')) if os.path.isfile(os.path.join(ROOT, 'arch', f, f + '.va')) and f[0] in 'an')
NR, NC, XMAX, YLSB = 16, 4, 15, 4.0
DT = 50e-12                       # testbench grid
VDD = 0.8

def W(i, j, s):
    return ((i * 7 + j * 13 + s * 29 + i * j * 3) % 15) - 7
def X(i, k, s):
    return (i * 5 + k * 11 + s * 17 + i * k * 3) % 16
def golden(k, vseed, wseed=1):
    return [sum(X(i, k, vseed) * W(i, j, wseed) for i in range(NR)) for j in range(NC)]
def cgrid(t):                     # first grid point at or after t (events fire there)
    return math.ceil(t / DT - 1e-9) * DT

def tile(arch, ideal):
    d = {'ARCH_' + arch.upper(): '1'}
    if ideal:
        d['AIMC_IDEAL'] = '1'
    mods, _ = load(os.path.join(ROOT, 'tb', 'tb_aimc_tile.va'), INC, d)
    errs = sum((lint(m, mods) for m in mods.values()), [])
    return mods['aimc_tile'], errs

def run_tb(m, vseed, nvec=3, tol=0.5000001):
    """One psweep point of the testbench, with its handshake on the grid."""
    ex = Exec(m, vdd=VDD)
    ex.initial()
    t_rdy_x = cgrid(1.0e-9 + 0.05e-9)           # power-up: en at 1 ns, rdy crosses ~50 ps later
    rows, t_s, lat, iss, e = [], [], [], [], []
    t_last = 0.0
    for k in range(nvec):
        t0 = cgrid(cgrid(t_rdy_x + 150e-12) + 10e-12)   # start pulse, then the tile's cross
        xs = [X(i, k, vseed) for i in range(NR)]
        ex.env['vx'] = [VDD * x / XMAX for x in xs]
        ex.env['fq_cnt'] = 0
        ex.start(t0)
        codes = list(ex.env['code'])
        codes = [min(max(c, -128), 127) for c in codes]
        t_lat, t_iss, e_op = ex.env['t_lat'], ex.env['t_iss'], ex.env['e_op']
        due = max(t0 + t_lat, t_last + 200e-12 + 100e-12)
        t_last = due
        t_done_x = cgrid(cgrid(due) + 60e-12)
        t_rdy_x = cgrid(cgrid(t0 + t_iss) + 10e-12)
        lat.append(t_done_x - t0)
        iss.append(t_rdy_x - t0)
        e.append(e_op)
        g = golden(k, vseed)
        for j in range(NC):
            want = min(max(g[j] / YLSB, -128), 127)
            err = codes[j] - want
            rows.append(dict(vec=k, col=j, got=codes[j], want=want, ok=int(abs(err) <= tol), err=err))
        t_s.append(t0)
    return rows, lat, iss, e, (t_lat, t_iss)

def monte_carlo(arch, nseed=8, nvec=30, params=None):
    """Typical corner: independent tile instances (seed) and activation streams."""
    m, _ = tile(arch, ideal=False)
    errs = []
    for sd in range(nseed):
        ex = Exec(m, params=dict(params or {}, seed=11 + 7 * sd), vdd=VDD)
        ex.initial()
        for k in range(nvec):
            vs = 1 + (sd * 37 + k) % 997
            xs = [X(i, k, vs) for i in range(NR)]
            ex.env['vx'] = [VDD * x / XMAX for x in xs]
            ex.env['fq_cnt'] = 0
            ex.start(1e-9 + k * 1e-6)
            g = golden(k, vs)
            for j in range(NC):
                c = min(max(ex.env['code'][j], -128), 127)
                w = g[j] / YLSB
                if -128 <= w <= 127:
                    errs.append(c - w)
    n = len(errs)
    rms = math.sqrt(sum(x * x for x in errs) / n)
    mean = sum(errs) / n
    # error beyond the ideal quantiser: rms of (code - y/4) includes 1/sqrt(12) = 0.29 LSB
    excess = math.sqrt(max(rms * rms - 1 / 12.0, 0))
    return dict(n=n, rms_lsb=rms, mean_lsb=mean, excess_lsb=excess,
                p_ok15=sum(abs(x) <= 1.5 for x in errs) / n, max_lsb=max(abs(x) for x in errs))

def main():
    out = {}
    for a in ARCHS:
        res = {}
        for ideal in (True, False):
            m, errs = tile(a, ideal)
            tol = 0.5000001 if ideal else 1.5
            allrows, L, S, E = [], [], [], []
            for vs in (1, 2, 3):
                rows, lat, iss, e, intr = run_tb(m, vs, tol=tol)
                allrows += [dict(r, vseed=vs) for r in rows]
                L += lat; S += iss; E += e
            t_iss_m = sum(S) / len(S)
            e_vec = sum(E) / len(E)
            rms = math.sqrt(sum(r['err'] ** 2 for r in allrows) / len(allrows))
            res['ideal' if ideal else 'typ'] = dict(
                lint=errs, n_ok=sum(r['ok'] for r in allrows), n=len(allrows),
                lat_ns=1e9 * sum(L) / len(L), iss_ns=1e9 * t_iss_m,
                t_lat_ns=1e9 * intr[0], t_iss_ns=1e9 * intr[1],
                e_vec_pJ=1e12 * e_vec,
                tops_tb=2 * NR * NC / t_iss_m / 1e12, tops_intr=2 * NR * NC / intr[1] / 1e12,
                tops_w=2 * NR * NC / e_vec / 1e12, rms_lsb=rms,
                max_lsb=max(abs(r['err']) for r in allrows), rows=allrows)
        res['mc'] = monte_carlo(a)
        out[a] = res
        i, t, mc = res['ideal'], res['typ'], res['mc']
        print(f"{a:16s} ideal {i['n_ok']:2d}/{i['n']}  typ {t['n_ok']:2d}/{t['n']}  "
              f"lat {t['t_lat_ns']:6.2f} ns  iss {t['t_iss_ns']:6.2f} ns  E {t['e_vec_pJ']:7.2f} pJ  "
              f"TOPS {t['tops_intr']:6.3f}  TOPS/W {t['tops_w']:6.1f}  MC rms {mc['rms_lsb']:.2f} "
              f"excess {mc['excess_lsb']:.2f}  P(|e|<=1.5) {mc['p_ok15']:.3f}  max {mc['max_lsb']:.1f}")
    os.makedirs(os.path.join(ROOT, 'sim', 'results'), exist_ok=True)
    json.dump(out, open(os.path.join(ROOT, 'sim', 'results', 'mirror.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
