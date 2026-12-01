"""ML accuracy testbench: a real (small) trained transformer evaluated on the hardware models.

1. Trains a character-level transformer in numpy (2 layers, d = 64, 4 heads, FFN 256,
   no biases, RMS norm) on local text. Manual backprop, checked against finite differences.
2. Re-runs the validation set with every weight-times-activation product of the
   linear layers (q, k, v, o, FFN up/down, unembedding) computed by a hardware model:
   exact digital at a given number format, or the c01 charge array (thermal noise per
   cell, comparator, 8-bit +-4 sigma converter), with or without the basis rotation.
   Reports validation loss, perplexity and next-character accuracy per configuration.
3. Fine-tunes the model with the hardware in the loop (INT4 weights, c01 noise) and
   evaluates it again: the software half of the co-design.
4. Exports a slice of one trained layer (layer 0 query projection, 64 inputs,
   4 outputs, 21 activation vectors) as format-Q codes into tb/ml_data.vh (as trained)
   and tb/ml_data_rot.vh (rotated basis), which tb_ml_layer.va drives into a tile.

Attention score and value products (activation times activation) stay exact here.
The model is tiny and the text is this project's documentation: a real trained
network, not an LLM. Results: sim/results/ml_accuracy.json
"""
import glob, json, math, os, re, sys, time
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KT = 1.380649e-23 * 300.15
D, H, L, T, FF = 64, 4, 2, 48, 256

# ----------------------------------------------------------------------------- data
def corpus():
    """Training text: sim/data/corpus.txt if present, else the Markdown files of a VerA checkout
    next to this folder (../openfat), else this project's own sources. Any text of 100,000
    characters or more works; the cached weights are reused only if the alphabet matches."""
    txt = ''
    own = os.path.join(ROOT, 'sim', 'data', 'corpus.txt')
    if os.path.exists(own):
        txt = open(own, errors='ignore').read()
    for f in ([] if txt else sorted(glob.glob(os.path.join(os.path.dirname(ROOT), 'openfat', '**', '*.md'), recursive=True))):
        txt += open(f, errors='ignore').read() + '\n'
    if len(txt) < 100000:                       # fallback: this project's own sources
        for f in sorted(glob.glob(os.path.join(ROOT, '**', '*.va*'), recursive=True)):
            txt += open(f, errors='ignore').read() + '\n'
    txt = re.sub(r'[^\x20-\x7e\n]', ' ', txt)
    chars = sorted(set(txt))
    ids = np.array([chars.index(c) for c in txt], dtype=np.int64)
    blk, nb = 4096, len(ids) // 4096
    tr = np.concatenate([ids[b * blk:(b + 1) * blk] for b in range(nb) if b % 10 != 9] + [ids[nb * blk:]])
    va = np.concatenate([ids[b * blk:(b + 1) * blk] for b in range(nb) if b % 10 == 9])
    return tr, va, len(chars)

# ----------------------------------------------------------------------------- model
def init(V, rng):
    s = lambda a, b: rng.standard_normal((a, b)) * (1.0 / math.sqrt(a))
    P = dict(E=rng.standard_normal((V, D)) * 0.5, P=rng.standard_normal((T, D)) * 0.1, head=s(D, V))
    for l in range(L):
        for n in ('q', 'k', 'v', 'o'):
            P[f'{n}{l}'] = s(D, D)
        P[f'up{l}'] = s(D, FF)
        P[f'dn{l}'] = s(FF, D)
    return P

def norm(x):
    r = np.sqrt((x * x).mean(-1, keepdims=True) + 1e-6)
    return x / r, r

def dnorm(dy, y, r):
    return (dy - y * (dy * y).mean(-1, keepdims=True)) / r

MASK = np.triu(np.full((T, T), -1e9), 1)

