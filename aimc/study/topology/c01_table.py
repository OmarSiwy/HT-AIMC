"""results/c01/table.md and table.json: every c01 A floor run of this directory (c01_floor.py variants), with the frozen rows (D mean <= 0.04, clip <= 0.016, every layer and draw >= 26.1 dB),
the t rule beside them (mean + 2.353 s.e. <= 0.04 PASS, mean - 2.353 s.e. > 0.04 FAIL, else UNRESOLVED), A (TOPS at 256 x 256), B (TOPS in 100 mm2, inclusive area) and TOPS/W.
Area: charge_static's inclusive c01 A with the power-of-two range (amend/params_extra.json incl_mm2.pow2) plus, for another comparator, the change of its device area by charge_static's own
footprint rule (derive.py DA = prim.device_area on the card's rules, analog utilisation 0.80), 32 converters per tile, 256 tiles.
TOPS/W: floor.py's energy (e_cmp = simulated energy ratio x charge_static's 2 C V^2), and with charge_static's reference-buffer power (ref_W, static) added."""
import glob, json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "flow"))
import prim
SCR = Path("/tmp/claude-1000/-home-omare-Documents-Projects-Research-HT-AIMC/0a750a55-d20a-474a-8388-47784607e323/scratchpad/p2_topology")
card = json.load(open(HERE.parents[1] / "flow/kit/sky130A/card.json"))
R = card["rules"]
DA = lambda w: prim.device_area(w, R["poly_width_min"]["value"], 0, R["poly_overhang_of_gate"]["value"], R["sd_extension_end"]["value"], R["diff_space"]["value"], R["poly_space_min"]["value"])
X = json.load(open(SCR / "cs_copy/amend/params_extra.json"))["c01_A"]
MM2, REF_W, TILES, NADC = X["incl_mm2"]["pow2"], X["ref_W"], X["tiles"], 32
CAND = dict(huge=dict(nlat=8, plat=8, rst_o=8), hn24p16=dict(nlat=24, plat=16, rst_o=16), hn40=dict(nlat=40, plat=16, rst_o=16))
def area(cand):
    d = sum(2 * (DA(CAND[cand][k]) - DA(CAND["huge"][k])) for k in ("nlat", "plat", "rst_o"))
    return MM2 + TILES * NADC * d / 0.80 / 1e6, d
C = ["tt/27/1.8", "ss/-40/1.62", "ss/125/1.62", "fs/125/1.62", "sf/125/1.62"]
MEAN = dict(p0="as derived by charge_static", p1="simulated noise + droop, offset as derived (41 uV)", p2="p1 + one trim at 27 C: offset drift to this corner", p3="p1 + background re-trim (20 K)",
            p4="p1 + sampler / reset pedestal mismatch outside the trim", n12="p3, noise x 1.2", n15="p3, noise x 1.5", c_hn24p16="p3 with comparator hn24p16", c_hn40="p3 with comparator hn40")
L = ["| variant | corner | sigma_cmp uV | sigma_osv uV | D mean (s.e.) | t rule | worst layer dB (draws) | rows (frozen) | t_iss ps | A TOPS | incl. mm2 | B TOPS/100 mm2 | TOPS/W floor | TOPS/W with ref buffers |", "|" + "---|" * 14]
out = []
for v in MEAN:
    for c in C:
        f = HERE / f"results/c01/final_{v}_{c.replace('/', '_')}.json"
        if not f.exists():
            continue
        r = json.load(open(f))
        mm2, dcomp = area(v[2:] if v.startswith("c_") else "huge")
        rows = bool(r["mean"] <= 0.04 and r["clip"] <= 0.016 and min(r["snr_min_layers"]) >= 26.1)
        p_floor = r["e_vec"] / r["t_vec"]
        x = dict(variant=v, meaning=MEAN[v], corner=c, sigma_cmp=r["params"]["sigma_cmp"], sigma_osv=r["params"]["sigma_osv"], d=r["mean"], se=r["se"], t_rule=r["verdict_004"], snr_min=min(r["snr_min_layers"]), snr_draws=r["snr_min_layers"],
                 clip=r["clip"], rows_frozen=rows, t_iss=r["t_iss"], A=r["tops"], incl_mm2=mm2, B=r["tops"] / mm2 * 100, tops_w_floor=r["tops_w"], tops_w_ref=r["tops"] / (p_floor + REF_W), p_floor_W=p_floor, comparator_area_change_um2=dcomp)
        out.append(x)
        L.append("| %s | %s | %.0f | %.0f | %.4f (%.4f) | %s | %.2f (%s) | %s | %.0f | %.1f | %.2f | %.1f | %.2f | %.2f |" % (v, c, x["sigma_cmp"] * 1e6, x["sigma_osv"] * 1e6, x["d"], x["se"], x["t_rule"], x["snr_min"],
                 " ".join("%.1f" % s for s in x["snr_draws"]), "pass" if rows else "FAIL", x["t_iss"] * 1e12, x["A"], mm2, x["B"], x["tops_w_floor"], x["tops_w_ref"]))
L += ["", "Meaning: " + "; ".join(f"{k} = {m}" for k, m in MEAN.items())]
(HERE / "results/c01/table.md").write_text("\n".join(L) + "\n")
json.dump(out, open(HERE / "results/c01/table.json", "w"), indent=1)
print("\n".join(L))
