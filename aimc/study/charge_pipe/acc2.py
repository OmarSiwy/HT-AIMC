"""Accuracy with the LSB rule that would be built. floor.py's Layer.calibrate is wrapped (not edited): the real-valued YLSB of every tile and pass is replaced by a rule.
 real: floor.py's own; p2up / p2near: nearest power of two, up / nearest; fixV: one constant V for every tile and pass (no range control: pass weight and LSB are a shift).
usage: acc2.py VIEW NR CORNER ENC RULE NSEQ DRAWS [nbit-hi-scale] -> json line appended to results/acc2.jsonl"""
import json, math, statistics as st, sys, os
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "phase1"))
import floor as F
view, nr, corner, enc, rule, nseq, draws = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5], int(sys.argv[6]), int(sys.argv[7])
sfx = ("" if nr == 16 else f"_nr{nr}") + ("_x2" if os.environ.get("GEOM_SIZE") == "2" else "") + ("_lsb4" if rule.startswith("fix4") else "")     # the parameters are derived for the LSB the timing must resolve
P = json.load(open(HERE / f"params{sfx}.json"))["views"][view]["corners"][corner]["params"]
orig = F.Layer.calibrate
def rule_fn(y):
    if rule == "real":
        return y
    if rule == "p2up":
        return 2.0 ** np.ceil(np.log2(y))
    if rule == "p2near":
        return 2.0 ** np.round(np.log2(y))
    assert rule.startswith("fix")
    return np.full_like(y, float(rule[3:]))
def calibrate(self, xc):
    orig(self, xc)
    self.tiles = [rule_fn(np.asarray(t)) for t in self.tiles]
F.Layer.calibrate = calibrate
d, snr, clip, mins, eop, tis = [], [], [], [], [], []
n = F.Net(1)
for k in range(draws):
    n.tokens = lambda m, rng_seed=5, _t=11 + k: F.M.batch(n.va, m, np.random.default_rng(_t))
    ex = F.evaluate(n, view, None, 6, enc, nr, nseq, 1, backend="exact")["loss"]
    r = F.evaluate(n, view, P, 6, enc, nr, nseq, 1 + k, temp=273.15 + float(corner.split("/")[1]))
    d.append(r["loss"] - ex); snr.append(r["snr_pool"]); clip.append(r["clip"]); mins.append(r["snr_min"]); eop.append(r["e_op_tile"]); tis.append(r["t_iss_max"])
res = dict(view=view, nr=nr, corner=corner, enc=enc, rule=rule, nseq=nseq, draws=draws, d=d, mean=st.mean(d), se=st.stdev(d) / math.sqrt(draws) if draws > 1 else None,
           snr_pool=st.mean(snr), snr_min=min(mins), clip=st.mean(clip), passes=r["passes"], size=int(os.environ.get("GEOM_SIZE", 1)), e_op=st.mean(eop), t_iss_view=max(tis))
with open(HERE / "results/acc3.jsonl", "a") as f:
    f.write(json.dumps(res) + "\n")
print(view, nr, corner, enc, rule, "D %.4f" % res["mean"], "min %.1f" % res["snr_min"], "clip %.2e" % res["clip"], flush=True)
