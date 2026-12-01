#!/usr/bin/env python3
"""Card arithmetic behind study/sota/lit/record.md. No simulation.
Inputs (read-only): flow/kit/sky130A/card.json, study/charge_static/params.json (c01_tall_seg, design A).
Run from the repository root: python3 study/sota/lit/arith.py
Every number printed is a card entry, a params.json entry, or arithmetic on them; ASSUMED values are named as such."""
import json, math, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
card = json.load(open(os.path.join(ROOT, "flow/kit/sky130A/card.json")))
c01 = json.load(open(os.path.join(ROOT, "study/charge_static/params.json")))["views"]["c01_tall_seg"]
K = 1.380649e-23
inc = c01["inclusive_area"]
items = inc["items_um2"]
INCL = inc["total_um2"]                                   # one 64 x 4 instance, inclusive
CONV = items["4 converters: comparators, CDAC, logic"]["um2"]
CELLS = items["2 multiply cells, lines, dummy"]["um2"]
info = {k: c01["corners"][k]["info"] for k in ("tt/27/1.8", "ss/-40/1.62", "sf/125/1.62")}
prm = {k: c01["corners"][k]["params"] for k in info}
LSB = info["sf/125/1.62"]["lsb_V"]
mim = card["passives"]["mim"]["cap_mim_m3_1"]["20x20"]["density_F_um2"]


def p(*a):
    print(*a)


p("# c01 A instance: inclusive %.0f um2, converters %.0f (%.0f %%), cells+lines %.0f (%.0f %%), n_il %d, LSB %.0f uV at sf/125/1.62"
  % (INCL, CONV, 100 * CONV / INCL, CELLS, 100 * CELLS / INCL, c01["n_il"], LSB * 1e6))

p("\n## a. kT/C of a hold capacitor at 398 K against the c01 LSB (document: 20 fF hold caps)")
for c in (20e-15, 100e-15, 1e-12):
    v = math.sqrt(K * 398.15 / c)
    p("  C %5.0f fF: sqrt(kT/C) %.0f uV = %.2f LSB; MIM area %.0f um2 (card cap_mim_m3_1 20x20, %.3f fF/um2)"
      % (c * 1e15, v * 1e6, v / LSB, c / mim, mim * 1e15))
assert 500e-6 < math.sqrt(K * 398.15 / 20e-15) < 550e-6

p("\n## b. One pass with a 31-level (5-bit magnitude) row DAC instead of two passes with 7 levels")
ntau = math.log(2 * 31) / math.log(2 * 7)
p("  half-LSB settling needs ln(62)/ln(14) = %.2f times the time constants of the 7-level DAC" % ntau)
dac = c01["area_um2"]["dac_um2"]
for k in info:
    i, q = info[k], prm[k]
    row = max(i["t_row_s"] * ntau, i["t_line_reset_s"])
    old = max(i["t_row_s"], i["t_line_reset_s"])
    tiss1 = max(q["t_dac"] + (row - old) + q["t_sh"], 8 * q["t_bit"] / c01["n_il"])
    p("  %-12s t_row %.0f ps, line reset %.0f ps, t_dac %.0f, t_sh %.0f, t_iss %.0f ps -> one pass t_iss %.0f ps: A x %.2f"
      % (k, i["t_row_s"] * 1e12, i["t_line_reset_s"] * 1e12, q["t_dac"] * 1e12, q["t_sh"] * 1e12,
         i["t_iss_s"] * 1e12, tiss1 * 1e12, 2 * i["t_iss_s"] / tiss1))
sw = dac * (31 / 7 - 1)
buf = inc["ref_buffer"]["detail"]["row level bus"]["area_um2"]
lo = sw + buf * (ntau - 1)                    # same bus load per level, 1.56 x gm
hi = sw + buf * (31 / 7 * ntau - 1)           # ASSUMED worst case: buffer area scales with the number of levels too
p("  area added per instance: switches %.0f um2 (dac_um2 x 24/7), level buffers %.0f to %.0f um2 (ASSUMED scaling range)"
  % (sw, buf * (ntau - 1), buf * (31 / 7 * ntau - 1)))
p("  B factor if t_iss is unchanged: 2/(1+%.3f) = %.2f to 2/(1+%.3f) = %.2f (pass-recombination adders not credited)"
  % (lo / INCL, 2 / (1 + lo / INCL), hi / INCL, 2 / (1 + hi / INCL)))

p("\n## c. Array capacitors reused as the SAR CDAC (no sampled copy, so no interleaving): c01's own n_il table")
t1, t8 = c01["n_il_table"]["1"], c01["n_il_table"]["8"]
incl1 = INCL - CONV * 7 / 8 - items["7 calibration and timing"]["um2"] * 7 / 8
p("  n_il 1: t_iss %.2f ns, bare %.0f um2; n_il 8: %.2f ns, bare %.0f um2 (ss/-40/1.62)"
  % (t1["t_iss_s"] * 1e9, t1["tile_um2"], t8["t_iss_s"] * 1e9, t8["tile_um2"]))
p("  B ratio bare %.2f, inclusive about %.2f (inclusive n_il 1 estimated: %.0f um2); A ratio %.3f"
  % (t8["t_iss_s"] / t1["t_iss_s"] * t8["tile_um2"] / t1["tile_um2"], t8["t_iss_s"] / t1["t_iss_s"] * INCL / incl1,
     incl1, t8["t_iss_s"] / t1["t_iss_s"]))
