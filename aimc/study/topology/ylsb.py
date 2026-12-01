"""Output range (YLSB, product units) that floor.py gives each n01 tile instance and pass, per mapping, and the per-layer SNR of ideal and base builds.
Uses floor.py's own calibration (Layer.calibrate); nothing is run on a tile. -> results/ylsb.json"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "phase1"))
import floor as F
n, out = F.Net(1), {}
for enc in ("off", "split"):
    cap, Ls = {}, {}
    names = [k for k in n.P if k not in ("E", "P")]
    def lin(name, X, W):
        c, fs, k = F.quant_x(X.reshape(-1, X.shape[-1]), 6)
        cap.setdefault(name, []).append(c[:128])
        if name not in Ls:
            Ls[name] = F.Layer(name, names.index(name), n.P[name], "n01_ascpa", dict(view="n01_ascpa", b=6, fam="A", enc=enc, NR=16, ncal=128, ylsb_fixed=None, tile=None, dflt=None), {}, 0)
        return (c @ Ls[name].m).astype(float).reshape(X.shape[:-1] + (W.shape[1],)) * 0 + X @ W
    ctok, _ = F.M.batch(n.tr, 3, np.random.default_rng(77))
    F.M.forward(n.P, ctok, lin=lin)
    per = {}
    for name in names:
        L = Ls[name]
        L.calibrate(np.concatenate(cap[name]).astype(np.int64))
        per[name] = dict(K=L.K, N=L.N, scale=[float(s) for s in L.scale], ylsb_median=[float(np.median(t)) for t in L.tiles], ylsb_min=[float(t.min()) for t in L.tiles], ylsb_max=[float(t.max()) for t in L.tiles],
                         frac_below_4=[float((t < 4).mean()) for t in L.tiles])
    allv = [np.concatenate([Ls[nm].tiles[p].ravel() for nm in names]) for p in range(len(Ls[names[0]].tiles))]
    out[enc] = dict(layers=per, all_passes={f"pass{p}": dict(median=float(np.median(v)), p10=float(np.percentile(v, 10)), p90=float(np.percentile(v, 90)), frac_below_4=float((v < 4).mean())) for p, v in enumerate(allv)})
    print(enc, {k: {a: round(b, 2) for a, b in v.items()} for k, v in out[enc]["all_passes"].items()})
    for name in names:
        print("  ", name, per[name]["K"], per[name]["N"], "scale", [round(s, 2) for s in per[name]["scale"]], "ylsb median", [round(x, 2) for x in per[name]["ylsb_median"]])
json.dump(out, open(HERE / "results/ylsb.json", "w"), indent=1)
