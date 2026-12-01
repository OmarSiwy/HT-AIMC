"""Mirror of tb/tb_ml_layer.va: execute a tile on the trained-layer slice (data format Q,
tb/ml_data.vh) and compute what the testbench reports: output SNR, ENOB, clip rate,
issue interval, energy per MAC, energy per token of a 70-billion-MAC model.

Also lints tb_ml_layer.va, checks the ideal build is bit-true on the layer data, and
compares the executed SNR with the closed-form noise budget that sim/ml_model.py
uses at network scale. Writes sim/results/ml_layer.json.
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from vamini import load, lint, Exec
from run_codesign import MEval, ROOT, INC, VDD, KT, quiet_cmp

TBML = os.path.join(ROOT, 'tb', 'tb_ml_layer.va')
MACS_PER_TOKEN = 70e9

def build(arch, ideal, extra):
    d = {'ARCH_' + arch.upper(): '1', 'FMT_ML': '1'}
    d.update({k: str(v) for k, v in extra.items()})
    if ideal:
        d['AIMC_IDEAL'] = '1'
    mods, macros = load(TBML, INC, d)
    errs = sum((lint(m, mods) for m in mods.values()), [])
    me = MEval(macros)
    f = dict(NR=int(me.val('NR')), NC=int(me.val('NC')), NV=int(me.val('ML_NV')), YLSB=float(me.val('YLSB')),
             XV=me.fn('`XV(a_, b_, c_)'), WV=me.fn('`WV(a_, b_, c_)'), XC=me.fn('`XCODE(a_, b_, c_)'),
             name=macros['ML_NAME'][1].strip('"'))
    return mods['aimc_tile'], errs, f

def run(arch, extra=None, params=None, nseed=8, label=''):
    extra, params = extra or {}, params or {}
    res = dict(arch=arch, label=label, params=params)
    for ideal in (True, False):
        m, errs, f = build(arch, ideal, extra)
        NR, NC, NV = f['NR'], f['NC'], f['NV']
        W = [[f['WV'](i, j, 1) for j in range(NC)] for i in range(NR)]
        X = [[f['XV'](i, k, 0) for i in range(NR)] for k in range(NV)]
        XC = [[f['XC'](i, k, 0) for i in range(NR)] for k in range(NV)]
        want = [[sum(X[k][i] * W[i][j] for i in range(NR)) / f['YLSB'] for j in range(NC)] for k in range(NV)]
        seeds = [11] if ideal else [11 + 7 * s for s in range(nseed)]
        ps = pn = 0.0
        nclip = nout = nexact = 0
        es, per_seed = [], []
        for sd in seeds:
            pp = {k: v for k, v in params.items() if not (ideal and k.startswith('sigma_'))}
            ex = Exec(m, params=dict(pp, seed=sd), vdd=VDD)
            ex.initial()
            s1 = n1 = 0.0
            for k in range(NV):
                ex.env['vx'] = [VDD * c / 15.0 for c in XC[k]]
                ex.env['fq_cnt'] = 0
                ex.start(1.25e-9 + k * 2e-9)
                es.append(ex.env['e_op'])
                for j in range(NC):
                    cy = min(max(ex.env['code'][j], -128), 127)
                    w = want[k][j]
                    if -128 <= w <= 127:
                        s1 += w * w
                        n1 += (cy - w) ** 2
                    nexact += abs(cy - w) <= 0.5000001
                    nclip += cy <= -128 or cy >= 127
                    nout += 1
            ps += s1
            pn += n1
            per_seed.append(10 * math.log10(s1 / max(n1, 1e-12)))
        if ideal:
            res['ideal'] = dict(n_ok=nexact, n=nout, lint=errs)
        else:
            snr = 10 * math.log10(ps / pn)
            e_mac = sum(es) / len(es) / (NR * NC)
            t_iss = ex.env['t_iss']
            res.update(layer=f['name'], NR=NR, NC=NC, NV=NV, YLSB=f['YLSB'], lint=errs,
                       snr_db=snr, snr_min_seed=min(per_seed), snr_max_seed=max(per_seed),
                       enob=(snr - 1.76) / 6.02, clip=nclip / nout, sig_lsb=math.sqrt(ps / (len(seeds) * NV * NC)),
                       t_lat_ns=1e9 * ex.env['t_lat'], t_iss_ns=1e9 * t_iss, gmac_per_s=NR * NC / t_iss / 1e9,
                       fj_per_mac=1e15 * e_mac, mj_per_token=1e3 * e_mac * MACS_PER_TOKEN, tops_per_w=2 / e_mac / 1e12)
            if arch == 'c01_tall_seg':
                # closed-form budget in output LSB: kT/C of line + dummy, comparator, offset, rounding
                c_line = NR * (7 * 0.15e-15 + 0.1e-15)
                v_lsb = 0.8 * 0.15e-15 / (8.0 * c_line) * f['YLSB']
                n_avg = params.get('n_avg', 1)
                var = ((2 * KT / c_line + params.get('sigma_cmp', 300e-6) ** 2) / n_avg + 100e-6 ** 2) / v_lsb ** 2 + 1 / 12.0
                res['snr_model_db'] = 10 * math.log10(ps / (len(seeds) * NV * NC) / var)
    return res

CONFIGS = [
    ('c01_tall_seg', {}, quiet_cmp(64), 'as trained'),
    ('c01_tall_seg', {'ML_ROT': 1}, quiet_cmp(64), 'rotated basis'),
    ('c01_tall_seg', {}, dict(quiet_cmp(64), n_avg=4), 'as trained, 4 conversions averaged'),
    ('c01_tall_seg', {}, dict(sigma_cmp=300e-6, e_cmp=0), 'as trained, 300 uV comparator'),
    ('d01_dig_tree', {}, {}, 'as trained, digital'),
]

if __name__ == '__main__':
    out = []
    for arch, extra, params, label in CONFIGS:
        r = run(arch, extra, params, label=label)
        out.append(r)
        mdl = f"  model {r['snr_model_db']:.1f} dB" if 'snr_model_db' in r else ''
        print(f"{arch:14s} {label:36s} ideal {r['ideal']['n_ok']}/{r['ideal']['n']}  SNR {r['snr_db']:.1f} dB "
              f"[{r['snr_min_seed']:.1f} to {r['snr_max_seed']:.1f}]{mdl}  ENOB {r['enob']:.1f}  clip {r['clip'] * 100:.1f} %  "
              f"{r['fj_per_mac']:.2f} fJ/MAC  {r['mj_per_token']:.2f} mJ/token  iss {r['t_iss_ns']:.2f} ns  lint {len(r['lint'])}")
        for e_ in r['lint'][:5]:
            print('   ', e_)
    json.dump(out, open(os.path.join(ROOT, 'sim', 'results', 'ml_layer.json'), 'w'), indent=1)
