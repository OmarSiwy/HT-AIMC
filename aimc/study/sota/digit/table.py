"""A, B, TOPS/W of the one-pass tile against c01 measured the same way (c01 rows: study/topology/results/c01/table.json, variants c_hn40 and p3 = 'huge' with the simulated 265 uV; read-only).
One pass: same t_iss as c01 (rowdac.py r1: the tapered 31-level switch bank settles no later than c01's 8 switches at every corner), A x 2, area = c01's + row DAC + decode + level buffers - pass recombination.
  nix develop -c python3 table.py [ib_mA=1]      -> results/table.json, prints the table. Self-check at the end."""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
AIMC = HERE.parents[2]
sys.path.insert(1, str(AIMC / "flow")); sys.path.insert(1, str(HERE)); sys.argv[1:] = sys.argv[1:] or ["1"]
import prim
IB = float(sys.argv[1]) * 1e-3
card = json.load(open(AIMC / "flow/kit/sky130A/card.json")); R = card["rules"]
CS = json.load(open(AIMC / "study/charge_static/params.json"))["views"]["c01_tall_seg"]
TOPO = json.load(open(AIMC / "study/topology/results/c01/table.json"))
DA = lambda w: prim.device_area(w, R["poly_width_min"]["value"], 0, R["poly_overhang_of_gate"]["value"], R["sd_extension_end"]["value"], R["diff_space"]["value"], R["poly_space_min"]["value"])
A_T = R["min_transistor_footprint"]["value"]; STD, AN = 0.70, 0.80                               # charge_static's utilisations
_s = card["switch"]["nfet_01v8_lvt"]
def ron(f):
    x, y = _s["vsig_frac"], _s["ron_w"]["ss"]["125"]["1.62"]
    i = next(k for k, g in enumerate(x) if g >= f - 1e-12); i = max(i, 1); t = (f - x[i - 1]) / (x[i] - x[i - 1]); return y[i - 1] + t * (y[i] - y[i - 1])
W = [max(3.0, 12 * ron(0.4 * k / 31) / ron(0.4)) for k in range(1, 32)]                        # rowdac.py taper(12)
RB = CS["inclusive_area"]["ref_buffer"]["detail"]; J = RB["row level bus"]["i_A"] / RB["row level bus"]["w_um"]
NROW = 64
d_dac = (sum(DA(w) for w in W) + DA(8) - 9 * DA(8)) * NROW / AN                              # 31 tapered level switches + ground switch against charge_static's 9 x 8 um
T_DEC5, T_DEC3 = 264, 48                                                                       # ASSUMED: 2-to-4 (24 T) + 3-to-8 (48 T, charge_static's) + 32 x (NAND2 + inverter, 6 T) against charge_static's 48 T
d_dec = NROW * (T_DEC5 - T_DEC3) * A_T / STD + NROW * 2 * 24 / 64 * A_T / STD                 # + 2 more register bits per row shared by 64 tiles
d_buf = (31 * 8 * DA(IB / J) - RB["row level bus"]["area_um2"]) / AN                         # charge_static's rule 8 DA(W) per buffer
d_rec = -CS["inclusive_area"]["items_um2"]["6 recombination of passes (16-bit add + register) and block adders"]["um2"] / 1.75    # the pass adder and register; block adders stay
D = dict(row_dac_switches=d_dac, decode_and_registers=d_dec, level_buffers=d_buf, pass_recombination=d_rec)
P_REF1 = 256 * (31 * IB + RB["CDAC references"]["i_A"]) * 1.8
out = dict(ib_A=IB, sum_w_um=sum(W), delta_um2_per_tile=D, p_ref_W=P_REF1, rows=[])
for var, name in (("c_hn40", "hn40"), ("p3", "huge, simulated noise")):
    for r in [x for x in TOPO if x["variant"] == var]:
        a1 = r["incl_mm2"] + sum(D.values()) * 256e-6
        A1 = 2 * r["A"]; pf = r["A"] / r["tops_w_floor"]
        out["rows"].append(dict(comparator=name, corner=r["corner"], t_iss_ps=r["t_iss"] * 1e12, c01=dict(A=r["A"], B=r["B"], mm2=r["incl_mm2"], tops_w_floor=r["tops_w_floor"], tops_w_ref=r["tops_w_ref"]),
                                one=dict(A=A1, B=A1 / a1 * 100, mm2=a1, tops_w_floor=2 * r["tops_w_floor"], tops_w_ref=A1 / (pf + P_REF1)),
                                one_two_wire_dacs=dict(B=A1 / (a1 + (sum(DA(w) for w in W) + DA(8)) * NROW / AN * 256e-6) * 100, c01_B=r["A"] / (r["incl_mm2"] + 9 * DA(8) * NROW / AN * 256e-6) * 100)))
json.dump(out, open(HERE / "results/table.json" if IB == 1e-3 else HERE / f"results/table_{sys.argv[1]}mA.json", "w"), indent=1)
print(f"buffers 31 x {IB * 1e3:g} mA; sum of level-switch widths {sum(W):.0f} um (c01: 64); per tile um2:", {k: round(v) for k, v in D.items()}, f"total {sum(D.values()):+.0f}; reference power {P_REF1:.1f} W (c01 7.5)")
for r in out["rows"]:
    c, o = r["c01"], r["one"]
    print(f"{r['comparator']:22s} {r['corner']:12s} t_iss {r['t_iss_ps']:5.0f} ps | c01: A {c['A']:5.1f} B {c['B']:5.1f} {c['mm2']:.1f} mm2 TOPS/W {c['tops_w_floor']:.2f} / {c['tops_w_ref']:.2f} | one pass: A {o['A']:5.1f} B {o['B']:5.1f} {o['mm2']:.1f} mm2 TOPS/W {o['tops_w_floor']:.2f} / {o['tops_w_ref']:.2f}"
          f" | B ratio {o['B'] / c['B']:.2f} (both DACs counted for two wires: {r['one_two_wire_dacs']['B'] / r['one_two_wire_dacs']['c01_B']:.2f})")
assert abs(9 * DA(8) * NROW - CS["area_um2"]["dac_um2"]) < 1e-6                                  # my DA is charge_static's
assert all(abs(r["c01"]["A"] - 131.072 / 2 / (r["t_iss_ps"] * 1e-3)) < 0.01 * r["c01"]["A"] for r in out["rows"])
