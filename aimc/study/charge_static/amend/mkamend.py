"""Writes amendment.md from amend.json. python3 mkamend.py"""
import json
from pathlib import Path
H = Path(__file__).resolve().parent
d = json.loads((H / "amend.json").read_text())
C = ("tt/27/1.8", "ss/-40/1.62", "ss/125/1.62", "ff/-40/1.95", "ff/125/1.95", "sf/125/1.62")
def pick(r):
    ok = [q for q in r.values() if q["ok"]]
    return min(ok, key=lambda q: q["passes"] * q["t_iss"]) if ok else None
def allok(x, rule): return all(pick(x["runs"][f"{rule} {c} t48"]) for c in C)
L = []
for rule in ("real", "pow2"):
    L += [f"\n### LSB rule: {rule}\n", "| design (rows, comparator) | " + " | ".join(C) + " | incl. mm2 | passes rows at all 6 |", "|---|" + "---|" * (len(C) + 2)]
    for n, x in d.items():
        cells = []
        for c in C:
            q = pick(x["runs"][f"{rule} {c} t48"])
            if q is None:
                cells.append("fails"); continue
            A, a = q["TOPS"], x["incl_mm2"][rule]
            cells.append(f"{A:.2f} / {100 * A / a:.1f} / {A / q['P_floor_W']:.1f} / {A / (q['P_floor_W'] + x['ref_W']):.1f}")
        L.append(f"| {n} ({x['nr']}, {x['cmp']}) | " + " | ".join(cells) + f" | {x['incl_mm2'][rule]:.1f} | {'yes' if allok(x, rule) else 'NO'} |")
M = ["| design | rule | mean D (192 seq, 4 draws) | s.e. | frozen row (mean <= 0.04) | t rule (2.353 s.e.) | lowest worst-layer SNR dB |", "|---|---|---|---|---|---|---|"]
for n, x in d.items():
    for rule in ("real", "pow2"):
        r = x["runs"].get(f"{rule} sf/125/1.62 draw4")
        for e, q in (r or {}).items():
            M.append(f"| {n} | {rule} | {q['D']:.4f} | {q['se']:.4f} | {'pass' if q['gate_mean'] else 'FAIL'} | {q['gate_t']} | {q['snr_min']:.1f}{'' if q['snr_min'] >= 26.1 else ' FAIL'} |")
A = ["| view | mapping | " + " | ".join(C) + " |", "|---|---|" + "---|" * len(C)]
for n in ("a05", "n07"):
    for e in ("off", "split"):
        A.append(f"| {n} | {e} ({2 if e == 'off' else 4} passes) | " + " | ".join("{D:.3f}, {snr_min:.1f} dB, clip {clip:.4f}, {v}".format(v="ok" if q["ok"] else "fails", **q) for q in (d[n]["runs"][f"real {c} t48"][e] for c in C)) + " |")
w = {n: max(max(q["clip"] for q in r.values() if q["ok"]) for k, r in x["runs"].items() if k.endswith("t48") and any(q["ok"] for q in r.values())) for n, x in d.items()}
R = [f"- {n}: inclusive area as reported {x['incl_reported_mm2']:.1f} mm2; with the programmable range: real {x['incl_mm2']['real']:.1f}, pow2 {x['incl_mm2']['pow2']:.1f}. YLSB used across tiles and passes: {x['ylsb_range'][0]:.2f} to {x['ylsb_range'][1]:.2f}." for n, x in d.items()]
t = (H / "amend_head.md").read_text()
for k, v in (("@@AB@@", L), ("@@DRAW@@", M), ("@@MAP@@", A), ("@@RANGE@@", R)):
    t = t.replace(k, "\n".join(v))
(H / "amendment.md").write_text(t); print(t)
