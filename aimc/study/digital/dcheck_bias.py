"""Why a10 fails with a power-of-two output LSB: test of the round-half-up bias hypothesis. 6 bits, 'off' mapping (a10), 4 draws, 192 sequences.
Prediction written before the run: (1) mean error per output = sum over passes and blocks of scale_p * 0.5 [LSB >= 2], (2) subtracting that constant brings the
min-layer SNR to within 6 dB of the continuous-LSB run. Modes: pow2 (as measured), pow2_debias (constant removed), pow2_down (LSB rounded DOWN, for clipping)."""
import os, sys, json, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'phase1'))
import numpy as np, floor as F
cal0, app0 = F.Layer.calibrate, F.Layer.apply
MODE, ERR = [''], []
def cal(self, xc):
    cal0(self, xc)
    if MODE[0] != 'cont':
        f = np.floor if MODE[0] == 'pow2_down' else np.ceil
        self.tiles = [2.0 ** np.maximum(0, f(np.log2(t))) for t in self.tiles]
def app(self, xc):
    ex, yh, clip, cnt = app0(self, xc)
    const = sum(self.scale[p] * 0.5 * (self.tiles[p] >= 2).sum(0) for p in range(self.np))       # per group of 4 columns
    const = np.repeat(const, F.NC)[:self.N]
    e = yh - ex
    ERR.append((float(e.mean()), float(const.mean()), float(e.std()), float(np.sqrt((e ** 2).mean()))))
    return ex, (yh - const if MODE[0] == 'pow2_debias' else yh), clip, cnt
F.Layer.calibrate, F.Layer.apply = cal, app
res, n = [], F.Net(1)
for view, enc in (('a10_sa_ref', 'off'), ('a10_sa_ref', 'split'), ('d01_dig_tree', None)):
    for mode in ('cont', 'pow2', 'pow2_debias', 'pow2_down'):
        MODE[0] = mode; ERR.clear(); d, sm, cl = [], [], []
        for k in range(4):
            n.tokens = lambda m, rng_seed=5, _t=11 + k: F.M.batch(n.va, m, np.random.default_rng(_t))
            ex = F.evaluate(n, view, None, 6, enc or 'off', F.native_nr(view), 192, 1, backend='exact')['loss']
            r = F.evaluate(n, view, {}, 6, enc, F.native_nr(view), 192, 1 + k)
            d.append(r['loss'] - ex); sm.append(r['snr_min']); cl.append(r['clip'])
        a = np.array(ERR)
        res.append(dict(view=view, enc=enc, mode=mode, D=st.mean(d), se=st.stdev(d) / 2, snr_min=min(sm), clip=st.mean(cl), passes=r['passes'],
                        mean_err=float(a[:, 0].mean()), predicted_bias=float(a[:, 1].mean()), err_std=float(a[:, 2].mean()), err_rms=float(a[:, 3].mean())))
        q = res[-1]
        print(f"{view} {enc} {mode:12s} D {q['D']:+.4f} +- {q['se']:.4f} SNRmin {q['snr_min']:.1f} clip {100*q['clip']:.2f}%  mean err {q['mean_err']:+.2f} predicted {q['predicted_bias']:+.2f}  rms {q['err_rms']:.2f}", flush=True)
json.dump(res, open(sys.argv[1], 'w'), indent=1)
