"""Diagnostic only: SNR limit set by kn ALONE, with no gain correction (what the floor charges), and with one digital gain per column and pass fitted on the
first half of the op sequence and applied to the second half. Exact integer products otherwise (no mismatch, jitter, TDC). Output results/kn_gain.json."""
import json, math, sys
sys.path.insert(0, '../phase1')
import numpy as np
import floor as F
from floor import M
net_ = F.Net(1); P = net_.P; NR, b = 16, 6
names = [k for k in P if k not in ('E', 'P')]
Wq = {}
for n in names:
    q, f = M.quant_w(P[n], 'int4'); Wq[n] = (np.clip(np.rint(q / f[None, :] * 7), -7, 7).astype(np.int64), f)
cap = {}
def lin(name, X, W):
    c, fs, n_ = F.quant_x(X.reshape(-1, X.shape[-1]), b); cap.setdefault(name, []).append(c); m, f = Wq[name]
    return ((c @ m).astype(float) * (fs / n_) * (f[None, :] / 7.0)).reshape(X.shape[:-1] + (W.shape[1],))
toks, _ = M.batch(net_.tr, 8, np.random.default_rng(77)); M.forward(P, toks, lin=lin)
kns = {k: json.load(open('params.json'))['views']['n03_tdac'][f'{k}/split']['params']['kn'] for k in ('tt/27/1.8', 'ss/-40/1.62', 'sf/-40/1.8', 'tt/-40/1.62', 'ff/125/1.98')}
out = {}
for key, kn in kns.items():
    res = {}
    for enc in ('split', 'off'):
        worst = {'raw': [], 'fit': []}; tot = {'raw': [0, 0], 'fit': [0, 0]}
        for name in names:
            m, _ = Wq[name]; c = np.concatenate(cap[name]); pins, scale, off = F.digits(c, b, 'A', enc)
            K, N = m.shape; nb = math.ceil(K / NR); pad = nb * NR - K; V = min(len(c), 256); h = V // 2
            S = {'raw': np.zeros((V - h, N)), 'fit': np.zeros((V - h, N))}; ex = (c[h:V] @ m).astype(float)
            mp = np.pad(m, ((0, pad), (0, 0))).reshape(nb, NR, N)
            for p in range(len(pins)):
                X = np.pad(pins[p][:V], ((0, 0), (0, pad))).reshape(V, nb, NR)
                for bl in range(nb):
                    pr = X[:, bl, :, None] * mp[bl][None]                              # signed product, V x NR x N
                    y = pr.sum(1).astype(float); z = (pr * (1 + kn * np.abs(pr) / 105)).sum(1)
                    g = (y[:h] * z[:h]).sum(0) / np.maximum((z[:h] ** 2).sum(0), 1e-9)
                    S['raw'] += scale[p] * z[h:]; S['fit'] += scale[p] * z[h:] * g[None]
            for k in S:
                e = S[k] - off * m.sum(0)[None] - ex
                worst[k].append(10 * math.log10((ex ** 2).sum() / (e ** 2).sum())); tot[k][0] += (ex ** 2).sum(); tot[k][1] += (e ** 2).sum()
        res[enc] = {k: dict(worst_layer=min(worst[k]), pooled=10 * math.log10(tot[k][0] / tot[k][1])) for k in S}
    out[key] = dict(kn=kn, **res); print(key, f'kn {kn:.4f}', {e: {k: (round(x['worst_layer'], 1), round(x['pooled'], 1)) for k, x in res[e].items()} for e in res}, flush=True)
json.dump(out, open('results/kn_gain.json', 'w'), indent=1)