def forward(P, tok, lin=None, keep=False):
    """lin(name, X, W) computes X @ W; None = exact. keep = store what backward needs."""
    lin = lin or (lambda name, X, W: X @ W)
    B = tok.shape[0]
    c = {}
    x = P['E'][tok] + P['P'][None, :tok.shape[1]]
    dh = D // H
    heads = lambda a: a.reshape(B, -1, H, dh).transpose(0, 2, 1, 3)
    for l in range(L):
        h, r = norm(x)
        q, k, v = (heads(lin(f'{n}{l}', h, P[f'{n}{l}'])) for n in ('q', 'k', 'v'))
        s = q @ k.transpose(0, 1, 3, 2) / math.sqrt(dh) + MASK[:tok.shape[1], :tok.shape[1]]
        a = np.exp(s - s.max(-1, keepdims=True))
        a /= a.sum(-1, keepdims=True)
        z = (a @ v).transpose(0, 2, 1, 3).reshape(B, -1, D)
        x1 = x + lin(f'o{l}', z, P[f'o{l}'])
        h2, r2 = norm(x1)
        u = lin(f'up{l}', h2, P[f'up{l}'])
        rl = np.maximum(u, 0)
        x2 = x1 + lin(f'dn{l}', rl, P[f'dn{l}'])
        if keep:
            c[l] = (x, h, r, q, k, v, a, z, x1, h2, r2, u, rl)
        x = x2
    hf, rf = norm(x)
    logits = lin('head', hf, P['head'])
    if keep:
        c['f'] = (hf, rf)
    return logits, c

def loss_fn(logits, tgt):
    z = logits - logits.max(-1, keepdims=True)
    lp = z - np.log(np.exp(z).sum(-1, keepdims=True))
    nll = -np.take_along_axis(lp, tgt[..., None], -1).mean()
    return nll, np.exp(lp)

def backward(P, tok, tgt, lin=None):
    logits, c = forward(P, tok, lin=lin, keep=True)
    nll, p = loss_fn(logits, tgt)
    B, Tn = tok.shape
    G = {}
    dl = p.copy()
    np.put_along_axis(dl, tgt[..., None], np.take_along_axis(dl, tgt[..., None], -1) - 1, -1)
    dl /= B * Tn
    hf, rf = c['f']
    G['head'] = hf.reshape(-1, D).T @ dl.reshape(-1, dl.shape[-1])
    dx = dnorm(dl @ P['head'].T, hf, rf)
    dh = D // H
    heads = lambda a: a.reshape(B, -1, H, dh).transpose(0, 2, 1, 3)
    merge = lambda a: a.transpose(0, 2, 1, 3).reshape(B, -1, D)
    for l in reversed(range(L)):
        x, h, r, q, k, v, a, z, x1, h2, r2, u, rl = c[l]
        G[f'dn{l}'] = rl.reshape(-1, FF).T @ dx.reshape(-1, D)
        du = (dx @ P[f'dn{l}'].T) * (u > 0)
        G[f'up{l}'] = h2.reshape(-1, D).T @ du.reshape(-1, FF)
        dx1 = dx + dnorm(du @ P[f'up{l}'].T, h2, r2)
        G[f'o{l}'] = z.reshape(-1, D).T @ dx1.reshape(-1, D)
        dz = heads(dx1 @ P[f'o{l}'].T)
        da = dz @ v.transpose(0, 1, 3, 2)
        dv = a.transpose(0, 1, 3, 2) @ dz
        ds = a * (da - (a * da).sum(-1, keepdims=True)) / math.sqrt(dh)
        dq = ds @ k
        dk = ds.transpose(0, 1, 3, 2) @ q
        dhh = 0
        for n, d_ in (('q', dq), ('k', dk), ('v', dv)):
            dm = merge(d_)
            G[f'{n}{l}'] = h.reshape(-1, D).T @ dm.reshape(-1, D)
            dhh = dhh + dm @ P[f'{n}{l}'].T
        dx = dx1 + dnorm(dhh, h, r)
    G['E'] = np.zeros_like(P['E'])
    np.add.at(G['E'], tok, dx)
    G['P'] = np.zeros_like(P['P'])
    G['P'][:Tn] = dx.sum(0)
    return nll, G

def batch(ids, B, rng):
    i = rng.integers(0, len(ids) - T - 1, B)
    return np.stack([ids[j:j + T] for j in i]), np.stack([ids[j + 1:j + T + 1] for j in i])

