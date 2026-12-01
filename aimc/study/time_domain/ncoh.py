"""n_coh from the trained network's own codes (format-A pins), not from a model constant. Output results/ncoh.json.
The row data register of row i may change only after vector n's edges of all 4 columns (both lines) have passed row i, and before any
edge of vector n+1 arrives there. T_iss >= max over rows, op pairs of [max_j A_n(i,j) - min_j A_n+1(i,j)], with A = Σ p over rows 0..i
(tau0 cancels). In units of tau_lsb, divided by sqrt(NR) as in the model's n_coh. Also the ylsb actually used per pass."""
import json, math, sys
sys.path.insert(0, '../phase1')
import numpy as np
import floor as F
from floor import M
NC, NR = 4, 16
b, enc = 6, (sys.argv[1] if len(sys.argv) > 1 else 'split')
net_ = F.Net(1)
crng = np.random.default_rng(77); toks, _ = M.batch(net_.tr, 12, crng)   # training text, as floor.py's calibration
P = net_.P
names = [k for k in P if k not in ('E', 'P')]
cap = {}
Wq_m = {}
for _n in names:
    _Wq, _wfs = M.quant_w(P[_n], 'int4'); Wq_m[_n] = (np.clip(np.rint(_Wq / _wfs[None, :] * 7), -7, 7).astype(np.int64), _wfs)
def lin(name, X, W):
    X2 = X.reshape(-1, X.shape[-1])
    codes, fs, n_ = F.quant_x(X2, b)
    cap.setdefault(name, []).append(codes)
    m_, wfs_ = Wq_m[name]
    return ((codes @ m_).astype(float) * (fs / n_) * (wfs_[None, :] / 7.0)).reshape(X.shape[:-1] + (W.shape[1],))
M.forward(P, toks, lin=lin)
res = {}
allD, ylsbs = [], []
for name in names:
    W = P[name]; codes = np.concatenate(cap[name]).astype(np.int64)
    Wq, wfs = M.quant_w(W, 'int4')
    m = np.clip(np.rint(Wq / wfs[None, :] * 7), -7, 7).astype(np.int64)
    pins, scale, off = F.digits(codes, b, 'A', enc)      # list per pass of (V, K)
    K, N = W.shape
    nb = math.ceil(K / NR); pad = nb * NR - K
    # ops in physical order: vector v, pass p
    X = np.stack([np.pad(p[:, :], ((0, 0), (0, pad))) for p in pins], 1)   # (V, P, K)
    Vn = min(len(X), 128)
    X = X[:Vn].reshape(Vn * len(pins), nb, NR)          # op sequence
    mp = np.pad(m, ((0, pad), (0, 0))).reshape(nb, NR, N)
    for bl in range(nb):
        for c in range(0, N, NC):
            w = mp[bl][:, c:c + NC]
            pos, neg = np.maximum(w, 0), np.maximum(-w, 0)
            xx = X[:128 * len(pins), bl, :].reshape(-1, len(pins), NR)[:128]
            for ip in range(len(pins)):                  # floor.py's range rule, per pass and instance
                yy = xx[:, ip, :] @ w; ylsbs.append(max(4 * math.sqrt((yy.astype(float) ** 2).mean()) / 128, 0.05))
            x = X[:, bl, :]                              # (ops, NR)
            pp = np.cumsum(x[:, :, None] * pos[None], 1)   # (ops, NR, nc)
            pn = np.cumsum(x[:, :, None] * neg[None], 1)
            A = np.concatenate([pp, pn], 2)               # arrivals at each row, 2*nc lines
            hi = A.max(2)[:-1]; lo = A.min(2)[1:]         # (ops-1, NR)
            D = (hi - lo).max(1)                          # worst row
            allD.append(D)
D = np.concatenate(allD)
q = {p: float(np.quantile(D, p)) for p in (0.5, 0.99, 0.999, 1.0)}
import collections
res = dict(ylsb_max=float(max(ylsbs)), ylsb_mean=float(np.mean(ylsbs)), samples=int(D.size), quantiles_D_units_tau_lsb=q,
           ncoh_max=q[1.0] / math.sqrt(NR), ncoh_q99_9=q[0.999] / math.sqrt(NR))
json.dump(res, open(f'results/ncoh_{enc}.json', 'w'), indent=1)
print(res)
