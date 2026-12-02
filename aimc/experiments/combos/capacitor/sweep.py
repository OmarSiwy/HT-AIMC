"""Calibrated window curve. For each case: n on a grid at 192 x 4 in the corner that is worst without noise (distort.json) and at TT/27; D(n) fitted as a + b n^2 (common random numbers; one D has a scatter of about 0.002), n* where the fit reaches 0.033 and the worst layer 26.6 dB; then size at n* and report three corners. -> sweep.json
usage: sweep.py [filter]"""
import itertools, json, math, os, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import combo, tile
from compare7 import SWEEP, BASE
OUT = os.path.join(tile.H_, 'sweep.json'); NS = (1.2, 1.5, 1.8, 2.1)
DIST = {t: json.load(open(os.path.join(tile.H_, f))) for t, f in ((0.70, 'distort.json'), (0.63, 'distort_top0.63.json')) if os.path.exists(os.path.join(tile.H_, f))}
def worst(dev, W, base, tab, top):
    s = [x for x in DIST[top] if x['dev'] == dev and abs(x['W']-W) < 1e-9 and x['base'] == base and x['tab'] == tab]
    return min(s, key=lambda x: x['worst_dB'])['cor']
CASES = {}                                                                      # name -> dict(dev, W, base, tab, size kw)
for dev in ('pmos_slvt', 'nmos_slvt'):
    for W in (0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50):
        CASES[f'{dev}/W{W:.2f}/top0.70'] = dict(dev=dev, W=W, base='hi', tab='TT27', top=0.70)
        CASES[f'{dev}/W{W:.2f}/top0.63'] = dict(dev=dev, W=W, base='hi', tab='TT27', top=0.63)
        if W >= 0.40: CASES[f'{dev}/W{W:.2f}/top0.63/die'] = dict(dev=dev, W=W, base='hi', tab='die', top=0.63)
for W in (0.25, 0.35): CASES[f'pmos_slvt/W{W:.2f}/top0.70/lo'] = dict(dev='pmos_slvt', W=W, base='lo', tab='TT27', top=0.70)
for c in CASES.values(): c['skw'] = dict(top=c['top'])
def run1(a):
    name, n, cor = a; c = CASES[name]; d = combo.best(n, c['W'], dev=c['dev'], **c['skw']); r = tile.run(combo.tileopt(d, c['dev'], c['W'], base=c['base'], tab=c['tab'], cor=cor, top=c['top'], **c.get('tkw', {}))); return name, n, cor, r['D'], r['worst_dB'], float(r['gain_dev']), r['vmax_mV']
def nstar(h):
    n = np.array([x[0] for x in h]); D = np.array([x[1] for x in h]); w = np.array([x[2] for x in h]); b, a = np.polyfit(n**2, D, 1); e, f = np.polyfit(np.log(n), w, 1)
    return min(math.sqrt(max(0.033-a, 0)/b) if b > 0 else 0, math.exp((26.6-f)/e) if e < 0 else 9), float(a), float(b)
def main():
    out = json.load(open(OUT)) if os.path.exists(OUT) else {}; pick = [k for k in CASES if (len(sys.argv) < 2 or sys.argv[1] in k) and k not in out]
    J = [(k, n, c) for k in pick for c in sorted({worst(*[CASES[k][a] for a in ('dev', 'W', 'base', 'tab', 'top')]), 'TT/27'}) for n in NS]
    with ProcessPoolExecutor(5) as ex: R = list(ex.map(run1, J))
    for k in pick:
        hist = {}
        for name, n, cor, D, w, g, v in R:
            if name == k: hist.setdefault(cor, []).append((n, D, w, g, v))
        ns = {c: nstar(h)[0] for c, h in hist.items()}; n = min(ns.values()); c = CASES[k]
        if n > 0.8:
            d = combo.best(n, c['W'], dev=c['dev'], **c['skw']); sw = {nm: combo.best(n, kw.get('W', c['W'])*(1 if 'W' not in kw else c['W']/0.25), {**BASE, **kw}, dev=c['dev'], **c['skw']) for nm, kw in SWEEP}
            out[k] = dict(n=n, n_by_corner=ns, hist=hist, design={a: float(b) for a, b in d.items()}, B={nm: float(x['B100']) for nm, x in sw.items()}, Bsw={nm: float(x['B100_sw']) for nm, x in sw.items()}, A={nm: float(x['A']) for nm, x in sw.items()}, twatt={nm: float(x['tops_w']) for nm, x in sw.items()})
            print(f"{k:34s} n* {n:.2f} (by corner {', '.join(f'{c} {v:.2f}' for c, v in ns.items())}) B {d['B100']:.0f} slow {out[k]['B']['slow corner SS/-40/0.63']:.0f} fast {out[k]['B']['fast corner FF/125/0.77']:.0f} | switches at their level {out[k]['Bsw']['base']:.0f}/{out[k]['Bsw']['slow corner SS/-40/0.63']:.0f}/{out[k]['Bsw']['fast corner FF/125/0.77']:.0f} | {d['tops_w']:.0f} TOPS/W area {d['area_mm2']:.2f}", flush=True)
        else: out[k] = dict(n=n, n_by_corner=ns, hist=hist); print(k, 'does not pass: n*', ns, flush=True)
        json.dump(out, open(OUT, 'w'), indent=1)

if __name__ == '__main__': main()