def gradcheck(V):
    rng = np.random.default_rng(0)
    P = init(V, rng)
    tok, tgt = rng.integers(0, V, (3, T)), rng.integers(0, V, (3, T))
    _, G = backward(P, tok, tgt)
    worst = 0
    for name in ('q0', 'k1', 'v0', 'o1', 'up0', 'dn1', 'head', 'E', 'P'):
        for _ in range(3):
            i = tuple(rng.integers(0, s) for s in P[name].shape)
            if name == 'E':
                i = (int(tok[0, 0]), i[1])
            old = P[name][i]
            P[name][i] = old + 1e-5
            lp = loss_fn(forward(P, tok)[0], tgt)[0]
            P[name][i] = old - 1e-5
            lm = loss_fn(forward(P, tok)[0], tgt)[0]
            P[name][i] = old
            num = (lp - lm) / 2e-5
            worst = max(worst, abs(num - G[name][i]) / max(1e-7, abs(num) + abs(G[name][i])))
    return worst

def train(tr, V, steps=2600, B=64):
    rng = np.random.default_rng(1)
    P = init(V, rng)
    m = {k: np.zeros_like(v) for k, v in P.items()}
    v2 = {k: np.zeros_like(v) for k, v in P.items()}
    for s in range(1, steps + 1):
        lr = 3e-3 * min(1, s / 100) * (0.5 * (1 + math.cos(math.pi * s / steps)) * 0.95 + 0.05)
        tok, tgt = batch(tr, B, rng)
        nll, G = backward(P, tok, tgt)
        for k in P:
            m[k] = 0.9 * m[k] + 0.1 * G[k]
            v2[k] = 0.99 * v2[k] + 0.01 * G[k] ** 2
            P[k] -= lr * (m[k] / (1 - 0.9 ** s)) / (np.sqrt(v2[k] / (1 - 0.99 ** s)) + 1e-8)
        if s % 650 == 0:
            print(f'  step {s:5d}  train loss {nll:.3f}', flush=True)
    return P

def finetune(P0, tr, cap=1.0, xfmt='int8', steps=600, B=64):
    """Hardware-aware fine-tuning, the software half of the co-design. The forward pass is the
    hardware: INT4 weights on frozen per-column scales, activations in xfmt, c01 noise on every
    linear output. Gradients pass straight through the quantisers to the float weights."""
    rng = np.random.default_rng(2)
    P = {k: v.copy() for k, v in P0.items()}
    lins = [k for k in P if k not in ('E', 'P')]
    fs = {k: quant_w(P0[k], 'int4')[1][None, :] for k in lins}
    n0 = math.sqrt((2 * KT / (1.15e-15 * cap)) * 1.25) / 0.8 * (1.15 / 1.05)
    m = {k: np.zeros_like(v) for k, v in P.items()}
    v2 = {k: np.zeros_like(v) for k, v in P.items()}
    def lin(name, X, W):
        rms = np.sqrt((X * X).mean(-1, keepdims=True)) + 1e-12
        xfs = np.minimum(np.abs(X).max(-1, keepdims=True), CLIP[xfmt] * rms)
        Y = quant(X, xfmt, xfs) @ W
        return Y + n0 * math.sqrt(X.shape[-1]) * xfs * fs[name][0] * rng.standard_normal(Y.shape)
    for s in range(1, steps + 1):
        lr = 5e-4 * min(1, s / 50) * (0.5 * (1 + math.cos(math.pi * s / steps)) * 0.9 + 0.1)
        Pq = dict(P)
        for k in lins:
            Pq[k] = quant(P[k], 'int4', fs[k])
        tok, tgt = batch(tr, B, rng)
        nll, G = backward(Pq, tok, tgt, lin=lin)
        for k in P:
            m[k] = 0.9 * m[k] + 0.1 * G[k]
            v2[k] = 0.99 * v2[k] + 0.01 * G[k] ** 2
            P[k] -= lr * (m[k] / (1 - 0.9 ** s)) / (np.sqrt(v2[k] / (1 - 0.99 ** s)) + 1e-8)
        if s % 300 == 0:
            print(f'  fine-tune (capacitor x{cap:g}, activations {xfmt}) step {s:4d}  loss {nll:.3f}', flush=True)
    return P, fs

# ----------------------------------------------------------------------------- hardware models
LV = dict(fp4=np.array([0, .5, 1, 1.5, 2, 3, 4, 6]) / 6.0,
          lns3=np.concatenate([[0], 2.0 ** (np.arange(-6, 1) / 2.0)]), tern=np.array([0.0, 1.0]))
CLIP = dict(int8=4.5, int6=4.0, int5=3.5, int4=3.0, lns3=3.5, fp4=3.5)          # activation full scale in rms units (capped at max)

