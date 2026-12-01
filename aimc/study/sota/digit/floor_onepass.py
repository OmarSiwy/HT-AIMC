"""The patched floor (onepass.patch applied to a scratch copy of lib/, arch/, tb/, sim/, study/phase1; nothing frozen is touched) on view c01p_onepass and, as a regression, on c01_tall_seg.
Procedure of study/topology/c01_floor.py: 192 sequences, 4 draws (token seeds 11..14, tile seeds 1..4), power-of-two range wrapped around Layer.calibrate. Parameters: charge_static/params.json at the corner,
sigma_cmp and sigma_osv from the command line.   floor_onepass.py PATCHED_PHASE1_DIR VIEW CORNER CMP_uV OSV_uV [NSEQ DRAWS]  -> results/floor_<view>_<corner>_<cmp>.json"""
import json, math, statistics as st, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, sys.argv[1])
import floor as F
BITS = int(__import__("os").environ.get("BITS", "6"))        # 8: the 8-bit word (7-bit magnitude) through the same mapping
view, corner, cmp_, osv = sys.argv[2], sys.argv[3], float(sys.argv[4]) * 1e-6, float(sys.argv[5]) * 1e-6
nseq, draws = (int(sys.argv[6]), int(sys.argv[7])) if len(sys.argv) > 7 else (192, 4)
q = json.load(open(HERE.parents[2] / "study/charge_static/params.json"))["views"]["c01_tall_seg"]["corners"][corner]["params"]
prm = {k: x for k, x in q.items() if k != "nbit"}; prm.update(sigma_cmp=cmp_, sigma_osv=osv)
TOPCAP = __import__("os").environ.get("TOPCAP", "0") == "1"   # 1: the one-pass view gets c01's TOP LEVEL (0.4 VDD = v_ref 7/8), i.e. v_ref = top x 32/31, instead of c01's v_ref (which puts level 31 at 0.44 VDD)
if TOPCAP and view == "c01p_onepass":
    prm["v_ref"] = prm["v_ref"] * 7 / 8 * 32 / 31
orig = F.Layer.calibrate
def cal(self, xc):
    orig(self, xc); self.tiles = [2.0 ** np.ceil(np.log2(y)) for y in self.tiles]
F.Layer.calibrate = cal
n, d, clip, mins = F.Net(1), [], [], []
for k in range(draws):
    n.tokens = lambda m, rng_seed=5, _t=11 + k: F.M.batch(n.va, m, np.random.default_rng(_t))
    ex = F.evaluate(n, view, None, BITS, None, 64, nseq, 1, backend="exact")["loss"]
    r = F.evaluate(n, view, prm, BITS, None, 64, nseq, 1 + k, temp=273.15 + float(corner.split("/")[1]))
    d.append(r["loss"] - ex); clip.append(r["clip"]); mins.append(r["snr_min"])
se = st.stdev(d) / draws ** 0.5 if draws > 1 else 0.0
res = dict(view=view, corner=corner, sigma_cmp=cmp_, sigma_osv=osv, nseq=nseq, draws=draws, passes=r["passes"], d=d, mean=st.mean(d), se=se, snr_min=mins, clip=st.mean(clip), t_iss=r["t_iss_max"])
json.dump(res, open(HERE / "results" / f"floor{BITS if BITS != 6 else str()}{'top' if TOPCAP else ''}_{view}_{corner.replace('/', '_')}_{cmp_ * 1e6:.0f}{'' if (nseq, draws) == (192, 4) else f'_{nseq}x{draws}'}.json", "w"), indent=1)
print(f"{view:14s} {'same top level' if TOPCAP else ''} {corner:12s} cmp {cmp_ * 1e6:.0f} osv {osv * 1e6:.0f} uV {BITS} bit {nseq}x{draws}: passes {r['passes']} D {st.mean(d):+.4f} ({se:.4f}) worst layer {min(mins):.2f} dB ({' '.join('%.1f' % x for x in mins)}) clip {st.mean(clip):.5f} t_iss {r['t_iss_max'] * 1e12:.0f} ps", flush=True)
