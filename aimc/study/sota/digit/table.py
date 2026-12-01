"""A, B, TOPS/W and the accuracy rows of the one-pass tile against c01 measured the same way.
c01 rows: study/topology/results/c01/table.json (read-only), variants c_hn40 (comparator hn40) and p3 ('huge' with the simulated noise, 265 uV at sf/125).
CORRECTION (second report): the one-pass accuracy first reported used c01's v_ref, which puts level 31 at 0.44 VDD; with c01's top level (0.4 VDD, v_ref = top x 32/31) the signal is 10 % smaller. The ideal-bus one-pass rows now read the
same-top-level floor runs (results/floortop_*.json, missing = not run); the model rows (simulated bus) were not rerun and are marked.
One pass: t_iss = c01's (rowdac.py r1: the tapered 31-level switch bank settles no later than c01's 8 switches), or + dt where t_dac is stretched and the row side binds; A = 2 K N / t_iss;
area = c01's + row DAC switches + decode + level buffers - pass recombination; floor energy per vector = half of c01's (half the conversions and row drives; DERIVED, not recomputed).
Level buffers: 'formula' = charge_static's gm = 9 ln2 C / t on the whole bus of a tile (c01: 15 mA); 'simulated' = the smallest simulated follower current per level at which onepass.py passes the rows at the three hot corners.
  nix develop -c python3 table.py   -> results/table.json, prints. Self-check at the end."""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
AIMC = HERE.parents[2]
sys.path.insert(1, str(AIMC / "flow"))
import prim
card = json.load(open(AIMC / "flow/kit/sky130A/card.json")); R = card["rules"]
CS = json.load(open(AIMC / "study/charge_static/params.json"))["views"]["c01_tall_seg"]
TOPO = json.load(open(AIMC / "study/topology/results/c01/table.json"))
DA = lambda w: prim.device_area(w, R["poly_width_min"]["value"], 0, R["poly_overhang_of_gate"]["value"], R["sd_extension_end"]["value"], R["diff_space"]["value"], R["poly_space_min"]["value"])
A_T = R["min_transistor_footprint"]["value"]; STD, AN, NROW = 0.70, 0.80, 64                    # charge_static's utilisations
_s = card["switch"]["nfet_01v8_lvt"]; CJ = _s["caps"]["0"]["c_drain_fixed_w"]
def ron(f):
    x, y = _s["vsig_frac"], _s["ron_w"]["ss"]["125"]["1.62"]
    i = max(1, next(k for k, g in enumerate(x) if g >= f - 1e-12)); t = (f - x[i - 1]) / (x[i] - x[i - 1]); return y[i - 1] + t * (y[i] - y[i - 1])
W = [max(3.0, 12 * ron(0.4 * k / 31) / ron(0.4)) for k in range(1, 32)]                        # rowdac.py taper(12)
RB = CS["inclusive_area"]["ref_buffer"]["detail"]; J = RB["row level bus"]["i_A"] / RB["row level bus"]["w_um"]; I15 = RB["row level bus"]["i_A"]
T_DEC5, T_DEC3 = 264, 48                                                                       # ASSUMED: 2-to-4 (24 T) + 3-to-8 (48 T, charge_static's) + 32 x (NAND2 + inverter, 6 T) against charge_static's 48 T
D1 = dict(row_dac_switches=(sum(DA(w) for w in W) + DA(8) - 9 * DA(8)) * NROW / AN,          # 31 tapered level switches + ground switch against charge_static's 9 x 8 um
          decode_and_registers=NROW * (T_DEC5 - T_DEC3) * A_T / STD + NROW * 2 * 24 / 64 * A_T / STD,
          pass_recombination=-CS["inclusive_area"]["items_um2"]["6 recombination of passes (16-bit add + register) and block adders"]["um2"] / 1.75)
buf = lambda n, i: (n * 8 * DA(i / J) - RB["row level bus"]["area_um2"]) / AN                # charge_static's rule 8 DA(W) per buffer, against its one 15 mA buffer
pref = lambda i_tile: 256 * (i_tile + RB["CDAC references"]["i_A"]) * 1.8
C3 = RB["row level bus"]["load_F"]; C5 = C3 + NROW * (sum(W) - 64) * CJ                       # bus load of a tile by charge_static's formula, with the junctions of the wider bank
CMP = {"hn40": ("c_hn40", {"tt/27/1.8": 153, "ss/-40/1.62": 112, "ss/125/1.62": 173, "fs/125/1.62": 181, "sf/125/1.62": 198}), "huge265": ("p3", {"tt/27/1.8": 203, "ss/-40/1.62": 141, "ss/125/1.62": 222, "fs/125/1.62": 227, "sf/125/1.62": 265})}
#          name, passes, dt ps, extra um2 per tile, reference W, accuracy source (floor view or onepass.py case)
DES = [("c01 as reported (ideal bus; 15 mA by formula)", 2, 0, 0.0, pref(I15), "floor:c01_tall_seg"),
       ("one pass, ideal bus (%.0f mA by the same formula)" % (I15 * C5 / C3 * 1e3), 1, 0, sum(D1.values()) + buf(1, I15 * C5 / C3), pref(I15 * C5 / C3), "floor:c01p_onepass"),
       ("c01, simulated bus: 7 x 15 mA", 2, 0, buf(7, 15e-3), pref(7 * 15e-3), "2pass, 7 buffers x 15 mA, t_dac + 0 ps"),
       ("one pass, simulated bus: 31 x 4 mA", 1, 0, sum(D1.values()) + buf(31, 4e-3), pref(31 * 4e-3), "1pass, 31 buffers x 4 mA, t_dac + 0 ps"),
       ("one pass, 31 x 2 mA, t_dac + 150 ps", 1, 150, sum(D1.values()) + buf(31, 2e-3), pref(31 * 2e-3), "1pass, 31 buffers x 2 mA, t_dac + 150 ps")]