def quant(v, fmt, fs):
    a = np.minimum(np.abs(v) / fs, 1.0)
    if fmt.startswith('int'):                               # sign-magnitude, uniform: direct rounding
        n = 2 ** (int(fmt[3:]) - 1) - 1
        return np.sign(v) * np.round(a * n) / n * fs
    lv = LV[fmt]
    idx = np.abs(a[..., None] - lv).argmin(-1)
    return np.sign(v) * lv[idx] * fs

def quant_w(W, fmt):
    """Per output column: full scale by clip search (minimum squared error)."""
    amax = np.abs(W).max(0, keepdims=True)
    best, bfs = None, amax
    for c in np.linspace(0.25, 1.0, 16):
        e = ((W - quant(W, fmt, c * amax)) ** 2).sum(0, keepdims=True)
        if best is None:
            best, bfs = e, c * amax * np.ones_like(e)
        else:
            bfs = np.where(e < best, c * amax, bfs)
            best = np.minimum(e, best)
    return quant(W, fmt, bfs), bfs[0]

def hadamard(n, rng):
    h = np.array([[1.0]])
    while h.shape[0] < n:
        h = np.block([[h, h], [h, -h]])
    return h * rng.choice([-1.0, 1.0], n)[:, None] / math.sqrt(n)      # x @ Q = (x * signs) @ H: signs first, so a mean does not land on one output

class Hardware:
    """lin(name, X, W) for one configuration. Mirrors the c01 tile:
    noise per output = N0 * x_fs * w_fs * sqrt(K), N0 from kT/C of line + dummy and the comparator."""
    def __init__(self, w=None, x=None, rot=False, analog=False, n_avg=1, cap=1.0, seed=3, wfs=None):
        self.w, self.x, self.rot, self.analog, self.n_avg, self.cap, self.wfs = w, x, rot, analog, n_avg, cap, wfs
        self.rng = np.random.default_rng(seed)
        self.cache, self.stats = {}, {}
        c_cell = 1.15e-15 * cap
        self.n0sq = (2 * KT / c_cell) * 1.25 / 0.8 ** 2 * (1.15 / 1.05) ** 2   # comparator at half the line noise
    def __call__(self, name, X, W):
        if self.w is None:
            return X @ W
        shp = X.shape
        X2 = X.reshape(-1, shp[-1])
        K = X2.shape[1]
        if name not in self.cache:
            Q = hadamard(K, np.random.default_rng(K)) if self.rot else None
            Wm = Q.T @ W if self.rot else W
            if self.wfs is not None:                        # scales frozen during fine-tuning
                self.cache[name] = (Q, quant(Wm, self.w, self.wfs[name]), self.wfs[name][0])
            else:
                self.cache[name] = (Q,) + quant_w(Wm, self.w)
        Q, Wq, wfs = self.cache[name]
        if self.rot:
            X2 = X2 @ Q
        rms = np.sqrt((X2 * X2).mean(1, keepdims=True)) + 1e-12
        xfs = np.minimum(np.abs(X2).max(1, keepdims=True), CLIP[self.x] * rms)
        Xq = quant(X2, self.x, xfs)
        Y = Xq @ Wq
        if self.analog:
            sig = math.sqrt(self.n0sq * K / self.n_avg) * xfs * wfs[None, :]
            Y = Y + sig * self.rng.standard_normal(Y.shape)
            lsb = 4.0 * Y.std(0, keepdims=True) / 128.0     # per-column converter range: +-4 sigma on 8 bits
            Y = np.clip(np.round(Y / lsb), -128, 127) * lsb
        if name not in self.stats:
            ref = X.reshape(-1, shp[-1]) @ W
            self.stats[name] = 10 * math.log10(ref.var() / ((ref - Y) ** 2).mean())
        return Y.reshape(shp[:-1] + (W.shape[1],))

