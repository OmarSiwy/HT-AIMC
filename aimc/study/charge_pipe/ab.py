"""Values A (TOPS at 256 x 256), B (TOPS at 100 mm2, inclusive area) and TOPS/W for the best design of each search. -> results/ab_table.md, results/ab.json
Search space: NR 16 and 32 (n01), 16 (n04, n08); sizes x1 and x2 (NR 32 x2: simulator error, not available); n_il 1..8; adder copies 1..12; fixed LSB 4.
A: largest worst-case fraction of the best TOPS over the five corners, smallest area among ties. B: largest TOPS/mm2 at tt. Both rules before TOPS/W was computed.
Energy per vector: instances x 4 passes x view e_op (its own E_ADC macro) + output adders, row registers, channel registers (energy.py, clock pins in) + reference buffer 2 mA per tile x 4 t_iss, then x 1.1 clock tree (ASSUMED) on the clocked part.
No leakage, no glitches, no wires: lower bound of the energy, upper bound of TOPS/W."""
import json
from pathlib import Path
H = Path(__file__).resolve().parent
CS = ["tt/27/1.8", "ss/-40/1.62", "ss/125/1.62", "ff/-40/1.95", "ff/125/1.95"]
EN = json.load(open(H / "results/energy.json"))
FF = EN["dfxtp_clk_J_per_cycle"]
ACC = {}
for f in ("acc2", "acc3"):
    for l in open(H / f"results/{f}.jsonl"):
        r = json.loads(l)
        if r["enc"] == "split" and r["rule"] == "fix4":
            k = (r["view"], r["nr"], r.get("size", 1), r["corner"])
            if r["nseq"] == 192:
                ACC.setdefault(k, {}).update(d=r["mean"], se=r["se"], snr=r["snr_min"], clip=r["clip"])
            if "e_op" in r:
                ACC.setdefault(k, {}).update(e_op=r["e_op"])
def ok(a):
    return "d" in a and a["d"] + 2.353 * a["se"] <= 0.04 and a["clip"] <= 0.016 and a["snr"] >= 26.1
def energy(p, c, a):
    v, n = float(c.split("/")[2]), 1024 * 16 // p["nr"]
    nb, s = 256 // p["nr"], (v / 1.8) ** 2
    ck = s * 4 * (256 * EN[f"ccsum_NB{nb}"]["E_total_J"] + n * p["nr"] * 4 * FF + n * 4 * 16 * FF) * 1.1
    return n * 4 * a["e_op"] + ck + n * 2e-3 * v * 4 * p["t_iss"][c], n * 4 * a["e_op"]
pts = [p for f in ("area2_lsb4", "area2_x2_lsb4", "area2_nr32_lsb4") for p in json.load(open(H / f"results/{f}.json"))]
out, L = {}, ["| view | best for | design | mm2 | corner | A: TOPS 256x256 | B: TOPS at 100 mm2 | TOPS/W | D | worst layer dB | rows |", "|---|---|---|---|---|---|---|---|---|---|---|"]
for v in ("n01_ascpa", "n04_hybrid_msb", "n08_casp"):
    P = [p for p in pts if p["view"] == v]
    top = {c: max(q["tops"][c] for q in P) for c in CS}
    A = max(P, key=lambda p: (round(min(p["tops"][c] / top[c] for c in CS), 3), -p["area_um2"]))
    B = max(P, key=lambda p: p["tops_mm2"][CS[0]])
    for n, p in (("A", A), ("B", B)):
        for c in CS + ["fs/125/1.62"]:
            a = ACC.get((v, p["nr"], p["size"], c), {})
            e, ev = energy(p, c, a) if "e_op" in a else (None, None)
            r = dict(A=p["tops"][c], B=100 * p["tops_mm2"][c], tops_w=131.072e3 / (e * 1e12) / 1e0 if e else None, acc=a, ok=ok(a), e_vec=e, e_view=ev)
            r["tops_w"] = 131072 / e / 1e12 if e else None
            out[f"{v} {n} {c}"] = dict(r, nr=p["nr"], size=p["size"], n_il=p["n_il"], M=p["M"], dig=p["dig"], mm2=p["mm2"], t_iss=p["t_iss"][c])
            L.append("| %s | %s | NR %d x%d n_il %d M %d | %.1f | %s | %.1f | %.1f | %s | %s | %s | %s |" % (v[:3], n, p["nr"], p["size"], p["n_il"], p["M"], p["mm2"], c, r["A"], r["B"],
                     "%.3f" % r["tops_w"] if e else "-", "%.4f" % a["d"] if "d" in a else "-", "%.2f" % a["snr"] if "snr" in a else "-", "pass" if r["ok"] else "FAIL" if "d" in a else "not run"))
json.dump(out, open(H / "results/ab.json", "w"), indent=1)
(H / "results/ab_table.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