def acc(src, corner, tag, uv):
    c = corner.replace("/", "_")
    try:
        if src.startswith("floor:"):
            r = json.load(open(HERE / "results" / f"floor{'top' if src.endswith('onepass') else ''}_{src[6:]}_{c}_{uv}.json")); return r["mean"], min(r["snr_min"]), "floor, same top level as c01" if src.endswith("onepass") else "floor"
        r = json.load(open(HERE / "results" / f"acc_{c}_{tag}.json"))[src]; return r["mean"], min(r["snr_min"]), "model; one-pass rows there have level 31 at 0.44 VDD, about 0.55 dB optimistic" if src.startswith("1pass") else "model"
    except (FileNotFoundError, KeyError):
        return None
out = dict(sum_w_um=sum(W), one_pass_delta_um2_per_tile=D1, bus_load_F=dict(c01=C3, one_pass=C5), rows=[])
for tag, (var, uvs) in CMP.items():
    for r in [x for x in TOPO if x["variant"] == var]:
        q = CS["corners"][r["corner"]]["params"]; e_vec = r["A"] / r["tops_w_floor"] * 2 * r["t_iss"]             # J per vector of c01 (W x s)
        for name, np_, dt, ex, pr, src in DES:
            t = max(r["t_iss"], q["t_dac"] + q["t_sh"] + dt * 1e-12); A = 131.072e-9 / (np_ * t); mm2 = r["incl_mm2"] + ex * 256e-6
            pf = e_vec * np_ / 2 / (np_ * t); a = acc(src, r["corner"], tag, uvs[r["corner"]])
            out["rows"].append(dict(comparator=tag, corner=r["corner"], design=name, passes=np_, t_iss_ps=t * 1e12, A=A, mm2=mm2, B=A / mm2 * 100, tops_w_floor=A / pf, p_ref_W=pr, tops_w_ref=A / (pf + pr),
                                    d=a and a[0], snr_min=a and a[1], acc_from=a and a[2], rows=a and bool(a[0] <= 0.04 and a[1] >= 26.1)))
# sensitivity: charge_static counts 9 switches per row for the wire pair; if each of the two wires has its own bank, in both designs (ideal-bus rows, hn40, tt)
x2 = {"c01": 9 * DA(8) * NROW / AN * 256e-6, "one": (sum(DA(w) for w in W) + DA(8)) * NROW / AN * 256e-6}
r0, r1 = (next(r for r in out["rows"] if r["comparator"] == "hn40" and r["corner"] == "tt/27/1.8" and r["design"].startswith(k)) for k in ("c01 as reported", "one pass, ideal bus"))
out["B_ratio_ideal_bus"] = dict(as_counted=r1["B"] / r0["B"], both_wires_own_bank=(r1["A"] / (r1["mm2"] + x2["one"])) / (r0["A"] / (r0["mm2"] + x2["c01"])))
json.dump(out, open(HERE / "results/table.json", "w"), indent=1)
print("B ratio one pass / c01, ideal bus:", {k: round(v, 3) for k, v in out["B_ratio_ideal_bus"].items()})
print(f"sum of level-switch widths {sum(W):.0f} um (c01: 64); bus load {C3 * 1e12:.1f} -> {C5 * 1e12:.1f} pF; one pass, per tile um2:", {k: round(v) for k, v in D1.items()},
      "buffers:", {n: round(buf(k, i)) for n, k, i in (("1 x %.0f mA" % (I15 * C5 / C3 * 1e3), 1, I15 * C5 / C3), ("31 x 4 mA", 31, 4e-3), ("31 x 2 mA", 31, 2e-3), ("c01 7 x 15 mA", 7, 15e-3))})
for r in out["rows"]:
    a = "accuracy not run" if r["d"] is None else f"D {r['d']:+.4f} worst layer {r['snr_min']:.2f} dB ({r['acc_from']}) {'pass' if r['rows'] else 'FAIL'}"
    print(f"{r['comparator']:8s} {r['corner']:12s} {r['design']:48s} t_iss {r['t_iss_ps']:5.0f} ps A {r['A']:6.1f} B {r['B']:6.1f} {r['mm2']:.1f} mm2 TOPS/W {r['tops_w_floor']:.2f} floor, {r['tops_w_ref']:.2f} with {r['p_ref_W']:.1f} W of buffers | {a}")
c = [r for r in out["rows"] if r["design"].startswith("c01 as reported")]
assert abs(9 * DA(8) * NROW - CS["area_um2"]["dac_um2"]) < 1e-6                                  # my DA is charge_static's
assert all(abs(r["A"] - x["A"]) < 1e-6 * x["A"] and abs(r["B"] - x["B"]) < 1e-6 * x["B"] and abs(r["tops_w_ref"] - x["tops_w_ref"]) < 0.01 * x["tops_w_ref"] for r, x in zip(c, [x for v in ("c_hn40", "p3") for x in TOPO if x["variant"] == v])), "c01 rows must reproduce the topology table"