A8 = dict(w='int4', x='int8', analog=True)
CONFIGS = [
    ('Float (reference)', dict()),
    ('Digital, INT8 weights, INT8 activations', dict(w='int8', x='int8')),
    ('Digital, INT4 weights, INT8 activations', dict(w='int4', x='int8')),
    ('Digital, INT4 / INT8, rotated basis', dict(w='int4', x='int8', rot=True)),
    ('Analog c01, INT4 / INT8', dict(A8)),
    ('Analog c01, INT4 / INT8, rotated basis', dict(A8, rot=True)),
    ('Analog c01, INT4 / INT8, 4 conversions averaged', dict(A8, n_avg=4)),
    ('Analog c01, INT4 / INT8, quarter-size capacitors', dict(A8, cap=0.25)),
    ('Analog c01, INT4 / INT8, 1/16-size capacitors', dict(A8, cap=1 / 16.0)),
    ('Analog c01, INT4 weights, INT6 activations', dict(A8, x='int6')),
    ('Analog c01, INT4 weights, INT5 activations', dict(A8, x='int5')),
    ('Analog c01, INT4 weights, INT4 activations (the socket codes)', dict(A8, x='int4')),
    ('Analog c03, log codes for weights and activations', dict(w='lns3', x='lns3', analog=True)),
    ('Analog, FP4 (E2M1) weights, INT8 activations', dict(w='fp4', x='int8', analog=True)),
    ('Analog, ternary weights, INT8 activations', dict(w='tern', x='int8', analog=True)),
]
# fine-tuning runs: (capacitor scale, activation format, configurations evaluated on the result)
FINETUNE = [
    (1.0, 'int8', [('Digital, INT4 weights, INT8 activations', dict(w='int4', x='int8')), ('Analog c01, INT4 / INT8', dict(A8))]),
    (1 / 16.0, 'int8', [('Analog c01, INT4 / INT8, 1/16-size capacitors', dict(A8, cap=1 / 16.0))]),
    (1.0, 'int4', [('Analog c01, INT4 weights, INT4 activations (the socket codes)', dict(A8, x='int4'))]),
]