cd = c01["area_um2"]["adc_detail_um2"]
p("  what it would remove: CDAC %.0f of %.0f um2 per SAR (%.0f %%); swing gain <= C_cdac/C_line = 107 fF / %.0f fF = %.0f %%"
  % (cd["cdac"], cd["total"], 100 * cd["cdac"] / cd["total"], info["tt/27/1.8"]["c_line_F"] * 1e15,
     100 * 107e-15 / info["tt/27/1.8"]["c_line_F"]))

p("\n## d. Gain-cell (2T) weight storage built from kit FETs (no DRAM capacitor in the kit)")
wmin = card["rules"]["nfet_wmin_std"]["value"]
csn = card["switch"]["nfet_01v8"]["caps"]["0"]["cgg_on_w"] * wmin + card["switch"]["nfet_01v8"]["caps"]["0"]["c_drain_fixed_w"] * wmin
p("  storage node: read-gate %.2f fF + write-drain %.2f fF = %.2f fF at W %.2f um (card switch caps)"
  % (card["switch"]["nfet_01v8"]["caps"]["0"]["cgg_on_w"] * wmin * 1e15,
     card["switch"]["nfet_01v8"]["caps"]["0"]["c_drain_fixed_w"] * wmin * 1e15, csn * 1e15, wmin))
DV = 0.3  # ASSUMED: stored level may lose 0.3 V before the bit is refreshed
for dev in ("nfet_01v8", "pfet_01v8_hvt"):
    for cor in ("tt", "ff", "fs", "sf", "ss"):
        ileak = card["switch"][dev]["leak_A_per_um"][cor]["125"]["1.62"] * wmin
        p("  write device %-13s %s/125/1.62: leak %.2e A -> %.1f us to lose %.1f V (ASSUMED threshold; leak at |VDS| = VDD, an upper bound)"
          % (dev, cor, ileak, csn * DV / ileak * 1e6, DV))
cellmac = c01["area_um2"]["cell_per_mac_um2"]
save = c01["area_um2"]["cell_um2"] * 16 / 48     # ASSUMED: 4 bits x 6T today, 4 bits x 2T after; 48 transistors per cell (ASK 14)
p("  cell %.1f um2 (48 T) -> %.1f um2 (32 T, ASSUMED 6T -> 2T per bit); instance -%.0f um2 = -%.1f %% -> B x %.3f, before any refresh circuit"
  % (cellmac, cellmac * 32 / 48, save, 100 * save / INCL, INCL / (INCL - save)))

p("\n## e. Time-domain input: minimum pulse tick of 2 FO4 (ASSUMED 2; FO4 from card logic.svt), before integration and TDC")
fo = card["logic"]["svt"]["fo"]
for name, cor, t, v in (("tt/27/1.8", "tt", "27", "1.8"), ("ss/-40/1.62", "ss", "m40", "1.62")):
    f4 = fo[cor][t][v]["tp_fo4"]
    c = info[name]["t_iss_s"] * 2
    p("  %-12s FO4 %.0f ps; 7 ticks (3-bit rail) %.2f ns, 15 ticks (4-bit rail) %.2f ns; c01 whole 6-bit word (2 passes) %.2f ns"
      % (name, f4 * 1e12, 7 * 2 * f4 * 1e9, 15 * 2 * f4 * 1e9, c * 1e9))

p("\n## f. Analog sum of 4 segments before one conversion (WaveCharge idea), 1 pF hold capacitors as in the orchestrator's model")
tav = info["tt/27/1.8"]["t_iss_s"]
ntau = math.log(1 / 0.003)                    # settle to 0.3 % (ASSUMED target, one tenth of the 3 % gain error that costs 2.5 dB)
gm = 1e-12 * ntau / tav
g = card["gamma"]["data"]["nfet_01v8"]["0.15"]
gmid = g["gm_S"] / g["id_A"]
pw = gm / gmid * card["supply"]["vdd_nom"]["value"] * 2
p("  unity-gain stage driving 1 pF to 0.3 %% within t_iss %.2f ns: gm %.1f mS, at gm/ID %.1f (card gamma point) %.2f mA, differential %.1f mW per stage"
  % (tav * 1e9, gm * 1e3, gmid, gm / gmid * 1e3, pw * 1e3))
p("  256 columns x 4 segments: %.1f W for the stages (c01 tile at tt: 62.3 TOPS / 2.7 TOPS/W = %.0f W)" % (256 * 4 * pw, 62.3 / 2.7))
avt = card["mismatch"]["nfet_01v8"]["sizes"]["0.42x0.15"]["avt_single_Vum"]
p("  200 uV offset without trim needs WL = (A_VT/200 uV)^2 = %.0f um2 per input device (card A_VT %.2f mV um): trim is needed"
  % ((avt / 200e-6) ** 2, avt * 1e3))
caps = 4 * 4 * 1e-12 / mim                    # 4 stages x (ping-pong 2 x differential 2) x 1 pF, per column of 256 rows
saved = 3 * CONV / 4                          # 3 of the 4 instances' converters, per column (an instance has 4 columns)
col = INCL                                    # 4 instances x INCL / 4 columns
p("  per column of 256 rows: converters saved %.0f um2, hold capacitors added %.0f um2 (buffers not sized); area -%.0f %% -> B x %.2f at most"
  % (saved, caps, 100 * (saved - caps) / col, col / (col - saved + caps)))
