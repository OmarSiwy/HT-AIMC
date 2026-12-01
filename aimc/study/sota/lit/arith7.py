#!/usr/bin/env python3
"""ASAP7 arithmetic behind study/sota/lit/record.md, section "ASAP7". No simulation.
Inputs (read-only): study/asap7/card7.json (orchestrator's card: FO4, latch tau, R_on, leakage per fin, 27 corners),
study/charge_static/params.json (c01 on sky130, for the ratios that are carried over).
Run from the repository root: python3 study/sota/lit/arith7.py
The card has no capacitor, no wire R or C, no mismatch and no SF/FS corner, so nothing here sizes a tile. ASSUMED values are named."""
import json, math, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
c7 = json.load(open(os.path.join(ROOT, "study/asap7/card7.json")))["data"]
c01 = json.load(open(os.path.join(ROOT, "study/charge_static/params.json")))["views"]["c01_tall_seg"]
K = 1.380649e-23
CORNERS = ("TT/27/0.7", "SS/-40/0.63", "SS/125/0.63", "FF/125/0.77")
sky = c01["corners"]["ss/-40/1.62"]["info"]
RATIO = sky["t_decision_s"] / 111e-12        # c01's simulated decision over its late latch tau (record.md: 1153 ps, 111 ps)
assert 9 < RATIO < 12, RATIO

print("## a. Speed on the ASAP7 card, and an 8-bit SAR conversion by c01's own bit-cycle recipe")
print("   recipe: decision = %.1f x latch tau (c01's simulated ratio at ss/-40/1.62, ASSUMED to carry over) + 4 FO4 logic + 3 FO4 DAC" % RATIO)
for k in CORNERS:
    d = c7[k]
    tbit = RATIO * d["tau_latch_s"] + 7 * d["fo4_s"]
    print("   %-12s FO4 %.1f ps, latch tau %.2f ps, bit cycle %.0f ps, 8 bits %.2f ns; 2-FO4 tick %.0f ps: 7 ticks %.2f ns, 15 ticks %.2f ns"
          % (k, d["fo4_s"] * 1e12, d["tau_latch_s"] * 1e12, tbit * 1e12, 8 * tbit * 1e9,
             2 * d["fo4_s"] * 1e12, 14 * d["fo4_s"] * 1e9, 30 * d["fo4_s"] * 1e9))
f_sky = 6.608618052261857e-11                 # sky130 card logic.svt.fo tt/27/1.8 tp_fo4 (flow/kit/sky130A/card.json)
print("   FO4 ratio sky130 tt/27/1.8 over ASAP7 TT/27/0.7: %.1f" % (f_sky / c7["TT/27/0.7"]["fo4_s"]))

print("\n## b. Supply: thermal noise does not shrink with the supply, the signal does")
lsb = c01["corners"]["sf/125/1.62"]["info"]["lsb_V"]
for vs, v7 in ((1.62, 0.63), (1.8, 0.7)):
    print("   c01's LSB %.0f uV at %.2f V; the same fractions of a %.2f V supply give %.0f uV (ASSUMED: same array, same level fractions)"
          % (lsb * 1e6 * vs / 1.62, vs, v7, lsb * 1e6 * v7 / 1.62))
l7 = lsb * 0.63 / 1.62
for c in (20e-15, 100e-15, 1e-12):
    v = math.sqrt(K * 398.15 / c)
    print("   hold capacitor %5.0f fF at 398 K: %.0f uV = %.2f LSB at 0.63 V (%.2f LSB on sky130)" % (c * 1e15, v * 1e6, v / l7, v / lsb))
print("   capacitance for the same noise in LSB grows by (1.62/0.63)^2 = %.1f; the kit has no MIM layer (DRM Table 2.3.1)" % ((1.62 / 0.63) ** 2))

print("\n## c. One pass, 31 levels")
for v in (0.63, 0.7, 0.77):
    print("   %.2f V rail to rail: level step %.1f mV, 0.6 %% of full scale = %.1f mV" % (v, v / 31 * 1e3, 0.006 * v * 1e3))
d = c7["TT/27/0.7"]
print("   switch R_on per fin: n %.1f kohm, p %.1f kohm (TT/27/0.7); no resistor layer and no mismatch model in the kit"
      % (d["ronn"] / 1e3, d["ronp"] / 1e3))

print("\n## d. Gain-cell storage: time to lose 0.1 V per 0.1 fF of node capacitance (both ASSUMED; the card has no gate capacitance)")
for k in ("TT/27/0.7", "TT/125/0.7", "SS/125/0.63", "FF/125/0.77"):
    i = c7[k]["leakn"]
    print("   %-12s rvt n leak %.3g A per fin: %.1f ns; with the SRAM-Vt device, ASSUMED 19 x lower (ASAP7 paper Table 3, 25 C: 0.019 vs 0.001 nA): %.0f ns"
          % (k, i, 0.1e-15 * 0.1 / i * 1e9, 0.1e-15 * 0.1 / (i / 19) * 1e9))
