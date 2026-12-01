"""Copy of study/phase1/finalcheck.py with this corner's parameters and temperature, every mapping, and the lowest layer SNR of each draw.
usage: finalcheck.py VIEW CORNER ENC [bbd]  -> results/final_<view>_<corner>_<enc>.json"""
import json, statistics as st, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "phase1"))
import floor as F
view, corner, enc = sys.argv[1:4]
V = json.load(open(HERE / "params.json"))["views"][view]
prm = V["alternative_bbd_n_st4"][corner] if "bbd" in sys.argv else V["corners"][corner]["params"]
n, d, snr, clip, mins, ti, eo = F.Net(1), [], [], [], [], [], []
for k in range(4):
    n.tokens = lambda m, rng_seed=5, _t=11 + k: F.M.batch(n.va, m, np.random.default_rng(_t))
    ex = F.evaluate(n, view, None, 6, enc, F.native_nr(view), 192, 1, backend='exact')['loss']
    r = F.evaluate(n, view, prm, 6, enc, F.native_nr(view), 192, 1 + k, temp=273.15 + float(corner.split("/")[1]))
    d.append(r['loss'] - ex); snr.append(r['snr_pool']); clip.append(r['clip']); mins.append(r['snr_min']); ti.append(r['t_iss_max']); eo.append(r['e_op_tile'])
se = st.stdev(d) / 2
v = lambda bar: 'PASS' if st.mean(d) + 2.353 * se <= bar else 'FAIL' if st.mean(d) - 2.353 * se > bar else 'UNRESOLVED'
res = dict(view=view, corner=corner, enc=enc, bbd="bbd" in sys.argv, params=prm, nseq=192, d=d, mean=st.mean(d), se=se, snr_pool=st.mean(snr), snr_min_layers=mins, clip=st.mean(clip), t_iss=max(ti),
           verdict_005=v(0.05), verdict_004=v(0.04), **F.cost(max(ti), st.mean(eo), r['passes'], F.native_nr(view)), passes=r['passes'])
json.dump(res, open(HERE / f"results/final_{view}{'_bbd' if res['bbd'] else ''}_{corner.replace('/', '_')}_{enc}.json", "w"), indent=1)
