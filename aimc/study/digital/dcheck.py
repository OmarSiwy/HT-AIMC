"""D of the native 6-bit-word digital tile (one pass per word, exact integer product, output rounded to B bits) with floor.py's own evaluate():
floor.Layer, floor.digits and the tile object are replaced from here (monkeypatch), nothing in study/phase1 is edited.
Output LSB rules: 'cont' YLSB = the floor's rule (4 rms / 128 per column group and pass), 'pow2' YLSB rounded up to a power of two (what a shifter implements)."""
import os, sys, json, math, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'phase1'))
import numpy as np
import floor as F

class NativeTile:
    """exact product, code = floor(y / YLSB + 0.5), clipped to B bits; B = 99: exact integer output (no rounding, no clip)."""
    def __init__(self, nr, B):
        self.NR, self.NC, self.B = nr, F.NC, B
        self.stat = np.zeros(4)
        self.dflt = {}
    def reset(self, seed, ylsb=1.0, w=None, params=None, vdd=None, temp=None):
        self.yl, self.w = ylsb, np.asarray(w).reshape(self.NR, self.NC)
        self.stat = np.zeros(4)
    def reseed(self, sd):
        pass
    def run(self, x):
        y = np.asarray(x, dtype=np.int64) @ self.w
        if self.B == 99:
            return y
        c = np.floor(y / self.yl + 0.5).astype(int)
        return np.clip(c, -2 ** (self.B - 1), 2 ** (self.B - 1) - 1)

def install(B, rule):
    """floor.Layer with B-bit code range: YLSB of the floor's rule is for 128 codes, so it is scaled by 2^(8-B) (same full scale, finer step)"""
    cal0 = F.Layer._cal0 if hasattr(F.Layer, '_cal0') else F.Layer.calibrate
    F.Layer._cal0 = cal0
    def cal(self, xc):
        cal0(self, xc)
        self.tiles = [np.where(True, 1.0, 1.0) * t if B == 99 else (2.0 ** np.ceil(np.log2(t * 2.0 ** (8 - B))) if rule == 'pow2' else t * 2.0 ** (8 - B)) for t in self.tiles]
        if B == 99:
            self.tiles = [np.ones_like(t) for t in self.tiles]
    F.Layer.calibrate = cal
    F.digits = lambda x, b, fam, enc: ([x], [1.0], 0)          # single pass: the signed code itself is the pin value
    F.n_pass = lambda b, fam, enc: 1

def run_one(net, B, rule, nr, nseq, tseed, b=6, view='a10_sa_ref'):
    install(B, rule)
    ex = F.evaluate(net, view, None, b, 'off', nr, nseq, 1, backend='exact')['loss']
    r = F.evaluate(net, view, {}, b, 'off', nr, nseq, tseed, tile_obj=NativeTile(nr, B))
    return r['loss'] - ex, r

def final(B, rule, nr, bits=6, nseq=192):
    n = F.Net(1)
    d, snr, smin, clip = [], [], [], []
    for k in range(4):
        n.tokens = lambda m, rng_seed=5, _t=11 + k: F.M.batch(n.va, m, np.random.default_rng(_t))
        dd, r = run_one(n, B, rule, nr, nseq, 1 + k, bits)
        d.append(dd); snr.append(r['snr_pool']); smin.append(r['snr_min']); clip.append(r['clip'])
    return dict(B=B, rule=rule, nr=nr, bits=bits, nseq=nseq, d=d, mean=st.mean(d), se=st.stdev(d) / 2, snr_pool=st.mean(snr), snr_min=min(smin), clip=st.mean(clip))

if __name__ == '__main__':
    res = []
    for bits in (6, 4, 8):
        for B, rule, nr in [(99, 'cont', 256), (8, 'cont', 256), (8, 'pow2', 256), (7, 'cont', 256), (9, 'pow2', 256), (10, 'pow2', 256), (8, 'cont', 64)] if bits == 6 else [(8, 'cont', 256), (8, 'pow2', 256)]:
            r = final(B, rule, nr, bits)
            res.append(r)
            print('x %d bit, out %2d bit %s NR %3d: D %+.4f +- %.4f  SNR pool %.1f min-layer %.1f clip %.2f%%' % (bits, B, rule, nr, r['mean'], r['se'], r['snr_pool'] if r['snr_pool'] < 200 else 999, r['snr_min'], 100 * r['clip']), flush=True)
    json.dump(res, open(sys.argv[1], 'w'), indent=1)
