"""Stimulus from the phase 1 network (seed 1, 6-bit codes): integer weights and activation codes of every matrix. Uses study/phase1/floor.py read-only."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'phase1'))
import numpy as np
import floor as F

def capture(b=6, nseq=4, split='va', rng=5):
    """{matrix: (codes V x K signed |x|<=2^(b-1)-1, weights K x N, -7..7)} from validation tokens, forward pass with exact arithmetic."""
    n = F.Net(1)
    toks, _ = F.M.batch(n.va, nseq, np.random.default_rng(rng))
    out = {}
    def lin(name, X, W):
        X2 = X.reshape(-1, X.shape[-1])
        codes, fs, n_ = F.quant_x(X2, b)
        Wq, wfs = F.M.quant_w(W, 'int4')
        m = np.clip(np.rint(Wq / wfs[None, :] * 7).astype(int), -7, 7)
        out.setdefault(name, (codes, m))
        Y = (codes @ m).astype(float)
        return (Y * (fs / n_) * (wfs[None, :] / 7.0)).reshape(X.shape[:-1] + (W.shape[1],))
    F.M.forward(n.P, toks, lin=lin)
    return out

if __name__ == '__main__':
    d = capture()
    for k, (c, m) in d.items():
        print(k, c.shape, m.shape, 'x zero %.2f |x|mean %.1f  w zero %.2f |w| mean %.2f' % ((c == 0).mean(), np.abs(c).mean(), (m == 0).mean(), np.abs(m).mean()))
