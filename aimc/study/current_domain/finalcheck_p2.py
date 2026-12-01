"""The 192-sequence, 4-draw procedure of study/phase1/finalcheck.py, copied, with the parameters, temperature and encoding of a params.json entry (finalcheck.py runs the
view's defaults). python3 finalcheck_p2.py SCRATCHDIR VIEW CORNER ENC OUT.json ; runs from the mirror of the frozen phase1 code. Token seeds 11..14, tile seeds 1..4,
D = loss(tile) - loss(exact), verdict with the one-sided 95 % t (3 d.o.f., 2.353; floor.md amendment 4): PASS if mean + 2.353 s.e. <= bar, FAIL if mean - 2.353 s.e. > bar."""
import json, os, statistics as st, sys
from pathlib import Path
import numpy as np
scr, view, corner, enc, outp = sys.argv[1:6]
HERE = Path(__file__).resolve().parent
M = Path(scr) / "aimc/study/phase1"
sys.path.insert(0, str(M)); sys.dont_write_bytecode = True
os.chdir(M)
import floor as F
R = json.loads((HERE / "params.json").read_text())
params = {k: float(x) for k, x in R[view][corner]["params"].items()}
temp = float(corner.split("/")[1]) + 273.15
n = F.Net(1); nr = F.native_nr(view)
d, snr, clip, sm = [], [], [], []
for k in range(4):
    n.tokens = lambda m, rng_seed=5, _t=11 + k: F.M.batch(n.va, m, np.random.default_rng(_t))
    ex = F.evaluate(n, view, None, 6, enc or "off", nr, 192, 1, backend="exact")["loss"]
    r = F.evaluate(n, view, params, 6, enc, nr, 192, 1 + k, temp=temp)
    d.append(r["loss"] - ex); snr.append(r["snr_pool"]); clip.append(r["clip"]); sm.append(r["snr_min"])
se = st.stdev(d) / 2; m = st.mean(d)
bar = lambda b: "PASS" if m + 2.353 * se <= b else "FAIL" if m - 2.353 * se > b else "UNRESOLVED"
res = dict(view=view, corner=corner, enc=enc, nseq=192, d=d, mean=m, sd=st.stdev(d), se=se, verdict_05=bar(0.05), verdict_04=bar(0.04), snr_pool=st.mean(snr), snr_min=min(sm), clip=st.mean(clip))
json.dump(res, open(outp, "w"), indent=1)
print(f"{view} {corner} {enc} D {m:+.4f} se {se:.4f} sd {res['sd']:.4f} 0.05:{res['verdict_05']} 0.04:{res['verdict_04']} snr_min {res['snr_min']:.1f} clip {100 * res['clip']:.2f}%", flush=True)
