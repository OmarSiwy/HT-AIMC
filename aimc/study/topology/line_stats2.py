"""Line levels on the floor's own network (calibration text, 6 bit, both mappings), for the present drive (one line per sign, 0 -> VDD) and for the
complementary drive (both arms fire, +w up on P and down on N). Fractions of the line's full scale 15 x 112 sub-units. Method of charge_pipe/line_stats.py. -> results/line_stats2.json"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "phase1"))
import floor as F
n, cap, FS = F.Net(1), {}, 15 * 112
def lin(name, X, W):
    c, fs, k = F.quant_x(X.reshape(-1, X.shape[-1]), 6)
    cap.setdefault(name, []).append(c)
    return X @ W
toks, _ = F.M.batch(n.tr, 3, np.random.default_rng(77))
F.M.forward(n.P, toks, lin=lin)
out = {}
pc = lambda a: {"n": int(a.size), "mean": float(a.mean()), **{f"p{p}": float(np.percentile(a, p)) for p in (50, 99, 99.9, 99.99)}, "max": float(a.max())}
for enc in ("off", "split"):
    pos, neg, resth = [], [], []
    for name, cs in cap.items():
        q, wfs = F.M.quant_w(n.P[name], "int4")
        m = np.clip(np.rint(q / wfs[None, :] * 7).astype(int), -7, 7)
        x = np.concatenate(cs)[:128]
        pad = -len(m) % 16
        m = np.pad(m, ((0, pad), (0, 0))).reshape(-1, 16, m.shape[1])
        for P in F.digits(x, 6, "A", enc)[0]:
            P = np.pad(P, ((0, 0), (0, pad))).reshape(len(x), -1, 16)
            pos.append(np.einsum("vbi,bin->vbn", P, np.maximum(m, 0)).ravel() / FS)
            neg.append(np.einsum("vbi,bin->vbn", P, np.maximum(-m, 0)).ravel() / FS)
            resth.append(np.broadcast_to((15 * np.maximum(-m, 0).sum(1) / FS)[None], (len(x),) + m.sum(1).shape).ravel())
    pos, neg, resth = map(np.concatenate, (pos, neg, resth))
    out[enc] = dict(present_line=pc(np.concatenate([pos, neg])), diff_abs=pc(np.abs(pos - neg)), common=pc((pos + neg) / 2), fired_total=pc(pos + neg),
                    static_imbalance_abs=pc(np.abs(resth - (resth.mean()))), rest_high_P=pc(resth))
    print(enc, {k: {a: round(b, 3) for a, b in v.items() if a != "n"} for k, v in out[enc].items()})
json.dump(out, open(HERE / "results/line_stats2.json", "w"), indent=1)
