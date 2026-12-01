"""results/table.md, results/table.json from results/final_*.json, params.json and results/cycsum.json.
Part 1, floor rows: every finalcheck run. Rows verdict (deciding runs only, 192 x 4): D gate 0.04 at t 2.353, clip <= 0.016, lowest layer >= 26.1 dB in every draw.
Part 2, A and B of each design at the four corners, two ways of timing the transfer, both applied to old and new:
  F  charge_pipe's formula with its ASSUMED gate counts (t_rst + 3 x 2 FO4 + t_sh), measured parts from hop.py; this is the t_iss the floor runs carry
  G  the real-gate cycle bench (cyc.py, cycsum.py 'period fixed gaps'); the channel time uses the same tracking time; n_il by the rule (smallest n <= 8 that keeps up at the four corners)
  A = 2 K N / (passes t_iss); B = A / (inclusive area of 1024 tiles) x 100 mm2, area items of charge_pipe/area2.py with the changed blocks recomputed (params.area)
TOPS/W: floor.py's (the view's fixed E_ADC), and with 8 simulated comparator decisions in place of the view's E_ADC (CDAC, SAR logic and the recombination digital are in neither)."""
import glob, json, math
from pathlib import Path
import params as PR
H = Path(__file__).resolve().parent
P = json.load(open(H / "params.json"))
CY = json.load(open(H / "results/cycsum.json"))
CP = str(PR.SCR / "cp_copy/results") + "/"
C = ["tt/27/1.8", "ss/-40/1.62", "ss/125/1.62", "fs/125/1.62"]
E_ADC = lambda v: (100e-15 * 8 + 1e-18 * 4 ** 8) * v * v
L = ["## Floor rows", "| set | corner | map | run | passes | D mean (s.e.) | worst layer dB (per draw) | clip | TOPS/W view | TOPS/W sim cmp | rows |", "|" + "---|" * 11]
F, rows = {}, []
def add(name, r, e_dec):
    v = r["params"]["vdd_nom"]
    e2 = r["e_vec"] + 1024 * r["passes"] * 4 * (8 * e_dec - E_ADC(v))
    dec = r.get("nseq", 192) == 192 and len(r["d"]) == 4
    ok = (r["verdict_004"] == "PASS" and r["clip"] <= 0.016 and min(r["snr_min_layers"]) >= 26.1) if dec else None
    x = dict(set=name, corner=r["corner"], enc=r["enc"], deciding=dec, passes=r["passes"], d=r["mean"], se=r["se"], snr_min=min(r["snr_min_layers"]), snr_draws=r["snr_min_layers"], clip=r["clip"], t_iss=r["t_iss"],
             A=r["tops"], tops_w_view=r["tops_w"], tops_w_simcmp=2 * 65536 / e2 / 1e12, rows=ok, e_vec=r["e_vec"])
    rows.append(x)
    if dec:
        F[(name, r["corner"], r["enc"])] = x
    L.append("| %s | %s | %s | %s | %d | %.4f (%s) | %.2f (%s) | %.4f | %.2f | %.2f | %s |" % (name, r["corner"], r["enc"], "192x4" if dec else "screen %dx%d" % (r.get("nseq", 192), len(r["d"])), r["passes"],
             r["mean"], "-" if r["se"] is None else "%.4f" % r["se"], min(r["snr_min_layers"]), " ".join("%.1f" % s for s in r["snr_min_layers"]), r["clip"], r["tops_w"], x["tops_w_simcmp"], {True: "pass", False: "FAIL", None: "-"}[ok]))
e0 = {r["corner"]: r["e_dec"] for r in json.load(open(H / "results/cmp_c0.json"))}
for c in C:
    for enc in ("split", "off"):
        add("cp_reported", json.load(open(CP + f"final_n01_ascpa_{c.replace('/', '_')}_{enc}.json")), e0[c])
for name, S in P["sets"].items():
    ecm = {r["corner"]: r["e_dec"] for r in json.load(open(H / f"results/cmp_{S['intent']['cmp']}.json"))}
    for c in C:
        for enc in ("split", "off"):
            for f in sorted(glob.glob(str(H / f"results/final_{name}_{c.replace('/', '_')}_{enc}*.json"))):
                add(name, json.load(open(f)), ecm[c])

