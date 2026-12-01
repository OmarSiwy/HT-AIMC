"""results/area_table.md: inclusive area with the status of each item, and TOPS/mm2 at five corners, for the points of the sweep (results/area2*.json)."""
import json
from pathlib import Path
H = Path(__file__).resolve().parent
CS = ["tt/27/1.8", "ss/-40/1.62", "ss/125/1.62", "ff/-40/1.95", "ff/125/1.95"]
def load(nr, lsb):
    return json.load(open(H / f"results/area2{'' if nr == 16 else f'_nr{nr}'}_lsb{lsb}.json"))
L = ["# Inclusive area (study/AREA.md). I included, E estimated. tt 27 C 1.8 V is the objective of the sweep; other corners read the same tile", ""]
row = "| %-9s | %-28s | %6s | %7s | %s |"
L += [row % ("view", "point", "mm2", "TOPS tt", " | ".join("TOPS/mm2 " + c for c in CS)), "|---|---|---|---|" + "---|" * len(CS)]
def best(P, view, key=lambda p: p["tops_mm2"][CS[0]]):
    return max([p for p in P if p["view"] == view], key=key)
pts = []
for nr, lsb in ((16, 1), (16, 4), (32, 4), (64, 4)):
    P = load(nr, lsb)
    pts.append((f"NR {nr}, LSB rule {'calibrated per tile (needs scale, not counted)' if lsb == 1 else 'fixed 4 units'}", "n01_ascpa", best(P, "n01_ascpa"), nr, lsb))
P = load(16, 4)
for n in (2, 4, 8):
    pts.append((f"NR 16, fixed LSB, n_il {n}", "n01_ascpa", best([p for p in P if p["n_il"] == n], "n01_ascpa"), 16, 4))
for n in (2, 4, 8):
    pts.append((f"NR 32, fixed LSB, n_il {n}", "n01_ascpa", best([p for p in load(32, 4) if p["n_il"] == n], "n01_ascpa"), 32, 4))
pts += [("native", "n04_hybrid_msb", best(P, "n04_hybrid_msb"), 16, 4), ("native", "n08_casp", best(P, "n08_casp"), 16, 4)]
sel = {}
for name, view, b, nr, lsb in pts:
    L.append(row % (view[:3], f"{name}, n_il {b['n_il']}, M {b['M']}", "%.1f" % b["mm2"], "%.1f" % b["tops"][CS[0]], " | ".join("%.3f" % b["tops_mm2"][c] for c in CS)))
    sel[(view, name)] = b
L += ["", "Cells alone (bare, the earlier kind of number) and shares, for the two points used:", ""]
for name, view, b, nr, lsb in pts:
    if name.startswith("NR 32, LSB") or view != "n01_ascpa":
        tot = b["area_um2"]
        e = sum(v for s, v in b["items"].values() if s == "E")
        L.append(f"## {view} {name} (n_il {b['n_il']}, M {b['M']}): {tot:.0f} um2 per tile, {b['mm2']:.1f} mm2, estimated share {100 * e / tot:.0f} %")
        for k, (s, v) in b["items"].items():
            L.append(f"- [{s}] {k}: {v:.0f} um2 ({100 * v / tot:.1f} %)")
        L.append("")
(H / "results/area_table.md").write_text("\n".join(L) + "\n")
print("\n".join(L[:22]))
