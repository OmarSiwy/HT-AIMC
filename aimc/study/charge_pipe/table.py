"""results/table.md from results/final_*.json and params.json: 6 bit, 192 sequences, 4 draws. Area: 1024 tiles for 256 x 256. Row verdict needs D (gate 0.04, t 2.353), clip <= 0.016 and the lowest layer SNR >= 26.1 dB in every draw."""
import glob, json
from pathlib import Path
H = Path(__file__).resolve().parent
P = json.load(open(H / "params.json"))["views"]
L = ["| view | corner | map | passes | D mean (s.e.) | worst-layer SNR dB | t_iss ns | TOPS | TOPS/mm2 | TOPS/W (view) | all rows |", "|---|---|---|---|---|---|---|---|---|---|---|"]
for f in sorted(glob.glob(str(H / "results/final_*.json")), key=lambda f: ("_bbd" in f, "_off" in f, f)):
    r = json.load(open(f)); mm = P[r["view"]]["area_um2"] * 1024 / 1e6
    ok = r["verdict_004"] == "PASS" and r["clip"] <= 0.016 and min(r["snr_min_layers"]) >= 26.1
    L.append("| %s%s | %s | %s | %d | %.4f (%.4f) %s | %.1f | %.3f | %.1f | %s | %.2f | %s |" % (r["view"], " n_st 4 BBD" if r["bbd"] else "", r["corner"], r["enc"], r["passes"], r["mean"], r["se"], r["verdict_004"].lower(),
             min(r["snr_min_layers"]), r["t_iss"] * 1e9, r["tops"], "-" if r["bbd"] else "%.3f" % (r["tops"] / mm), r["tops_w"], "pass" if ok else "FAIL"))
(H / "results/table.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
for v, V in P.items():
    print(v, "area mm2 for 1024 tiles %.1f" % (V["area_um2"] * 1024 / 1e6))
