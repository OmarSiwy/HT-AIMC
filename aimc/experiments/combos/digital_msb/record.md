# digital_msb: c06_pair64 with the top weight bit summed digitally

**Verdict: keep as the leading option; adopt only if the digital half's wires are confirmed by a placement.** The gain holds at typical and at slow with the wire model, and shrinks to the 10 % band at slow if the wires are 5 fF per net.

## Primary result (consistent sizing, `consistent.py`; supersedes every number below it)
compare7's rule is inconsistent about C_line: its unit and noise treat C_line as including C_h, its array, area and accuracy call treat it as excluding C_h, and its unit omits cw and cfix. Here: array Ca, C_h beside it, r = C_h/(Ca+C_h), unit with the cell fraction in, noise = 2 kT/C_h + comparator^2, r free in 7 values, pair.py share=1, stress by nscale, ONE grid of n (1.2 to 2.3 by 0.1) for every tile, 72 runs at 192 x 4. Hardware fixed at typical; not resized per corner. TOPS in 100 mm2, [derived]:
| | n | typ | slow cold SS/-40 | fast | slow hot SS/125 (liberty-timed) | area |
|---|---|---|---|---|---|---|
| c06, D <= 0.033 | 1.8 (D 0.0330, on the line) | 29.8k | 19.2k | 32.6k | 22.0k | 2.75 |
| **1 digital bit**, D <= 0.033 | 1.9 (D 0.0321, 28.0 dB) | **40.7k** | **26.6k** | **45.2k** | 28.3k | 1.99 |
| c06, also +25 % noise (0.0399) | 1.6 | 24.0k | 15.5k | 26.3k | 17.7k | 3.42 |
| **1 digital bit**, also +25 % noise (0.0374) | 1.7 | **38.6k** | **25.3k** | **42.9k** | 26.8k | 2.09 |
| 2 digital bits, D <= 0.033 | 2.0, r 0.1 | 28.4k | 23.0k | 31.7k | 19.7k | 1.82 |
| digital bar | - | 25.5k | 20.7k | 28.5k | 18.1k [bar x FO4] | - |
- Gain over c06: +36 / +39 % (typ / slow) at the margin, +61 / +63 % with the noise stress. Over the bar: typ +60 / +52 %, slow cold +29 / +22 %.
- r: optimum 0.2 for c06 and 1 bit, as in compare7; 0.1 for 2 bits. **No ranking between c06 and 1 bit changes.** What changes: the levels (c06 25.4k -> 29.8k at the margin) and 2 bits (see below).
- **Wire risk at slow (slow cold / slow hot):** designed for 5 fF per net 24.5k / 22.7k (margin), 23.4k / 21.6k (noise); placement design but wires turn out 5 fF: 23.6k / 20.2k and 22.4k / 19.2k. Against the bar (20.7k / 18.1k) that is +8 to +18 % cold, +6 to +25 % hot: the lower ends are **inside the 10 % band**.
- Slow cold is set by the comparator (140 ps), not the digital half; slow hot by the digital half. The SS liberty (0.63 V, 100 C) gives 1.37 to 1.48 times TT for the trees (1.44 used at SS/125), the card's FO4 1.233 at SS/-40 and 1.408 at SS/125. My earlier slow figures used FO4 only and, for the resized rows, different hardware per corner (29.0k): do not use them.
- 2 bits: my first report said n 1.1 and a collapse; that was mostly the unit omitting cw (4 fF against a 1-bit cell of 1 to 8 fF). Consistently sized it takes n 2.0 and is still 30 % below 1 bit (28.4k), digital area 1.5 of 1.82 mm2. Verdict unchanged: no.

## Tracking or sampled after settling (reply to the lead)
By charge conservation and equipartition the choice does not change the numbers: attenuation cl/(cl+ch) and total noise kT/C_h per node hold for a C_h that tracks, and for one that is reset by its own switch and then connected after the line has settled. [reasoning, no circuit simulated] I therefore do not claim tracking; the repository does not say which. It does change two other things, neither budgeted: (a) if C_h is not reset, the previous sample of that channel leaks in at about r/(1+r) (17 % at r 0.2); (b) sampling after settling needs its own phase (the view has `t_sh` separate from `t_dac`), and the row phase (16 FO4 + 30 ps) has no line reset or C_h reset in it either. The views c01p_onepass, c05_pair32 and c06_pair64 compute `v_unit` and `sig_kt` from `c_line` alone (c05:78-79, c06:78-79, c01p:80-81): they have the same omission as the old pair.py. Read, not run.

