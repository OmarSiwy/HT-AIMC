"""Calibrate n per candidate (mean D of 4 seeds <= 0.033 and worst-layer min >= 26.6 dB at 192 x 4, TT/27), then 9 corners x seed 0 and +25 % noise. usage: run.py  -> final.json"""
import sys, json, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import size as S, tile_nd as T
from concurrent.futures import ProcessPoolExecutor
CASES = {'c06 W0.25 pmos (reference)': (0, .25, 'pmos_slvt', .70), 'hybrid W0.25 pmos': (1, .25, 'pmos_slvt', .70), 'c06 W0.35 nmos': (0, .35, 'nmos_slvt', .63), 'hybrid W0.35 nmos': (1, .35, 'nmos_slvt', .63), 'c06 W0.40 nmos': (0, .40, 'nmos_slvt', .63), 'hybrid W0.40 nmos': (1, .40, 'nmos_slvt', .63)}
NS = (1.3, 1.5, 1.7, 1.9, 2.1, 2.3)
def siz(a): nm, n = a; nd, W, dev, top = CASES[nm]; return nm, n, S.best(nd, W, dev, top, n)
def one(a): nm, n, cor, sd, ns = a[:5]; r = T.run({**S.acc_opts(a[5]), 'cor': cor, 'sd': sd, 'nscale': ns}); return (nm, n, cor, sd, ns), r['D'], r['worst_dB']
def main():
    out = {}; 
    with ProcessPoolExecutor(12) as ex:
        sized = {(nm, n): b for nm, n, b in ex.map(siz, [(nm, n) for nm in CASES for n in NS])}
        jobs = [(nm, n, 'TT/27', sd, 1.0, b) for (nm, n), b in sized.items() for sd in range(4)]
        R = list(ex.map(one, jobs)); acc = {}
        for (nm, n, *_), D, w in R: acc.setdefault((nm, n), []).append((D, w))
        chosen = {}
        for nm in CASES:
            h = [(n, sum(d for d, _ in acc[(nm, n)])/4, min(w for _, w in acc[(nm, n)]), [round(d, 4) for d, _ in acc[(nm, n)]]) for n in NS]; ok = [x[0] for x in h if x[1] <= 0.033 and x[2] >= 26.6]; chosen[nm] = max(ok) if ok else None; print(nm, 'hist', [(x[0], round(x[1], 4), round(x[2], 1)) for x in h], '-> n', chosen[nm], flush=True); out[nm] = dict(hist=h, n=chosen[nm])
        js, tag = [], []
        for nm, n in chosen.items():
            if n is None: continue
            b = sized[(nm, n)]
            for p in ('TT', 'SS', 'FF'):
                for t in ('-40', '27', '125'): js.append((nm, n, f'{p}/{t}', 0, 1.0, b))
            for sd in range(2): js.append((nm, n, 'TT/27', sd, 1.25, b))
        for (nm, n, cor, sd, ns), D, w in ex.map(one, js):
            out[nm].setdefault('corner' if ns == 1.0 else 'noise25', {})[cor if ns == 1.0 else f'seed{sd}'] = (round(D, 4), round(w, 1))
    for nm, n in chosen.items():
        if n is None: continue
        b = sized[(nm, n)]; out[nm].update(rr=b['rr'], area=b['a']['area'], area_d=b['a']['area_d'], tw=b['tw'], nil=b['nil'], fr=b['fr'], copies=b['copies'], geom={k: v for k, v in b['g'].items() if k != 'dev'}, dig=b['dig'] and {k: b['dig'][k] for k in ('N', 'lv', 'seg', 'period_ps')}, pk=b['pk'])
        c = out[nm]['corner']; st = out[nm].get('noise25', {}); print('%s n=%.1f: ' % (nm, n)+' '.join('%s %d (%+.0f%%) A %d' % (k, v[1], 100*(v[1]/S.BAR[k]-1), v[0]) for k, v in b['rr'].items()), '| area %.2f dig %.2f nil %d fr %.1f tops/w %.0f | corners worst D %.4f, worst dB %.1f | +25%% noise %s' % (b['a']['area'], b['a']['area_d'], b['nil'], b['fr'], b['tw'], max(v[0] for v in c.values()), min(v[1] for v in c.values()), st), flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'final.json'), 'w'), indent=1, default=str)
if __name__ == '__main__': main()
