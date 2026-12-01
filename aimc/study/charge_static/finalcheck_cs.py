"""Copy of study/phase1/finalcheck.py's procedure (192 sequences, 4 (token draw, tile seed) pairs) with this family's derived parameters at one corner.
  nix develop -c python3 finalcheck_cs.py VIEW CORNER     -> results/final_<view>.<corner>.json
Verdict as floor.md amendment 3: mean + 2.353 s.e. <= 0.05 PASS, mean - 2.353 s.e. > 0.05 FAIL, else UNRESOLVED. se = sd/2."""
import json, os, statistics as st, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "phase1"))
import floor as F
view, corner = sys.argv[1:3]
variant = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != "B" else None       # name in results/variants.json: its raw file holds the parameters and the row count
B = len(sys.argv) > 3 and sys.argv[3] == "B"
c, T, v = corner.split("/")
prm = {k: x for k, x in json.loads((HERE / "params.json").read_text())["views_B" if B else "views"][view]["corners"][corner]["params"].items() if k != "nbit"}
if variant:
    raw = json.loads((HERE / "results" / f"{view}.var_{variant}_{corner.replace('/', '_')}.json").read_text())
    prm = {k: x for k, x in raw["params"].items() if k != "nbit"}
enc = json.loads((HERE / "results" / f"{view}.{'B_' if B else ''}{corner.replace('/', '_')}.json").read_text())["bits"]["6"]["best"]["enc"]
n = F.Net(1)
nr = raw["nr"] if variant else F.native_nr(view)
d, smin, clip, snr = [], [], [], []
for k in range(4):
    n.tokens = lambda m, rng_seed=5, _t=11 + k: F.M.batch(n.va, m, np.random.default_rng(_t))
    ex = F.evaluate(n, view, None, 6, enc or "off", nr, 192, 1, backend="exact")["loss"]
    r = F.evaluate(n, view, prm, 6, enc, nr, 192, 1 + k, temp=float(T) + 273.15)
    d.append(r["loss"] - ex); smin.append(r["snr_min"]); clip.append(r["clip"]); snr.append(r["snr_pool"])
se = st.stdev(d) / 2
m = st.mean(d)
verd = "PASS" if m + 2.353 * se <= 0.05 else "FAIL" if m - 2.353 * se > 0.05 else "UNRESOLVED"
gate = "PASS" if m + 2.353 * se <= 0.04 else "FAIL" if m - 2.353 * se > 0.04 else "UNRESOLVED"
res = dict(view=view, corner=corner, enc=enc, nseq=192, d=d, mean=m, sd=st.stdev(d), se=se, verdict_bar_0p05=verd, verdict_gate_0p04=gate, snr_pool=st.mean(snr), snr_min_draws=smin, snr_min_mean=st.mean(smin), clip=st.mean(clip), params=prm)
out = HERE / "results" / f"final_{view}.{variant + '.' if variant else ''}{'B_' if B else ''}{corner.replace('/', '_')}.json"
out.write_text(json.dumps(res, indent=1))
print(f"{view} {variant or ''} nr {nr} {corner} {verd} (gate 0.04 {gate}) D {m:+.4f} +- {se:.4f} (sd {res['sd']:.4f}), snr_min {min(smin):.1f} (draws {['%.1f' % x for x in smin]}), clip {100*res['clip']:.2f} %")
