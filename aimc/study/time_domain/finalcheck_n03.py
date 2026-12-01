"""study/phase1/finalcheck.py's procedure (192 sequences, 4 (token draw, tile seed) pairs, 6 bit), with derived parameters and the frozen rows.
  python3 finalcheck_n03.py PARAMS.json CORNER/T/V ENC OUT.json"""
import json, os, statistics as st, sys
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / 'phase1'))
import numpy as np
import floor as F
pj, corner, enc, out = sys.argv[1:]
prm = json.load(open(H / pj))['views']['n03_tdac'][f'{corner}/{enc}']['params']
temp = float(corner.split('/')[1]) + 273.15
n = F.Net(1); d, smin, pool, clip, tiss, eop = [], [], [], [], [], []
for k in range(4):
    n.tokens = lambda m, rng_seed=5, _t=11 + k: F.M.batch(n.va, m, np.random.default_rng(_t))
    ex = F.evaluate(n, 'n03_tdac', None, 6, enc, 16, 192, 1, backend='exact')['loss']
    r = F.evaluate(n, 'n03_tdac', prm, 6, enc, 16, 192, 1 + k, temp=temp)
    d.append(r['loss'] - ex); smin.append(r['snr_min']); pool.append(r['snr_pool']); clip.append(r['clip']); tiss.append(r['t_iss_max']); eop.append(r['e_op_tile'])
m, se, T3 = st.mean(d), st.stdev(d) / 2, 2.353
v = lambda bar: 'PASS' if m + T3 * se <= bar else 'FAIL' if m - T3 * se > bar else 'UNRESOLVED'
c = F.cost(max(tiss), st.mean(eop), 4 if enc == 'split' else 2, 16)
res = dict(view='n03_tdac', corner=corner, enc=enc, d=d, mean=m, se=se, verdict_005=v(.05), verdict_004=v(.04), snr_min=min(smin), snr_min_draws=smin, snr_pool=st.mean(pool),
           clip=st.mean(clip), t_iss=max(tiss), snr_row_26p1=min(smin) >= 26.1, **c)
json.dump(res, open(H / 'results' / out, 'w'), indent=1)
print(f"{corner} {enc} D {m:+.4f} +- {se:.4f} 0.05:{v(.05)} 0.04:{v(.04)} snr_min {min(smin):.2f} (>=26.1 {min(smin) >= 26.1}) t_iss {max(tiss) * 1e9:.3f} ns TOPS {c['tops']:.1f} TOPS/W {c['tops_w']:.2f}")
