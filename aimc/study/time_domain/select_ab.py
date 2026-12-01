"""Two picks from results/search_table.json (rule fixed before any search result existed). Eligible = all three rows met at all 8 corners.
A: highest TOPS at 256 x 256 at tt/27/1.8. B: highest TOPS at the same area (TOPS/mm2 x 100 mm2, inclusive) at tt/27/1.8.
No eligible design -> no pick; the closest design (largest worst-corner slack) is printed and labelled as FAILING."""
import json
from pathlib import Path
H = Path(__file__).resolve().parent
def slack(r): return min((.04 - r['D']) / .04, (.016 - r['clip']) / .016, (r['snr'] - 26.1) / 26.1)
def picks(rows, ncorn=8):
    by = {}
    for r in rows: by.setdefault(r['design'], []).append(r)
    by = {d: R for d, R in by.items() if len(R) == ncorn}
    tt = lambda R: next(r for r in R if r['corner'] == 'tt/27/1.8')
    elig = {d: R for d, R in by.items() if all(slack(r) >= 0 for r in R)}
    if not elig:
        return None, None, max(by, key=lambda d: min(map(slack, by[d])), default=None)
    return max(elig, key=lambda d: tt(elig[d])['tops']), max(elig, key=lambda d: tt(elig[d])['tops_mm2']), None
mk = lambda d, D, tops, mm: dict(design=d, corner='tt/27/1.8', D=D, clip=.001, snr=28, tops=tops, tops_mm2=mm)
assert picks([mk('a', .03, 30, .2), mk('b', .03, 20, .4), mk('c', .05, 90, .9)], 1) == ('a', 'b', None)      # A and B may differ; a failing design never wins
assert picks([mk('c', .05, 90, .9)], 1) == (None, None, 'c')
if __name__ == '__main__':
    rows = json.load(open(H / 'results/search_table.json'))
    a, b, close = picks(rows)
    print('A:', a, ' B:', b, ' closest FAILING design:', close)
    for d in sorted({r['design'] for r in rows}):
        R = [r for r in rows if r['design'] == d]
        print(d, 'eligible' if all(slack(r) >= 0 for r in R) and len(R) == 8 else 'FAILS', f"worst slack {min(map(slack, R)):+.3f}",
              'failing corners:', [r['corner'] for r in R if slack(r) < 0])
    json.dump(dict(A=a, B=b, closest_failing=close), open(H / 'results/selection_ab.json', 'w'), indent=1)
