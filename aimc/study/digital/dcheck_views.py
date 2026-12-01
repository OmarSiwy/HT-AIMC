"""d01 and a10 with the output LSB rounded UP to a power of two (what their shift-only output unit implements), 4 draws, 192 sequences, 6 bits; and the shift range needed.
python3 dcheck_views.py OUT.json. floor.Layer.calibrate is wrapped from here (monkeypatch); nothing in study/phase1 is edited."""
import os, sys, json, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'phase1'))
import numpy as np, floor as F
cal0 = F.Layer.calibrate
MODE, SH = [''], []
def cal(self, xc):
    cal0(self, xc)
    if MODE[0] == 'pow2':
        self.tiles = [2.0 ** np.ceil(np.log2(t)) for t in self.tiles]
    SH.append((float(min(np.log2(t).min() for t in self.tiles)), float(max(np.log2(t).max() for t in self.tiles))))
F.Layer.calibrate = cal
res = []
n = F.Net(1)
for view, enc in (('d01_dig_tree', None), ('a10_sa_ref', 'off')):
    nr = F.native_nr(view)
    for mode in ('cont', 'pow2'):
        MODE[0] = mode; SH.clear(); d, smin = [], []
        for k in range(4):
            n.tokens = lambda m, rng_seed=5, _t=11 + k: F.M.batch(n.va, m, np.random.default_rng(_t))
            ex = F.evaluate(n, view, None, 6, enc or 'off', nr, 192, 1, backend='exact')['loss']
            r = F.evaluate(n, view, {}, 6, enc, nr, 192, 1 + k)
            d.append(r['loss'] - ex); smin.append(r['snr_min'])
        res.append(dict(view=view, mode=mode, D=st.mean(d), se=st.stdev(d) / 2, snr_min=min(smin), log2_ylsb_range=[min(a for a, _ in SH), max(b for _, b in SH)]))
        print(res[-1], flush=True)
json.dump(res, open(sys.argv[1], 'w'), indent=1)
