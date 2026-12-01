"""Builds the compact markdown table for record.md from results/table.json and results/final/*.json (192-sequence verdicts). python3 mktab.py > stdout"""
import json
from pathlib import Path
H = Path(__file__).resolve().parent
T = json.loads((H / "results/table.json").read_text())["rows"]
fin = {}
for f in (H / "results/final").glob("*.json"):
    d = json.loads(f.read_text()); fin[(d["view"], d["corner"])] = d
out = ["| view | corner | b | D (48 seq) | D 192x4 (se) | gate .04 / .05 | SNR_min | t_iss ns | pass | TOPS | mm2 | TOPS/mm2 | TOPS/W |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for r in T:
    if r["b"] != 6 and not (r["corner"] == "tt/27/1.8" and r["b"] in (4, 8)):
        continue
    f = fin.get((r["view"], r["corner"]))
    g = f"{f['mean']:+.3f} ({f['se']:.3f})" if f and r["b"] == 6 else "-"
    v = (f"{f['verdict_04']} / {f['verdict_05']}" if f and r["b"] == 6 else "-")
    out.append(f"| {r['view'][:4]} | {r['corner']} | {r['b']} | {r['D']:+.3f} | {g} | {v} | {r['snr_min']:.1f} | {r['t_iss'] * 1e9:.2f} | {r['passes']} | {r['tops']:.2f} | {r['area_mm2']:.1f} | {r['tops_mm2']:.2f} | {r['tops_w']:.2f} |")
print("\n".join(out))