# ---------------------------------------------------------------- part 2
def design(label, src, enc, passes, cyc=None, t_fixed=None, n_fix=None):
    """src: parameter set whose floor rows and analog details are used; cyc: key of cycsum.json for the G timing; t_fixed: reported t_iss (cp row)."""
    S = P["sets"][src]
    det = {c: S["corners"][c][enc]["detail"] for c in C}
    if t_fixed:
        th, tc = t_fixed, {c: 0.0 for c in C}
    elif cyc:
        g1, g2 = max(CY[cyc][c]["d1"] for c in C) * 1e-12, max(CY[cyc][c]["d2"] for c in C) * 1e-12
        th = {c: CY[cyc][c]["period_fixed"] * 1e-12 for c in C}
        tc = {c: det[c]["t_ch"] - (2 * det[c]["nov"] + det[c]["row"] + det[c]["t_sh"]) + g1 + CY[cyc][c]["T_E"] * 1e-12 + g2 for c in C}
    else:
        th, tc = {c: det[c]["t_hop"] for c in C}, {c: det[c]["t_ch"] for c in C}
    n = n_fix or min(8, max(math.ceil(tc[c] / th[c] - 1e-9) for c in C))
    ti = {c: max(th[c], tc[c] / n) for c in C}
    ar, it, M = PR.area(src, ti, n)
    out = dict(design=label, source_set=src, enc=enc, passes=passes, timing="reported" if t_fixed else "G" if cyc else "F", n_il=n, M=M, area_um2=ar, corners={})
    for c in C:
        a = 131.072 / (passes * ti[c] * 1e9)
        fr = F.get(("cp_reported" if t_fixed else src, c, enc))
        out["corners"][c] = dict(t_hop=th[c], t_ch=tc[c], t_iss=ti[c], A=a, B=a / (ar * 1024e-6) * 100, rows=fr and fr["rows"], snr_min=fr and fr["snr_min"], d=fr and fr["d"],
                                 tops_w_view=fr and fr["tops_w_view"], tops_w_simcmp=fr and fr["tops_w_simcmp"])
    return out
cpr = {c: json.load(open(CP + f"final_n01_ascpa_{c.replace('/', '_')}_split.json"))["t_iss"] for c in C}
DES = [design("reported baseline (charge_pipe's stored runs)", "base_sim", "split", 4, t_fixed=cpr, n_fix=8),
       design("baseline, same benches (base_sim)", "base_sim", "split", 4, n_fix=8), design("baseline, same benches (base_sim)", "base_sim", "split", 4, cyc="cs128_h10", n_fix=8),
       design("+ cell gate at fanout 4", "base_sim", "split", 4, cyc="cs128_h4"),
       design("64-unit CDAC (s64)", "s64", "split", 4), design("64-unit CDAC (s64)", "s64", "split", 4, cyc="cs64_h10"), design("64-unit CDAC + fanout 4", "s64", "split", 4, cyc="cs64_h4"),
       design("64-unit CDAC + comparator c1 (s64c1)", "s64c1", "split", 4), design("64-unit CDAC + c1 (s64c1)", "s64c1", "split", 4, cyc="cs64_h10"),
       design("NEW: 64-unit CDAC + c1 + fanout 4", "s64c1", "split", 4, cyc="cs64_h4"),
       design("complementary drive + 64 + c1 (d2s64c1)", "d2s64c1", "split", 4),
       design("two passes 'off', 4x CDAC, c1b, calibrations (best_off4c)", "best_off4c", "off", 2, n_fix=8)]
L += ["", "## A (TOPS at 256 x 256) and B (TOPS in 100 mm2, inclusive area) at tt/27/1.8, ss/-40/1.62, ss/125/1.62, fs/125/1.62",
      "| design | timing | passes | n_il | M | area um2/tile | t_iss ps | A | B | all rows (192x4) | TOPS/W view | TOPS/W sim cmp |", "|" + "---|" * 12]
j = lambda d, k, f: " / ".join(("-" if d["corners"][c][k] is None else f % d["corners"][c][k]) for c in C)
for d in DES:
    L.append("| %s | %s | %d | %d | %d | %.0f | %s | %s | %s | %s | %s | %s |" % (d["design"], d["timing"], d["passes"], d["n_il"], d["M"], d["area_um2"], " / ".join("%.0f" % (d["corners"][c]["t_iss"] * 1e12) for c in C),
             j(d, "A", "%.1f"), j(d, "B", "%.1f"), " / ".join({True: "pass", False: "FAIL", None: "-"}[d["corners"][c]["rows"]] for c in C), j(d, "tops_w_view", "%.2f"), j(d, "tops_w_simcmp", "%.2f")))
(H / "results/table.md").write_text("\n".join(L) + "\n")
json.dump(dict(floor=rows, designs=DES), open(H / "results/table.json", "w"), indent=1)
print("\n".join(L))
