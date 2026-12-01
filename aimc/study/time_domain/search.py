"""Bounded sizing search for TOPS/mm2 on inclusive area, rows held. Declared before any result: wa in {2,3}, l in {0.5,0.75,1.0}, wb = 2 wa, r = 3 (6 designs),
8 corners, 48 sequences, 2 seeds, split only. Gain correction included (kn scaled, kn_gain.py, smallest fitted improvement over the corners), its hardware is in the area.
  python3 search.py sim | floor | table"""
import concurrent.futures as cf, json, os, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent
sys.argv = ['x'] + sys.argv[1:] if len(sys.argv) > 1 else ['x', 'table']
mode = sys.argv[1]
CORN = [('tt', 27, 1.8), ('ss', -40, 1.62), ('ss', 125, 1.62), ('ff', -40, 1.95), ('ff', 125, 1.95), ('sf', -40, 1.62), ('sf', -40, 1.8), ('fs', -40, 1.62)]
SENS = [('tt', 27, 1.8), ('ss', -40, 1.62), ('sf', -40, 1.8)]
DES = [dict(wa=wa, wb=2 * wa, l=l) for wa in (2.0, 3.0) for l in (0.5, 0.75, 1.0)]
nm = lambda d: f"wa{d['wa']:g}_l{d['l']:g}"
if mode == 'sim':
    import sim_stage as S, json as j
    card = json.load(open(S.AIMC / 'flow/kit/sky130A/card.json'))
    for d in DES:
        sz = S.with_wire(dict(wa=d['wa'], wb=d['wb'], r=3.0, lc=d['l'], lp=d['l']), card)
        rec = {'sz': sz, 'points': {}}
        P = ((0, 0), (7, 7), (15, 7))
        with cf.ThreadPoolExecutor(3) as ex:
            jobs = [(c, p) for c in CORN for p in P]
            for (c, p), r in zip(jobs, ex.map(lambda q: S.run(*q[0], sz, *q[1]), jobs)):
                rec['points'].setdefault('/'.join(map(str, c)), {})[f'{p[0] * p[1]}'] = r
            for c in SENS: rec['points']['/'.join(map(str, c))]['sens'] = S.characterize(sz, c, ex=ex)['sens']
        json.dump(rec, open(H / f"results/search_{nm(d)}.json", 'w'), indent=1); print(nm(d), 'sim done', flush=True)
else:
    sys.argv = ['x']                                                # derive reads argv; set the SIM file per design
    import derive as DV
    import inclusive_area as IA
    G = min(10 ** (-(x['split']['fit']['worst_layer'] - x['split']['raw']['worst_layer']) / 20) for x in json.load(open(H / 'results/kn_gain.json')).values())
    def points(d):
        DV.SIM = json.load(open(H / f"results/search_{nm(d)}.json"))
        pi = {c: DV.n03(*c, 'split') for c in CORN}
        hw = {k: max(x[1][k] for x in pi.values()) for k in ('n_coarse', 'n_fine')}; nt = max(x[0]['n_tdc'] for x in pi.values())
        out = {}
        for c, (p, i) in pi.items():
            p = dict(p); p['kn'] *= G; p['n_tdc'] = nt
            out[c] = (p, i, IA.inclusive(p, i, DV.SIM['sz'], DV.CARD, hw['n_coarse'], hw['n_fine']))
        return out
    if mode == 'floor':
        tasks = [(d, c) for d in DES for c in CORN]
        def go(t):
            d, c = t; out = H / f"results/search_floor_{nm(d)}_{'_'.join(map(str, c))}.json"
            if out.exists(): return
            p = points_cache[nm(d)][c][0]
            subprocess.run(['python3', 'floor.py', 'eval', 'n03_tdac', '--bits', '6', '--enc', 'split', '--seeds', '1,2', '--temp', str(c[1] + 273.15),
                            '--params', ','.join(f'{k}={v!r}' for k, v in p.items()), '--json', str(out)], cwd=H.parent / 'phase1', check=True, capture_output=True,
                           env={**os.environ, 'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1'})
        points_cache = {nm(d): points(d) for d in DES}
        with cf.ThreadPoolExecutor(3) as ex: list(ex.map(go, tasks))
    # table + selection
    rows = []
    for d in DES:
        pts = points(d)
        for c, (p, i, a) in pts.items():
            f = H / f"results/search_floor_{nm(d)}_{'_'.join(map(str, c))}.json"
            if not f.exists(): continue
            m = json.load(open(f))['bits']['6']['mappings'][0]
            rows.append(dict(design=nm(d), corner='/'.join(map(str, c)), D=m['d_loss'], snr=m['snr_min'], clip=m['clip'], t_iss=m['t_iss'], tops=m['tops'],
                             tile_mm2=a['tile_mm2'], tops_mm2=m['tops'] / a['tile_mm2'], sigma_tdc=p['sigma_tdc'], sigma_tl=p['sigma_tl'], kn_eff=p['kn'],
                             ok=m['d_loss'] <= .04 and m['clip'] <= .016 and m['snr_min'] >= 26.1))
    json.dump(rows, open(H / 'results/search_table.json', 'w'), indent=1)
    for d in DES:
        R = [r for r in rows if r['design'] == nm(d)]
        if not R: continue
        print(f"{nm(d)}: area {R[0]['tile_mm2']:.1f} mm2  " + ' | '.join(f"{r['corner']} D {r['D']:+.3f} snr {r['snr']:.1f} {r['tops_mm2']:.3f} {'OK' if r['ok'] else 'x'}" for r in R))