def evaluate(P, va, nseq=512, configs=None):
    rng = np.random.default_rng(5)
    tok, tgt = batch(va, nseq, rng)
    out = []
    for name, cfg in (configs or CONFIGS):
        hw = Hardware(**cfg)
        nll = acc = 0.0
        for b in range(0, nseq, 64):
            lg, _ = forward(P, tok[b:b + 64], lin=hw)
            n, p = loss_fn(lg, tgt[b:b + 64])
            nll += n * len(tok[b:b + 64]) / nseq
            acc += (lg.argmax(-1) == tgt[b:b + 64]).mean() * len(tok[b:b + 64]) / nseq
        snr = sorted(hw.stats.values())
        out.append(dict(name=name, cfg={k: v for k, v in cfg.items() if k != 'wfs'}, layers=dict(hw.stats),
                        loss=float(nll), ppl=float(math.exp(nll)), acc=float(acc),
                        layer_snr_min=float(snr[0]) if snr else None,
                        layer_snr_med=float(snr[len(snr) // 2]) if snr else None))
    base = out[0]['loss']
    for r in out:
        r['dloss'] = r['loss'] - base
    return out, tok

# ----------------------------------------------------------------------------- export a layer slice for the Verilog-A testbench
def export(P, tok, raw):   # raw = as trained (the default data file); otherwise rotated
    """Layer 0 query projection: 64 inputs, outputs 0..3, 21 activation vectors, format Q codes."""
    X = P['E'][tok[:21, 20]] + P['P'][20]                    # 21 different sequences, position 20
    Xn, _ = norm(X)
    W = P['q0'][:, :4]
    if not raw:
        Q = hadamard(D, np.random.default_rng(D))
        Xn, W = Xn @ Q, Q.T @ W
    _, wfs = quant_w(W, 'int4')
    m = np.clip(np.round(W / wfs * 7), -7, 7).astype(int)                   # mantissas, per-column scale
    rms = np.sqrt((Xn * Xn).mean(1, keepdims=True))
    xfs = np.minimum(np.abs(Xn).max(1, keepdims=True), CLIP['int4'] * rms)
    xc = np.clip(np.round(Xn / xfs * 8), -8, 7).astype(int)                 # sign-magnitude codes, |x| = 8 full scale
    y = xc @ m
    ylsb = float(f'{4.0 * y.std() / 128.0:.3g}')
    crest = float((np.abs(Xn).max(1) / rms[:, 0]).mean())
    chain = lambda vals: ' : '.join(f'(i) == {i} ? {v}' for i, v in enumerate(vals[:-1])) + f' : {vals[-1]}'
    wrow = [int(sum((m[i, j] + 8) << (4 * j) for j in range(4))) for i in range(D)]
    xr = [[int(sum((xc[g * 7 + v, i] + 8) << (4 * v) for v in range(7))) for i in range(D)] for g in range(3)]
    tag = 'as trained' if raw else 'rotated basis'
    lines = [f'// ml_data{"" if raw else "_rot"}.vh: generated by sim/ml_model.py. Do not edit.',
             f'// A slice of a trained layer for tb_ml_layer.va: tiny character transformer, layer 0 query',
             f'// projection, 64 inputs, outputs 0..3, 21 activation vectors, {tag}.',
             f'// Weights: 4-bit sign-magnitude mantissas, one scale per column. Activations: 4-bit',
             f'// sign-magnitude codes, one scale per vector. Packed 4 bits per value, offset by 8.',
             f'`define ML_NAME "L0.q {tag}"', f'`define ML_NR {D}', '`define ML_NV 21', f'`define ML_YLSB {ylsb}',
             f'`define ML_WROW(i) ({chain(wrow)})']
    for g in range(3):
        lines.append(f'`define ML_XR{g}(i) ({chain(xr[g])})')
    open(os.path.join(ROOT, 'tb', f'ml_data{"" if raw else "_rot"}.vh'), 'w').write('\n'.join(lines) + '\n')
    return dict(raw=raw, ylsb=ylsb, crest=crest, y_rms_units=float(y.std()), zero_codes=float((xc == 0).mean()),
                x_rms_codes=float(np.sqrt((xc * xc).mean())), m_rms=float(np.sqrt((m * m).mean())))

if __name__ == '__main__':
    t0 = time.time()
    tr, va, V = corpus()
    gc = gradcheck(V)
    print(f'corpus {len(tr) + len(va):,} characters, {V} symbols; gradient check worst relative error {gc:.1e}')
    assert gc < 1e-4, 'manual backprop disagrees with finite differences'
    cache = os.path.join(ROOT, 'sim', 'results', 'ml_params.npz')
    P = dict(np.load(cache)) if os.path.exists(cache) else None
    if P is not None and P['E'].shape[0] == V:
        print('loaded trained parameters from', os.path.relpath(cache, ROOT))
    else:
        P = train(tr, V)
        np.savez(cache, **P)
    res, tok = evaluate(P, va)
    nparam = sum(v.size for v in P.values())
    print(f'{nparam:,} parameters, {time.time() - t0:.0f} s')
    def show(rows):
        for r in rows:
            s_ = f"{r['layer_snr_min']:5.1f} / {r['layer_snr_med']:5.1f}" if r['layer_snr_min'] is not None else '   -   '
            print(f"{r['name']:62s} loss {r['loss']:.3f} ({r['dloss']:+.3f})  ppl {r['ppl']:5.2f}  acc {r['acc'] * 100:5.1f} %  layer SNR min/med {s_} dB")
    show(res)
    ft = []
    old_json = os.path.join(ROOT, 'sim', 'results', 'ml_accuracy.json')
    reuse = '--reuse-ft' in sys.argv and os.path.exists(old_json)
    if reuse:                                               # fine-tuning does not depend on the rotation; keep its results
        ft = json.load(open(old_json))['finetuned']
        for x_ in ft:
            x_['dloss'] = x_['loss'] - res[0]['loss']
            x_['before'] = next(y['loss'] for y in res if y['name'] == x_['name'])
    for cap, xf, cfgs in ([] if reuse else FINETUNE):
        Pf, fs = finetune(P, tr, cap, xf)
        r, _ = evaluate(Pf, va, configs=[(n, dict(c, wfs=fs)) for n, c in cfgs])
        for x_ in r:
            x_['dloss'] = x_['loss'] - res[0]['loss']       # against the float model
            x_['before'] = next(y['loss'] for y in res if y['name'] == x_['name'])
        show(r)
        ft += r
    ex = [export(P, tok, raw) for raw in (True, False)]
    for e_ in ex:
        print('export', e_)
    json.dump(dict(results=res, finetuned=ft, export=ex, params=nparam, gradcheck=gc, symbols=V,
                   chars=int(len(tr) + len(va)), model=dict(d=D, heads=H, layers=L, context=T, ffn=FF)),
              open(os.path.join(ROOT, 'sim', 'results', 'ml_accuracy.json'), 'w'), indent=1)
