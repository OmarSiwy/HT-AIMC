"""Writes amendment2.md (tables from amend2.json, the leakage bound from the card). nix develop -c python3 mkamend2.py"""
import json, math, sys
from pathlib import Path
H = Path(__file__).resolve().parent
sys.argv = sys.argv[:1]; sys.path.insert(0, str(H.parent)); sys.path.insert(0, str(H))
import derive as D
d = json.loads((H / "amend2.json").read_text()); X = json.loads((H / "params_extra.json").read_text())
T = ["| design | LSB rule | incl. mm2 | ss/-40/1.62: A / B / TOPS/W | tt/27/1.8: A / B / TOPS/W | fs/125/1.62: SNR dB, D | lowest SNR (corner) | max D | max clip | fails without droop | 4 draws at the lowest-SNR corner: D, s.e., t rule, SNR |", "|" + "---|" * 11]
for n, x in d.items():
    for r in ("real", "pow2", "fixed4"):
        q = {k[len(r) + 1:]: v for k, v in x["runs"].items() if k.startswith(r + " ") and not k.endswith("draw4")}
        lo, a, W, f = min(q, key=lambda k: q[k]["snr_min"]), x["incl_mm2"][r], x["ref_W"], x["runs"][f"{r} draw4"]
        cell = lambda c: f"{q[c]['TOPS']:.1f} / {100 * q[c]['TOPS'] / a:.0f} / {q[c]['TOPS'] / (q[c]['P_W'] + W):.1f}"
        bad = [k for k, v in q.items() if not v["ok"]]
        T.append(f"| {n} | {r} | {a:.1f} | {cell('ss/-40/1.62')} | {cell('tt/27/1.8')} | {q['fs/125/1.62']['snr_min']:.1f}, {q['fs/125/1.62']['D']:.4f} | {q[lo]['snr_min']:.1f} ({lo}) | {max(v['D'] for v in q.values()):.4f} | {max(v['clip'] for v in q.values()):.4f} | {', '.join(bad) or 'none'} | {f['D']:.4f}, {f['se']:.4f}, {f['gate_t']}, {f['snr_min']:.1f}{'' if f['snr_min'] >= 26.1 else ' FAIL'} |")
B = ["| design | corner | line, t_sh, reset + samplers, mV | CDAC, 8 bit cycles at the slowest corner (17.2 ns), sampler, mV | LSB at YLSB 1.66, mV |", "|---|---|---|---|---|"]
P = json.loads((H.parent / "params.json").read_text())
for n in ("c01_A", "c01_B", "c04_A"):
    x = X[n]; w, s = x["widths"], D.CMP["sizes"][x["cmp"]]
    for c, v in [(c, v) for v in (1.62, 1.98) for c in ("tt", "ss", "ff", "sf", "fs")]:
        e = P["views_B" if n.endswith("_B") else "views"][x["view"]]["corners"][f"{c}/125/{v:g}"]; p = e["params"]
        I = D.at_vdd(D.card["switch"][D.LINE_SW]["leak_A_per_um"][c]["125"], v)
        cl = x["nr"] * (7 * p["c_u"] + p["c_tp"]); cd = D.CHOICE["c_s"][x["view"]] + s["win"] * D.CG
        B.append(f"| {n} | {c}/125/{v} | {1e3 * e["info"]["droop_V"]:.3f} | {1e3 * I * w['w_s'] * 17.2e-9 / cd:.3f} | {1e3 * 1.66 * 0.4 * v * 8 / 7 * p['c_u'] / (8 * cl):.3f} |")
t = (H / "amend2_head.md").read_text().replace("@@T@@", "\n".join(T)).replace("@@B@@", "\n".join(B))
(H / "amendment2.md").write_text(t); print("\n".join(B[:13]))
