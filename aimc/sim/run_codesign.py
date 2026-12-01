"""Execute the co-designed views (c01, c03, c04, d01) on their own data formats.

The golden is evaluated from the SAME macro text the Verilog-A testbench uses
(`XV, `WV, `YLSB in aimc_defs.vh), through vamini's expression evaluator, so the
Python side holds no second copy of the formats. For each configuration:
  - testbench replay (3 activation streams x 3 vectors) in ideal and typical mode
  - Monte Carlo at the typical corner: output SNR, error in LSB, energy per MAC
Writes sim/results/codesign.json.
"""
import json, math, os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from vamini import load, lint, Exec, Parser, lex, _expand, Module, Decl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INC = [os.path.join(ROOT, d) for d in ('lib', 'arch', 'tb')]
TB = os.path.join(ROOT, 'tb', 'tb_aimc_tile.va')
VDD, DT, KT = 0.8, 50e-12, 1.380649e-23 * 300.15

class MEval:
    """Evaluate preprocessor macros with Verilog integer / real semantics."""
    def __init__(self, macros):
        self.macros = macros
        m = Module('m')
        for n in ('a_', 'b_', 'c_'):
            m.decls[n] = Decl(n, 'integer')
        self.ex = Exec(m)
    def fn(self, call):
        node = Parser(lex(_expand(call, self.macros))).expr()
        def f(a=0, b=0, c=0):
            e = self.ex.env
            e['a_'], e['b_'], e['c_'] = a, b, c
            return self.ex.ev(node)[0]
        return f
    def val(self, name):
        return self.fn('`' + name)()

def cgrid(t):
    return math.ceil(t / DT - 1e-9) * DT

def build(arch, ideal, defs):
    d = {'ARCH_' + arch.upper(): '1'}
    d.update({k: str(v) for k, v in defs.items()})
    if ideal:
        d['AIMC_IDEAL'] = '1'
    mods, macros = load(TB, INC, d)
    errs = sum((lint(m, mods) for m in mods.values()), [])
    me = MEval(macros)
    fmt = dict(NR=int(me.val('NR')), NC=int(me.val('NC')), YLSB=float(me.val('YLSB')),
               XV=me.fn('`XV(a_, b_, c_)'), WV=me.fn('`WV(a_, b_, c_)'),
               XC=me.fn('`XCODE(a_, b_, c_)'))
    return mods['aimc_tile'], errs, fmt

def vector(ex, fmt, W, k, vs, t0):
    NR, NC = fmt['NR'], fmt['NC']
    ex.env['vx'] = [VDD * fmt['XC'](i, k, vs) / 15.0 for i in range(NR)]
    ex.env['fq_cnt'] = 0
    ex.start(t0)
    xv = [fmt['XV'](i, k, vs) for i in range(NR)]
    out = []
    for j in range(NC):
        y = sum(xv[i] * W[i][j] for i in range(NR))
        c = min(max(ex.env['code'][j], -128), 127)
        out.append((c, y / fmt['YLSB']))
    return out

def run(arch, defs=None, params=None, nseed=4, nvec=12, label=''):
    defs, params = defs or {}, params or {}
    res = dict(arch=arch, defs=defs, params=params, label=label)
    for ideal in (True, False):
        m, errs, fmt = build(arch, ideal, defs)
        NR, NC = fmt['NR'], fmt['NC']
        W = [[fmt['WV'](i, j, 1) for j in range(NC)] for i in range(NR)]
        tol = 0.5000001 if ideal else 1.5
        nok = n = 0
        t0 = 1.25e-9
        # the ideal build keeps every effect neutral: structural parameters only
        pp = {k: v for k, v in params.items() if not (ideal and k.startswith('sigma_'))}
        ex = Exec(m, params=pp, vdd=VDD)
        ex.initial()
        for vs in (1, 2, 3):
            for k in range(3):
                for c, want in vector(ex, fmt, W, k, vs, t0):
                    w = min(max(want, -128), 127)
                    nok += abs(c - w) <= tol
                    n += 1
        key = 'ideal' if ideal else 'typ'
        res[key] = dict(n_ok=int(nok), n=n, lint=errs)
        if not ideal:
            res.update(NR=NR, NC=NC, YLSB=fmt['YLSB'],
                       t_lat_ns=1e9 * ex.env['t_lat'], t_iss_ns=1e9 * ex.env['t_iss'])
            # Monte Carlo: independent tile instances and activation streams
            sig = err = 0.0
            es, ok15, cnt, emax = [], 0, 0, 0.0
            for sd in range(nseed):
                ex = Exec(m, params=dict(params, seed=11 + 7 * sd), vdd=VDD)
                ex.initial()
                for k in range(nvec):
                    vs = 1 + (sd * 37 + k) % 997
                    for c, want in vector(ex, fmt, W, k, vs, 1e-9 + k * 1e-6):
                        if -128 <= want <= 127:
                            e = c - want
                            sig += want * want
                            err += e * e
                            ok15 += abs(e) <= 1.5
                            emax = max(emax, abs(e))
                            cnt += 1
                    es.append(ex.env['e_op'])
            rms = math.sqrt(err / cnt)
            e_vec = sum(es) / len(es)
            res.update(mc_n=cnt, rms_lsb=rms, excess_lsb=math.sqrt(max(rms * rms - 1 / 12.0, 0)),
                       p_ok15=ok15 / cnt, max_lsb=emax, snr_db=10 * math.log10(sig / err),
                       sig_lsb=math.sqrt(sig / cnt), e_vec_pJ=1e12 * e_vec,
                       fj_per_mac=1e15 * e_vec / (NR * NC),
                       tops=2 * NR * NC / ex.env['t_iss'] / 1e12, tops_w=2 * NR * NC / e_vec / 1e12)
    return res

