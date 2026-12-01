"""D at 6 bits with a proper error bar: nseq 192, 4 (token draw, tile seed) pairs (token seeds 11..14, tile seeds 1..4), the mapping floor.py picked.
 python3 finalcheck.py VIEW  -> results/final/VIEW.json. verdict: PASS if mean + 2 s.e. <= 0.05, FAIL if mean - 2 s.e. > 0.05, else UNRESOLVED."""
import json, os, statistics as st, sys
import numpy as np
import floor as F
view = sys.argv[1]
n = F.Net(1)
enc = json.load(open(os.path.join(F.HERE, 'results', 'v2', view + '.json')))['bits']['6']['best']['enc']
nr = F.native_nr(view)
d, snr, clip = [], [], []
for k in range(4):
    n.tokens = lambda m, rng_seed=5, _t=11 + k: F.M.batch(n.va, m, np.random.default_rng(_t))
    ex = F.evaluate(n, view, None, 6, enc or 'off', nr, 192, 1, backend='exact')['loss']
    r = F.evaluate(n, view, {}, 6, enc, nr, 192, 1 + k)
    d.append(r['loss'] - ex); snr.append(r['snr_pool']); clip.append(r['clip'])
se = st.stdev(d) / 2
verdict = 'PASS' if st.mean(d) + 2 * se <= 0.05 else 'FAIL' if st.mean(d) - 2 * se > 0.05 else 'UNRESOLVED'
res = dict(view=view, enc=enc, nseq=192, d=d, mean=st.mean(d), sd=st.stdev(d), se=se, snr=st.mean(snr), clip=st.mean(clip), verdict=verdict)
os.makedirs(os.path.join(F.HERE, 'results', 'final'), exist_ok=True)
json.dump(res, open(os.path.join(F.HERE, 'results', 'final', view + '.json'), 'w'), indent=1)
print(f"{view:16s} {verdict:10s} D {res['mean']:+.4f} +- {se:.4f} s.e. (sd {res['sd']:.4f}, 4 draws) SNR {res['snr']:.1f} clip {100 * res['clip']:.2f} %")