## Old-rule numbers (compare7's C_line, unequal n grids): footnote only, kept for the trail
## What it is (block diagram in words)
Weight magnitude `|w| = 4 d + a` (d = top bit, a = 0..3). The analog array of c06 stays (pair of 64-row charge lines, one pass, C_h per interleaved converter, 8-bit SAR, 8-way interleave) but each cell has 3 unit capacitors instead of 7 (the top bit's 4 units are gone); the line capacitance falls from 14.1 pF to 2.35 pF and C_h from 2.8 pF to 0.47 pF (c06 n 1.6 against this n 1.7), because the analog error in product units is the same but the array only carries 3/7 of it. The digital half: one AND per cell of d with each x bit, 2's complement, signed by the weight sign (`AOI22`: x when w > 0, ~x when w < 0, none when d = 0; the ones-complement and sign-bit corrections are static constants of the weights, added once per column), summed exactly in a Dadda carry-save tree with a register every two levels, per 128 rows, per column; column sum = L x ADC code (per 128-row block) + 4 x digital sum. Signed sums are exact (bit-exact check below).

## Numbers (RVT, wires from placement, n = 1.7 common margin)
| | typ | slow | fast |
|---|---|---|---|
| TOPS in 100 mm2 (this tile, resized per corner as compare7 does) | 40,400 | 29,000 (not usable, see above) | 45,000 |
| same, TT hardware fixed (copies, sizes as built) | 40,400 | 26,400 | 44,800 |
| c06 (recalibrated baseline, n 1.6) | 25,400 | 16,300 | 27,900 |
| digital bar (carry-save, scaled) | 25,500 | 20,700 | 28,500 |
| this repo's own 3-bit digital tile, SAME generator and area rule | 22,300 | 18,100 | 24,900 |
| A, TOPS 256 x 256 (tile / c06 / bar) | 809 / 822 / 880 | 529 / 529 / 714 | 898 / 898 / 983 |
| TOPS/W (tile / c06 / bar) | 52 / 41 / 12-18 | same energy model (not scaled by corner) | same |
| W/mm2 at typical | 7.8 (c06 6.1) | | |
| Area split, typ | caps 0.354, converters and drivers 0.034, row switches 0.048, logic 0.156 = 0.682; digital 1.321 (3 copies); total **2.00 mm2** against c06 3.23 | | |
| Energy per MVM, typ | 2.53 nJ: analog 0.65 (cells 0.06, converters 0.43, logic), digital 1.88 (74 %) | | |
Design point: r = 0.2, n_il = 8, f = 0.7, 3 digital copies, 128-row trees with a register every 2 levels, RVT, period 486 ps (copies 3 -> 162 ps); V_top 180.6 mV, C_line 2.35 pF, C_h 0.47 pF, C_int 0.73 pF, unit cap 10.2 fF, 1.7 units of noise per conversion. TOPS/W counts 74 % digital: bus and broadcast wires are in it, glitch factor 1.5 [assumed].
**Sweep (compare7 SWEEP, resized per point), tile n 1.7 / c06, k TOPS in 100 mm2:** base 40.4/25.4, W 0.20 35.3/16.6, **W 0.35 46.1/47.4 (c06 ahead by 3 %, inside the band)**, gamma 2 37.5/19.7, density 22 33.4/14.3, all three bad 23.9/7.1, slow 29.0/16.3, fast 45.0/27.9. Less sensitive to the capacitor assumptions because caps are 0.35 of 2.0 mm2; more sensitive to the digital ones (wire 5 fF flat: 32.4/24.3/36.2k typ/slow/fast).

## Accuracy with the network in the loop (192 sequences x 4 draws, 6 bit inputs, all known noise, nd = digital bits)
Model: `pair_msb.py` = `pair.py` (6fe231e, share=1) with declared edits (`mk_pair.py`); nd = 0 gives pair.py bit for bit, D 0.0408, 27.1 dB against the COMBOS check (D 0.0408, 27.1 dB). The digital part is computed exactly (no noise), the analog part as pair.py.
| | n (7-step units) | D | worst layer dB |
|---|---|---|---|
| c06 baseline (recalibrated) | 1.6 | 0.0292 | 28.8 |
| nd 1, 8 bit | **1.7** | **0.0316** | **27.7** (margin D <= 0.033, W >= 26.6; n 1.8 gives D 0.0376 and fails) |
| nd 1, 8 bit, n 1.6 | | 0.0279 | 28.3 |
| nd 1, 7 bit | 1.5 | 0.0311 | 28.0 (n 1.7 fails). 7 bits adds no throughput (the row phase and the digital trees set the interval, not the converter), and the allowance is lower. |
| nd 2, 8 bit | 1.1 | 0.0295 | 28.3 (n 1.15 fails): analog carries 1-bit weights, line capacitance collapses to 0.7 pF; (artifact of the unit, see above) B 27.6k: the digital half doubles (1.54 mm2 of 1.87) while the analog area is already small. 1-bit analog is not worth it. |
| nd 2, n 1.2 | | 0.0434 | 26.5 fails |
| Full digital 3 bits (nd 3), same generator: 22.3k, 13 TOPS/W: worse than the bar's 25.5k scaled estimate by 13 %, i.e. the generator agrees with the bar; the hybrid is what moves it. | | | |

Stress at n = 1.7 (same 192 x 4, full budget), D / dB: base 0.0316 / 27.7; **all noise +25 % 0.0460 / 26.0 (fails the 0.04 gate; c06's n 1.6 gives 0.0407, also just over)**; offset x3 0.0395 / 26.8; unit mismatch 3 % 0.0370 / 27.2; capacitor slope 1.0/V 0.0323 / 27.7; line gain error 1 % 0.0321 / 27.6; C_h -20 % 0.0351 / 27.4; 27 C 0.0277 / 28.5. n = 1.5 passes +25 % noise (0.0379, 27.2 dB) at 37.7k typ (n = 1.6 fails it, 0.0424): still +48 % over c06 and +48 % over the bar at typical.

## Digital half, how it was built and checked
- Generator: `dig.py` builds each column netlist explicitly (AOI22, FA, HA, INV, DFF) and checks it bit-exactly against the signed sum on random and extreme weights and inputs (N = 16, 64, 128, 256; 1, 2, 3 digital bits; 192 vectors each; pipeline treated as transparent, so register alignment between stages is checked structurally, not by cycle simulation). Tree: Dadda 3:2, registers every `lv` levels; final ripple cut into `seg` bits with registers. The sign-bit and one's-complement corrections are static per-column constants, not logic.
- Timing: own NLDM STA from the ASAP7 RVT/LVT TT liberty (worst rise/fall and `when`, FA SN reached through the loaded CON, setup from `setup_rising` rise/fall constraints), clock period = (clk-to-q + logic + setup) x 1.15 + 10 ps. No synthesis delay is quoted as a clock. Wires from placement: position = mean of inputs along the column at 2.16 um per row; 0.2 fF/um; nets over 20 um repeatered at 0.5 ps/um. Computed mean net 11 um, p95 56 um, max 183 um; max period 486 ps (128-row tree, RVT, 2 levels per register). Flat wires: 2 fF per net gives 423 ps, 5 fF per net 675 ps.
- Issue interval at typ: max(row phase 160 ps, 8 t_bit/8, digital 486/3 copies) = 162 ps; the digital trees set it, not the converter. This is the limit on A: 809 against 822.
- Area rule: 0.70 utilisation, clock tree etc. factor 1.05, cells from the liberty; broadcast repeaters and row registers added (0.11 um2 per cell), one 17-bit registered adder per column and copy to merge the two 128-row sums (one FA and three flops per bit). 4.41 um2 cells per row per copy, 3 copies.
- Energy: per cell simulated energies (digital/energy.json: FA 0.865 fJ per input change, DFF 1.21/2.34 fJ) x measured zero-delay activity (inputs like the network's codes, weight histogram measured: |m| = 0..7 with probabilities 0.14, 0.26, 0.21, 0.16, 0.10, 0.06, 0.03, 0.03, so d = 1 in 23 % of cells; taken from calibration batches of this one network) x glitch 1.5, clock tree 1.35, wire energy 0.2 fF/um, AOI22 0.35 fJ/toggle [assumed], plus 144 pJ of broadcast wire per MVM. The digital half is 74 % of the energy: the flops (8.2 per row) dominate.

## What was tested and what could not be
- Comparator at this C_int (800 fF, 533 fins, ngspice BSIM-CMG): decision 77 / 140 / 53 ps at TT / SS(-40) / FF against compare7's 75.6 / 140 / 52 assumed. One 1000 fF run was lost to a 250 s timeout. [sim]
- Not tested: the row driver and analog row phase (assumed 16 FO4 + 30 ps as in c06), the 0.7 V digital supply droop with 2 nJ per 160 ps, clock skew beyond the 10 ps and 1.15, the 6-bit level bus shared by analog and digital, routing of the 12 broadcast wires per row at 256 columns, SS/FF timing of the digital half (SS liberty run since, see above), comparator noise at 0.7 V (formula), and layout of everything.
- Bits: 7-bit conversion was tried because the analog range is smaller; the allowance did not grow.

## Choices made after seeing results (so that they can be re-examined)
1. First pass used a flat 5 fF per net (stated a priori in the file header); after seeing it slow I used 2 fF for the first table (40k to 52k), then replaced both by the placement model (11 um mean nets) which lands between (2 fF flat: 41.2k, 5 fF flat: 32.4k at n 1.7 typ). Sensitivity: +-: B 32.4k to 41.2k across the wire models; the placement model is 40.4k.
2. n is the largest passing grid value. The grids are not the same: nd 1 has 0.1 steps, compare7's c06 grid skips 1.7. In my run c06 at 1.7 gives D 0.0333, missing the 0.033 margin by 0.0003, which is inside the draw-to-draw scatter; c06 at 1.7 would be 28.5k. Read the gain as +42 % (both at 1.7) to +68 % (both at 1.5), +54 % both at 1.6 (39.1k against 25.4k). n is also picked on the evaluation sequences, one network seed, as for every tile here.
3. The common-margin point n 1.7 was the target; n 1.5 was added after the +25 % noise stress failed at 1.7 and 1.6. Threshold flavour: RVT is the base (same as the bar); LVT (44.0k / 33.9k / 49.2k) is a sensitivity.
4. Configurations tried: 35 calibration runs over four families (c06, nd 1 at 8 and 7 bits, nd 2) plus 16 stress runs, all 192 x 4 (29 of the 35 in `cal.json`; the first nd 1 grid, 1.6 to 3.6, was overwritten by the finer one: 1.6 gave 0.0279, 2.0 gave 0.0491), 54 digital options x 2 flavours x 3 wire models, two generations of the generator. Digital copies and tree length (64/128/256 rows) are chosen by the sizing optimum (best B), not fixed a priori; 128 rows won.
5. Fixed-corner numbers are reported next to the compare7 rule's resized ones because a chip cannot be resized; the compare7 rule was kept for comparability.
6. The STA was corrected after the first run (CON to SN arc added, setup from the fall constraint added): the first table was optimistic; only the corrected table is above.

## Sensitivities worth a look before building (each is one line of work)
- Digital area utilisation (0.70) and the 1.15 + 10 ps margin set the digital half; a real synthesis and place would change it.
- The comparator is not where the risk is; the row driver is unsimulated in c06 too.
- More copies of the trees would lift A above 822 but B falls (the digital half is 66 % of the area).
- A second digital bit does not pay; the 8-bit converter is the right choice at this n.

Files: `consistent.py` / `consistent.json` (primary), `slow5.py`, `slow_sta.py`, `cal.json` (accuracy runs), `audit.py` (checks this record against the files), `dig.py` (generator, STA, activity), `opts.json` (digital option table), `msb.py` (sizing), `final.py` (tables, `compare_msb.json`), `fixed.py`, `split.py`, `stress.py` (`stress.json`), `pair_msb.py` (made by `mk_pair.py`).