def quiet_cmp(blk, c_cell=7 * 0.15e-15 + 0.1e-15):
    """Comparator sized to half the kT/C noise of the segment line pair. Energy per
    decision follows 5 fJ at 300 uV, scaled by 1/sigma^2; 3 of 8 decisions need it."""
    s_line = math.sqrt(2 * KT / (blk * c_cell))
    s_cmp = min(0.5 * s_line, 300e-6)
    e_cmp = 0.0 if s_cmp >= 300e-6 else (3.0 / 8.0) * 5e-15 * (300e-6 / s_cmp) ** 2
    return dict(sigma_cmp=s_cmp, e_cmp=e_cmp)

CONFIGS = [
    # the K sweep: one segment per column, comparator sized to the line noise
    ('c01_tall_seg', dict(NR=16), quiet_cmp(16), 'K = 16'),
    ('c01_tall_seg', dict(NR=64), quiet_cmp(64), 'K = 64'),
    ('c01_tall_seg', dict(NR=256), quiet_cmp(256), 'K = 256'),
    ('c01_tall_seg', dict(NR=1024), quiet_cmp(1024), 'K = 1024'),
    ('c01_tall_seg', dict(NR=1024), dict(sigma_cmp=300e-6, e_cmp=0), 'K = 1024, 300 uV comparator'),
    ('c01_tall_seg', dict(NR=256, BLK=64), quiet_cmp(64), 'K = 256 in 4 segments of 64'),
    ('c01_tall_seg', dict(NR=64, BLK=16, EMAX=2, ESCL=2.6), quiet_cmp(16), 'K = 64, block exponents 0..2 per 16 rows'),
    ('c01_tall_seg', dict(NR=64), dict(quiet_cmp(64), n_avg=4), 'K = 64, 4 conversions averaged'),
    ('c01_tall_seg', dict(NR=64), dict(quiet_cmp(64), n_reuse=1), 'K = 64, weights reloaded every vector'),
    ('c03_log_ramp', dict(NR=64), {}, 'K = 64, log codes'),
    ('c03_log_ramp', dict(NR=256), dict(sigma_cmp=150e-6, e_cmp=(3.0 / 8.0) * 5e-15 * 4), 'K = 256, log codes'),
    ('c04_lora_border', dict(NR=64), quiet_cmp(64), 'K = 64, base + rank-2 border'),
    ('c04_lora_border', dict(NR=256), quiet_cmp(256), 'K = 256, base + rank-2 border'),
    ('d01_dig_tree', dict(NR=64), {}, 'K = 64, digital'),
    ('d01_dig_tree', dict(NR=256), {}, 'K = 256, digital'),
    ('d01_dig_tree', dict(NR=64, BLK=16, EMAX=2, ESCL=2.6), {}, 'K = 64, block exponents, digital'),
]

if __name__ == '__main__':
    out = []
    for arch, defs, params, label in CONFIGS:
        t = time.time()
        big = defs.get('NR', 64) >= 1024
        r = run(arch, defs, params, nseed=2 if big else 4, nvec=10 if big else 12, label=label)
        out.append(r)
        print(f"{arch:16s} {label:42s} ideal {r['ideal']['n_ok']:2d}/{r['ideal']['n']} typ {r['typ']['n_ok']:2d}/{r['typ']['n']} "
              f"SNR {r['snr_db']:5.1f} dB  exc {r['excess_lsb']:.2f} LSB  P15 {r['p_ok15']:.3f}  "
              f"{r['fj_per_mac']:7.2f} fJ/MAC  iss {r['t_iss_ns']:.2f} ns  [{time.time() - t:.0f} s]", flush=True)
        if r['ideal']['lint'] or r['typ']['lint']:
            print('   LINT', r['ideal']['lint'][:3])
    os.makedirs(os.path.join(ROOT, 'sim', 'results'), exist_ok=True)
    json.dump(out, open(os.path.join(ROOT, 'sim', 'results', 'codesign.json'), 'w'), indent=1)
