"""Provenance check for the search (exit 1 on any mismatch).
  params : the parameters each search_floor_*.json actually ran with, against a fresh derivation with the current derive.py
  resim  : all six search_wa*.json simulated again into $P2_SCRATCH and compared value for value (run only when no other simulator of ours runs)"""
import json, os, sys
from pathlib import Path
H = Path(__file__).resolve().parent
what = sys.argv[1]; sys.argv = ['x']
bad = n = 0
if what == 'params':
    sys.argv = ['x', 'table']
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        import importlib.util
        s = importlib.util.spec_from_file_location('srch', H / 'search.py'); m = importlib.util.module_from_spec(s)
        keep = (H / 'results/search_table.json').read_bytes() if (H / 'results/search_table.json').exists() else None
        s.loader.exec_module(m)
    for d in m.DES:
        pts = m.points(d)
        for c, (p, i, a) in pts.items():
            f = H / f"results/search_floor_{m.nm(d)}_{'_'.join(map(str, c))}.json"
            if not f.exists(): continue
            ran = json.load(open(f))['params']; n += 1
            if set(ran) != set(p) or any(abs(ran[k] - p[k]) > 1e-12 * abs(p[k]) for k in p): bad += 1; print('MISMATCH', f.name, {k: (ran.get(k), p[k]) for k in p if ran.get(k) != p[k]})
else:
    import concurrent.futures as cf, sim_stage as S
    card = json.load(open(S.AIMC / 'flow/kit/sky130A/card.json'))
    P = ((0, 0), (7, 7), (15, 7))
    for f in sorted((H / 'results').glob('search_wa*.json')):
        old = json.load(open(f)); sz = old['sz']
        assert S.with_wire({k: v for k, v in sz.items() if k != 'cw'}, card) == sz
        with cf.ThreadPoolExecutor(3) as ex:
            for key, pt in old['points'].items():
                c, T, v = key.split('/'); c = (c, int(T), float(v))
                for p, r in zip(P, ex.map(lambda p: S.run(*c, sz, *p), P)):
                    n += 1
                    if r != pt[f'{p[0] * p[1]}']: bad += 1; print('MISMATCH', f.name, key, p)
                if 'sens' in pt:
                    n += 1
                    if S.characterize(sz, c, ex=ex)['sens'] != pt['sens']: bad += 1; print('MISMATCH sens', f.name, key)
print(what, 'compared', n, 'mismatches', bad); sys.exit(bad > 0 or n == 0)
