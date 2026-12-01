"""Line swing on the floor's own network: per line, sum of pin codes x weight units, as a fraction of the line's full scale (15 x units on the line).
Calibration text only (the training text floor.py calibrates on), 6 bit, both mappings. -> results/line_stats.json"""
import json, math, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "phase1"))
import floor as F
NR = int(sys.argv[1]) if len(sys.argv) > 1 else 16
n, cap = F.Net(1), {}
def lin(name, X, W):
    c, fs, k = F.quant_x(X.reshape(-1, X.shape[-1]), 6)
    cap.setdefault(name, []).append(c)
    return X @ W
toks, _ = F.M.batch(n.tr, 3, np.random.default_rng(77))
F.M.forward(n.P, toks, lin=lin)
out = {}
for enc in ("off", "split"):
    for tag, units, f in (("n01", 112, lambda w: w), ("lsb", 48, lambda w: w % 4)):
        units = units * NR // 16
        acc = []
        for i, (name, cs) in enumerate(cap.items()):
            W = n.P[name]
            q, wfs = F.M.quant_w(W, "int4")
            m = np.clip(np.rint(q / wfs[None, :] * 7).astype(int), -7, 7)
            x = np.concatenate(cs)[:128]
            pad = -len(m) % NR
            m = np.pad(m, ((0, pad), (0, 0))).reshape(-1, NR, m.shape[1])
            for P in F.digits(x, 6, "A", enc)[0]:
                P = np.pad(P, ((0, 0), (0, pad))).reshape(len(x), -1, NR)
                for s in (1, -1):
                    acc.append(np.einsum("vbi,bin->vbn", P, f(np.maximum(s * m, 0))).ravel() / (15 * units))
        a = np.concatenate(acc)
        out[f"{enc}_{tag}"] = {"n": a.size, "mean": a.mean(), **{f"p{p}": np.percentile(a, p) for p in (50, 99, 99.9, 99.99)}, "max": a.max()}
json.dump(out, open(HERE / f"results/line_stats{'' if NR == 16 else f'_nr{NR}'}.json", "w"), indent=1, default=float)
for k, v in out.items():
    print(k, {a: round(float(b), 3) for a, b in v.items()})
