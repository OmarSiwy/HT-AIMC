"""Controls for floor.py (deliverable 2): tiles whose error is known by construction. Asserts; exit 1 if any control misbehaves.

FakeTile stands in for engine.Tile (same interface): exact product of pins and weights of one instance, plus a known error, 8-bit codes.
It keeps its own books, S = sum of exact output power and E = sum of injected-plus-rounding error power, in product units weighted by
the pass weight. The predicted pooled layer SNR is 10 log10(S / E), which does not use any of floor.py's exact-reference code;
for a pure gain error it is the closed form -20 log10(eps) combined with the rounding error of the same tile run ideal.
"""
import json, math, os, sys
import numpy as np
import floor as F

class FakeTile:
    dflt = {}
    def __init__(self, NR, kind, amount=0.0, weights=(1,)):
        self.NR, self.kind, self.a, self.wt = NR, kind, amount, weights
        self.S = self.E = 0.0
    def reset(self, seed, ylsb=1.0, w=None, params=None, vdd=0.8, temp=300.15):
        self.seed, self.ylsb, self.w = seed, ylsb, np.asarray(w, dtype=float).reshape(self.NR, 4)
    def reseed(self, sd):
        self.rng = np.random.default_rng(sd % (2 ** 31))
    def run(self, x, tbase=0):
        y = (x - 8 if self.NR == 64 else x) @ self.w
        s = math.sqrt(np.mean(y ** 2)) + 1e-12
        if self.kind == 'gain':
            yn = y * (1 + self.a)
        elif self.kind == 'noise':
            yn = y + self.a * s * self.rng.standard_normal(y.shape)
        elif self.kind == 'abs':                                       # noise fixed in product units (a converter that does not scale with the range)
            yn = y + self.a * self.rng.standard_normal(y.shape)
        elif self.kind == 'offset':
            yn = y + self.a * s
        else:
            yn = y.copy()
        if self.kind == 'dead':
            yn[:, 0] = 0
        c = np.clip(np.rint(yn / self.ylsb), -128, 127)
        if self.kind == 'clip':
            c = np.clip(c, -self.a, self.a)
        if self.kind == 'drop' and self.pass_idx == 0:             # the low digit (pass 0) is silently lost
            c = np.zeros_like(c)
        wt = self.wt[self.pass_idx % len(self.wt)]
        # E is the error of the recombined output only for one pass; used with single-pass controls (b = 4) and for drop
        self.S += float((wt * y).__pow__(2).sum()) if self.kind != 'x' else 0
        self.E += float(((c * self.ylsb - y) * wt).__pow__(2).sum())
        self.stat = np.array([1e-9 * len(x), 1e-12 * len(x), 1e-9, 1e-9])
        return c.astype(np.int32)

if __name__ == '__main__':
    n = F.Net(1)
    NS = 24
    rows, fails = [], []
    def check(label, ok, txt):
        rows.append(dict(label=label, ok=bool(ok), text=txt))
        print(('ok  ' if ok else 'FAIL'), label, txt, flush=True)
        if not ok: fails.append(label)
    def go(kind, amount=0.0, b=4):
        ex = F.evaluate(n, 'c01_tall_seg', {}, b, None, 64, NS, 1, backend='exact')['loss']
        ft = FakeTile(64, kind, amount, weights=F.digits(np.zeros(1, dtype=int), b, 'Q', None)[1])
        r = F.evaluate(n, 'c01_tall_seg', {}, b, None, 64, NS, 1, tile_obj=ft)
        return r, ft, ex
    r0, f0, ex = go('ideal')
    q = r0['snr_pool']
    check('ideal, b=4', r0['loss'] - ex <= F.D_MAX and q > 35, f"SNR {q:.1f} dB, d_loss {r0['loss'] - ex:+.4f}")
    r6, f6, ex6 = go('ideal', b=6)
    check('ideal, b=6', r6['loss'] - ex6 <= F.D_MAX, f"SNR {r6['snr_pool']:.1f} dB, d_loss {r6['loss'] - ex6:+.4f}")
    comb = lambda p: -10 * math.log10(10 ** (-p / 10) + 10 ** (-q / 10))
    for e in (0.01, 0.03, 0.1, 0.3):
        r, f, _ = go('gain', e)
        pred = comb(-20 * math.log10(e))
        check(f'gain {e}', abs(r['snr_pool'] - pred) < 1.0, f"SNR {r['snr_pool']:.2f} predicted {pred:.2f}, d_loss {r['loss'] - ex:+.4f}")
    for e in (0.01, 0.03, 0.1, 0.3):
        r, f, _ = go('noise', e)
        pred = 10 * math.log10(f.S / f.E)
        check(f'noise {e}', abs(r['snr_pool'] - pred) < 1.5, f"SNR {r['snr_pool']:.2f} predicted {pred:.2f}, d_loss {r['loss'] - ex:+.4f}")
    for e in (0.03, 0.1, 0.3):
        r, f, _ = go('offset', e)
        pred = 10 * math.log10(f.S / f.E)
        check(f'offset {e}', abs(r['snr_pool'] - pred) < 2.5, f"SNR {r['snr_pool']:.2f} predicted {pred:.2f}, d_loss {r['loss'] - ex:+.4f}")
    for a in (40, 20, 10):
        r, f, _ = go('clip', a)
        pred = 10 * math.log10(f.S / f.E)
        check(f'clip +-{a}', abs(r['snr_pool'] - pred) < 2.0 and (a > 20 or r['loss'] - ex > F.D_MAX), f"SNR {r['snr_pool']:.2f} predicted {pred:.2f}, reported clip {r['clip']:.4f}, d_loss {r['loss'] - ex:+.4f}")
    r, f, _ = go('dead')
    pred = 10 * math.log10(f.S / f.E)
    check('dead column', abs(r['snr_pool'] - pred) < 1.0 and r['loss'] - ex > F.D_MAX, f"SNR {r['snr_pool']:.2f} predicted {pred:.2f}, d_loss {r['loss'] - ex:+.4f}")
    r, f, ex6 = go('drop', b=6)
    check('LSB digit dropped, b=6', r['loss'] - ex6 > F.D_MAX, f"SNR {r['snr_pool']:.2f}, d_loss {r['loss'] - ex6:+.4f}")
    snr = {}
    for mv in (1, 2):                                              # absolute noise: version 2's scaled digit must gain exactly what the books predict
        F.MAP_V = mv
        r, f, exa = go('abs', 4.0, b=6)
        snr[mv] = r['snr_pool']
        check(f'absolute noise, b=6, mapping v{mv}', abs(r['snr_pool'] - 10 * math.log10(f.S / f.E)) < 4.5, f"SNR {r['snr_pool']:.2f}, single-tile books {10 * math.log10(f.S / f.E):.2f}")
    F.MAP_V = 2
    gain = 10 * math.log10((1 + 64) / (1 + 64 / 4))
    check('v2 digit gain, absolute noise', abs((snr[2] - snr[1]) - gain) < 0.5, f"measured {snr[2] - snr[1]:+.2f} dB, predicted {gain:+.2f} dB (hi digit x2: error power 1 + 64 -> 1 + 16)")
    # fails at the level arithmetic predicts, above: gain/noise at 0.1 and 0.3 must be over the threshold
    json.dump(rows, open(os.path.join(F.HERE, 'results', 'controls.json'), 'w'), indent=1)
    print('CONTROLS', 'FAILED: ' + ', '.join(fails) if fails else 'all ok')
    sys.exit(bool(fails))
