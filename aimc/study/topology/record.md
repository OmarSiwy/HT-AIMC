# n01_ascpa: topology of the weak spots (study/topology, 2026-12-01)

Scope: what is inside each block of n01. Fixed and not touched: 16 rows x 4 columns, charge summed on a line, passive transfer to a sampled converter, floor.py's pass mapping,
n_il <= 8, 8-bit output. Nothing is laid out. Corners: tt/27/1.8, ss/-40/1.62, ss/125/1.62, fs/125/1.62 (numbers below are in this order when four are given).
Baseline: charge_pipe NR 16, size x1, per-tile calibrated LSB (floor.py as it is), read from two scratch copies (09:11 and 10:17; geom.py 5ad69e0e, results/sim/raw.json 00c30a88,
results/digital.json fb126c1d, params.json 5881aaa1 / fb715ee3 with the n01 entries of the four corners identical in both and at 11:07, results/area2_lsb1.json 81496f4d, area2.py e1e3067d).
charge_pipe went on after that (fixed LSB of 4 units, NR 32, sizes x2, energy recount): its newer designs are not the baseline here; see "Least sure".

## 1. Ranking: gain of A and B if each spot were halved (rank.py, results/rank.md; base_sim, inclusive area 139,320 um2 per tile)
| weak spot, halved | A tt | A ss/125 | B tt | B ss/125 | B ss/-40 |
|---|---|---|---|---|---|
| passes (4 -> 2) | x2.00 | x2.00 | x2.00 | x2.00 | x2.00 |
| whole transfer cycle (then the converter binds) | x1.60 | x1.61 | x1.60 | x1.61 | x1.21 |
| conversion time (spent on converters: n_il 8 -> 4) | x1.00 | x1.00 | x1.32 | x1.32 | x1.32 |
| converter area, per converter | x1.00 | x1.00 | x1.23 | x1.23 | x1.23 |
| settling of line and sampling capacitor | x1.21 | x1.20 | x1.21 | x1.20 | x1.15 |
| non-overlap gaps (ASSUMED 2 x 2 FO4) | x1.18 | x1.17 | x1.18 | x1.17 | x1.17 |
| cell area | x1.00 | x1.00 | x1.17 | x1.17 | x1.17 |
| reset | x1.12 | x1.12 | x1.12 | x1.12 | x1.08 |
| recombination / row path (ASSUMED 2 FO4) / converter registers | 1.00 / 1.08 / 1.00 | 1.00 / 1.08 / 1.00 | 1.09 / 1.08 / 1.06 | same | 1.09 / 1.10 / 1.06 |
Area shares: converters 35.9 % + their registers 10.5 %, cells 28.4 %, recombination 16.7 % (5 copies), rows 3.3 %, switches 0.9 %. Cycle at ss/125: reset 310 + settle 473 + row 210 + gaps 420 = 1414 ps.
Converter noise and offset give no gain by themselves; they are what blocks 4 -> 2 passes. Top two spots: (1) passes, (2) the transfer cycle. Both were simulated; 3 to 5 are arithmetic only.

## 2. Why two passes fail, and what they would need (diag.py, results/diag_*.json, 48 sequences, one tile seed; then finalcheck 192 x 4)
- 'off' with an ideal tile has 29.6 dB in the worst layer: the 8-bit output on the mapping's own range leaves 3.5 dB above the 26.1 gate. Reported parameters: 23.7 / 23.3 / - / 22.6.
- Knock-outs at fs/125: converter noise off 24.1, offset off 24.3, both off 26.9, both off and no gain drift 27.5 (ceiling: capacitor mismatch 0.69 % and the rest). Injection, kT/C, input bow: no effect.
- Needed for about 27 dB: sigma_adc <= 0.09 and sigma_os <= 0.03 (LSB of 4 units) and alpha_drift near 0, against 0.19 to 0.24, 0.19 to 0.21 and -0.1 to -0.8 % reported. In volts at 1.62 V: 0.30 mV total conversion error, 0.10 mV offset.
- The comparator is not the binding term. The CDAC's static error is 0.168 of its own LSB (128 plates of 1 um2, card k_c 0.0296, charge_pipe's formula). 'off' runs at a typical LSB of 3.0 units
  (results/ylsb.json; 'split' 1.7), so it is 0.126 LSB of 4 units, above the 0.09 budget by itself. charge_pipe had written it at an LSB of 1 unit (0.042), which the range the floor uses contradicts.
- Tried at 192 x 4 (params.py best_off*, all 'off', all four corners): comparator c1b (4x pair, 0.15 to 0.23 mV), 7-bit trim rerun in the background, gain calibrated (ASSUMED 0), 24 um switch: 25.00 to 25.13 dB FAIL.
  The same with 4x the CDAC plate area: 25.50 to 25.65 FAIL. The same with the switch injection also calibrated (ASSUMED): 26.17 / 26.20 / 26.09 / 26.11, one corner FAIL, none with margin, tile area +85 %, B +3 to +8 % over the baseline (timing G).
- **Conclusion: inside the blocks, two passes of the fixed 'off' mapping cannot be made to pass with margin.** The fix is a change of the pin format (section 8), not of a block.

## 3. Candidates. Status of each source: R read (file), A abstract or search result only, M from memory and not checked
Spot 1, converter front end (noise, offset, speed at cold). Card: nfet_01v8_lvt L 0.15 at gm/Id 10 has gm 308 S/m, fT 42 GHz with overlap (flow.py lut, tt/27; 190 S/m at ss/125); at gm/Id 20 gm is 45 S/m (6.8x less).
- StrongARM latch, present (Razavi, SSC Mag. 7(2) 2015, doi 10.1109/MSSC.2015.2418155, M). Three devices stacked: works at 1.62 V; at ss/-40 the pair needs V_GS 0.88 V for gm/Id 10 (lut) of the 0.97 V common mode, the tail is a switch.
  Regeneration tau 19 ps at tt = 0.20 fT; 89 to 133 ps at ss/-40 = 0.03 to 0.04 fT: the cold latch is starved of gate drive, not of fT. Simulated below. **Kept: it is the best of what was tried.**
- Double tail (Schinkel et al., ISSCC 2007, doi 10.1109/ISSCC.2007.373420, Fig. 2, M). Two stacks of two: more headroom. Simulated (c2, one sizing): noise 0.38 to 0.58 mV (no better), 0.5 mV decision 735 ps at ss/-40 (1.8x slower),
  second stage and PMOS latch carry 34 to 80 % of the noise, offset drift 22 to 44 % of sigma. Card: pfet R_on W is 5.1 kohm um at ss/-40/1.62 against 0.64 for the lvt nfet. Dropped: slower and noisier at the binding corner.
- Dynamic bias (Bindra et al., JSSC 53(7) 2018, doi 10.1109/JSSC.2018.2820147, R: accepted version, Fig. 7 and text): 0.40 mV measured, 30 fJ (post-layout simulation), 65 nm, 1.2 V, 2.5x less energy than its reference at equal noise;
  the pair is kept in weak inversion and "a higher CLK-Q delay is observed for small differential inputs" (absolute delay not measured). Card arithmetic: gm/Id 20 costs 6.8x gm per width, so 6.8x the integration time
  (23 -> 156 ps per decision, +1.1 ns per 8-bit conversion at tt, +23 %) or 6.8x the input capacitance. Dropped on speed, not simulated.
- Floating inverter amplifier (Tang et al., VLSI 2019 C13-3, R: Fig. 5, 7; JSSC 55(4) 2020, doi 10.1109/JSSC.2019.2960485, A): 46 uV, 1 pJ, 180 nm, 1.2 V; its simulated CLK-Q delay axis is tens of ns. Dropped: 100x too slow.
- Majority voting on the last decisions (Harpe et al., JSSC 48(12) 2013, doi 10.1109/JSSC.2013.2278471, A): every vote is one more decision cycle of 164 to 416 ps plus logic; five votes on two bits double the conversion, n_il would be 16. Dropped.
- Own: the same latch resized. c1: pair and tail 20 um, latch 8, 30 fF added on the integration nodes; c1b: 32 um, 120 fF. Simulated.
Spot 2, transfer. Card R_on W of the lvt nfet at gate VDD, ss/-40/1.62: 637 ohm um at 0 V, 1088 at 0.36 V, 2047 at 0.56 V, 8169 at 0.73 V; the best pfet (lvt) has 18 kohm um at 1.0 V and 62 at 0.81 V: lines must stay under about 0.6 V.
- Top-plate sampling through an NMOS with a half-size dummy, line reset to ground, present (as in Liu et al., JSSC 45(4) 2010, doi 10.1109/JSSC.2010.2042254, M). Simulated. **Kept.**
- Bootstrapped switch (Abo and Gray, JSSC 34(5) 1999, doi 10.1109/4.760369, M): R_on at the 0.25 level falls 27 to 41 % (card curve), worth about 30 to 105 ps of 838 to 1414 (scaled from the 24 um run); 64 switches per tile each with a boost capacitor
  of >= 5 gate capacitances (86 fF) and five devices, about +3 % tile area. Dropped by arithmetic; it is only needed if a line must exceed 0.6 V.
- Bottom-plate sampling (Lee and Meyer, JSSC 20(6) 1985, doi 10.1109/JSSC.1985.1052449, M): signal-independent injection, but a second series switch at the comparator node (0.97 V), where the card gives 14 Mohm um (nfet) and
  0.56 Mohm um (pfet) at ss/-40. And in 'split' the static injection cancels between the + and - passes already (knock-out: no effect). Dropped by arithmetic.
- Own: complementary drive. Both arms of a cell fire, +w up on one line and down on the other, lines rest at 0.2 VDD, one equalising device per pair (bipolar plate drive as in Valavi et al., JSSC 54(6) 2019,
  doi 10.1109/JSSC.2019.2899730, and Jiang et al., JSSC 55(7) 2020, doi 10.1109/JSSC.2020.2992886, both A, the cell mechanism M). Uses the arm that is dead load today: signal x2.02 on the same capacitors. Simulated.
- Own, sizing: 24 um switch; 64-unit CDAC / sampling capacitor; the cell's gate that drives the plate drivers at fanout 4 instead of 10. Simulated.
Spots 3 to 5, arithmetic only. Conversion time: one comparator per bit (Jiang et al., CICC 2010, IEEE 5617411, A) or two alternating (Kull et al., JSSC 48(12) 2013, doi 10.1109/JSSC.2013.2279571, M) remove the comparator reset and the
ASSUMED 3 FO4 of logic per bit (30 % of the channel time at ss/-40) at the price of an offset trim per comparator (6 latches each, as large as the saving). Cell: the line on the MIM bottom plate and the twelve driven groups on top
plates (0.84 um instead of 1.2 um spacing) gives 475 instead of 537 um2 (-12 %, params.py arm_flip; B +3 %), and the line then faces the cell logic without the driven plates as a shield: not worth it.

## 4. Benches (same deck for old and new) and what they gave
cmp.py: charge_pipe's comparator bench (common mode 0.6 VDD, 2 fF / 6 fF node wiring ASSUMED there, 30 ps edges), plus noise, offset and energy. hop.py: charge_pipe's line (drivers, wire R and C from the card, reset and other
switches as junction load, switch with dummy, opening edge), differential where needed. cyc.py: the same line with real gates on every control edge.
- **Noise is simulated as a linear time-varying analysis of the transistor deck** (impulse sensitivity, Kim et al., TCAS-I 56(8) 2009, doi 10.1109/TCSI.2009.2028449, A): 36 charge impulses across each device of a balanced comparator,
  response at the decision referred to a 20 uV input, weighted by 2 kT gamma max(gm, gds)(t) saved from the same run, gamma from card.gamma, plus kT C of the released nodes. Not ngspice transient noise (it has none for devices), not .noise.
  Check on the known case (present comparator, prim.comparator_noise with charge_pipe's inputs): 552 uV simulated against 691 at tt (0.80), 351 / 609 at ss/-40 (0.58), 504 / 796 at 125 C (0.63); c1 322 / 323 at tt.
  The pair is 74 to 85 % of it, the latch nfets 7 to 13 %, kT/C of the output nodes 7 to 11 %. Balanced copy: 1e-11 V; a 50 uV gate shift reads 0.999. Silicon anchor of the method's source: 0.73 mV rms in 90 nm (same abstract).
- Transfer noise: .noise on the linearised deck with the switch closed and the line held at its settled level, integrated to 1 THz: 97.5 / 86.4 / 116.6 / 116.6 uV per line, 0.88 to 0.91 of sqrt(kT/C) (110.7 / 97.6 / 127.5).
| comparator | noise uV | 0.5 mV decision ps | 10 uV decision ps | energy fJ | offset sigma mV | input C fF |
|---|---|---|---|---|---|---|
| c0 present 8/8/4/4 | 552 / 351 / 504 / 499 | 164 / 416 / 294 / 245 | 240 / 937 / 439 / 349 | 317 / 242 / 281 / 287 | 7.5 / 7.1 / 7.1 / 7.1 | 11.4 |
| c1 same, 2.5x | 322 / 208 / 294 / 291 | 141 / 274 / 261 / 227 | 202 / 681 / 383 / 310 | 827 / 650 / 724 / 726 | 4.7 / 4.5 / 4.5 / 4.5 | 28.6 |
| c1b same, 4x | 234 / 148 / 210 / 205 | 151 / 239 / 292 / 271 | 208 / 557 / 406 / 349 | 1737 / 1386 / 1495 / 1491 | 3.7 / 3.5 / 3.6 / 3.5 | 45.7 |
| c2 double tail | 578 / 522 / 458 / 380 | 197 / 735 / 335 / 235 | 268 / 1278 / 464 / 320 | 826 / 630 / 744 / 809 | 8.2 / 9.1 / 6.3 / 5.6 | 28.6 |
- c0's decision and reset times equal charge_pipe's to 1 ps at all four corners. Offset = simulated sensitivity of every pair x card mismatch (prim.avt_at); the latch nfets add 4 to 10 % to the pair's 6.8 mV.
  Drift of the offset, same method: supply 1.8 -> 1.62 V 7.2 %, 1.8 -> 1.98 V 5.8 %, temperature 27 -> -40 C 1.3 %, 27 -> 125 C 3.0 %, ss -40 -> 125 C 3.4 % of sigma. charge_pipe's ASSUMED 10 % is on the safe side of these.
- hop.py on the present line equals charge_pipe: unit 0.943 / 0.846 / 0.845 / 0.843 mV (theirs within 0.2 %), settling at 0.25 of full scale 289 / 387 / 473 / 442 ps (theirs 290 / 390 / 475 / 445), static reset 124 / 123 / 229 / 234.
- New facts on the present transfer: reset with the cell drivers returning at the same time takes 175 / 177 / 310 / 313 ps, not 124 to 234 (their bench discharges a line whose plates do not move).
  At the 'off' level (0.42) settling is 366 / 491 / 678 / 679 ps. 24 um switch: 240 / 352 / 357 / 305. 64-unit capacitor, 12 um switch: 214 / 333 / 334 / 279, unit +3 %, sampled noise 137 / 121 / 161 / 161 uV.
- Complementary drive: unit 1.89 / 1.69 / 1.69 / 1.69 mV (x2.02). With a 12 um switch it is slower (371 / 567 / 744 / 761 at 0.25: the high line sits at 0.68 to 0.76 V); with 24 um it equals the present one (267 / 407 / 468 / 451).
  One 160 um equalising device per pair resets in 170 / 256 / 289 / 260 ps (half the reset gate of today). Faster nowhere at 128 units, and its opening step is nonlinear at the top level (0.1 to 0.8 mV with the 64-unit capacitor); its reset gate energy is 30 % lower.
- **The ASSUMED gate counts of the cycle, replaced by simulation (cyc.py, cycsum.py):** NAND in the cell at fanout 10 on the largest driver (present), two-stage chains on reset and switch gates, dummy one gate later than the switch.
  Gaps needed between source edges: 16 to 61 ps and 9 to 37 ps (ASSUMED: 125 to 215 ps each). Evaluate edge to sample 385 / 528 / 660 / 581 ps (ASSUMED row + settle: 414 / 602 / 683 / 577).
  Return edge to line reset, less the reset chain's latency: 339 / 545 / 628 / 399 ps (their reset: 124 / 123 / 229 / 234), and only if reset-on is launched 200 to 300 ps after the return, else the line is emptied and refilled.
  Period with one gap setting for the four corners: **822 / 1171 / 1385 / 1079 ps, against 778 / 1147 / 1324 / 1073 reported (+6 / +2 / +5 / +1 %)**. The reported cycle stands; its parts do not (reset 1.7 to 4.4x longer, gaps 3 to 10x shorter).
  The gate in the cell is the largest single term: at fanout 4 the period is 678 / 912 / 1076 / 908 ps (-16 to -22 %).

## 5. Floor (finalcheck.py, 192 sequences x 4 draws, gate D 0.04 at t 2.353, clip 0.016, every layer and draw >= 26.1 dB) and A, B, TOPS/W (table.py, results/table.md)
Timing F = charge_pipe's formula with its ASSUMED gate counts; G = the real-gate cycle. Area: charge_pipe's inclusive items with the changed blocks recomputed (converter = larger of logic and CDAC plates, n_il, recombination copies M).
TOPS/W "view" is floor.py's (fixed E_ADC of the view); "sim" replaces E_ADC by 8 simulated comparator decisions. Neither has CDAC, SAR logic or recombination energy, so they compare rows of this table only.
| design, 'split' 4 passes | timing | n_il / M | area um2 | t_iss ps | A TOPS | B TOPS/100 mm2 | worst layer dB | TOPS/W view | TOPS/W sim |
|---|---|---|---|---|---|---|---|---|---|
| reported baseline (charge_pipe's stored runs) | reported | 8 / 5 | 139,320 | 778 / 1147 / 1324 / 1073 | 42.1 / 28.6 / 24.8 / 30.6 | 29.5 / 20.0 / 17.4 / 21.4 | 30.8 / 30.8 / 29.5 / 29.5 | 1.33 / 1.64 / 1.64 / 1.64 | 1.39 / 1.76 / 1.65 / 1.63 |
| baseline, these benches (base_sim) | F | 8 / 5 | 139,320 | 838 / 1208 / 1414 / 1160 | 39.1 / 27.1 / 23.2 / 28.2 | 27.4 / 19.0 / 16.2 / 19.8 | 31.4 / 31.5 / 31.0 / 30.9 | 1.32 / 1.63 / 1.63 / 1.63 | 1.38 / 1.75 / 1.64 / 1.62 |
| **baseline, these benches** | **G** | 8 / 5 | 139,320 | 822 / 1171 / 1385 / 1079 | **39.9 / 28.0 / 23.7 / 30.4** | **28.0 / 19.6 / 16.6 / 21.3** | same | same | same |
| + cell gate at fanout 4 | G | 8 / 6 | 144,135 | 678 / 1018 / 1076 / 908 | 48.3 / 32.2 / 30.5 / 36.1 | 32.7 / 21.8 / 20.6 / 24.4 | base_sim's | same | same |
| 64-unit CDAC (s64) | G | 7 / 5 | 114,319 | 805 / 1180 / 1328 / 927 | 40.7 / 27.8 / 24.7 / 35.3 | 34.8 / 23.7 / 21.1 / 30.2 | 31.0 / 31.4 / 30.8 / 30.7 | same | 1.39 / 1.75 / 1.64 / 1.63 |
| **NEW: 64-unit CDAC + fanout 4, comparator unchanged** | **G** | 8 / 6 | 125,210 | 657 / 1017 / 1002 / 778 | **49.8 / 32.2 / 32.7 / 42.1** | **38.9 / 25.1 / 25.5 / 32.9** | s64's | 1.32 / 1.63 / 1.63 / 1.63 | 1.39 / 1.75 / 1.64 / 1.63 |
| the same with comparator c1 | G | 8 / 6 | 126,738 | 657 / 928 / 1002 / 778 | 49.8 / 35.3 / 32.7 / 42.1 | 38.4 / 27.2 / 25.2 / 32.5 | 31.6 / 31.5 / 31.5 / 31.3 | same | 0.81 / 1.02 / 0.95 / 0.95 |
| complementary drive + 64 units + c1 (d2s64c1) | F | 7 / 5 | 115,878 | 751 / 1236 / 1259 / 965 | 43.7 / 26.5 / 26.0 / 34.0 | 36.8 / 22.3 / 21.9 / 28.6 | 31.5 / 31.2 / 31.4 / 31.2 | 1.21 / 1.50 / 1.50 / 1.50 | 0.77 / 0.97 / 0.90 / 0.90 |
| two passes 'off', 4x CDAC, c1b, calibrations (best_off4c) | F | 8 / 5 | 257,719 | 819 / 1196 / 1380 / 1132 | 80.1 / 54.8 / 47.5 / 57.9 | 30.3 / 20.8 / 18.0 / 21.9 | 26.17 / 26.20 / 26.09 / 26.11 | 1.43 / 1.76 / 1.76 / 1.76 | 0.72 / 0.89 / 0.85 / 0.85 |
Every 'split' row passes all three accuracy rows at all four corners (D 0.008 to 0.015). 'off' fails in every set: 22.9 to 24.9 dB (screens, 48 x 1) and the three best_off sets above.
The rows "+ fanout 4" and "NEW" reuse the floor runs of the set with the same analog parameters (the gate in the cell changes timing only); w24 and d2 (128-unit) were derived but not run through the floor.
- **NEW against the baseline measured the same way (G): A +25 / +15 / +38 / +38 %, B +39 / +28 / +54 / +54 %, TOPS/W unchanged (view) or +1 % (sim).** Against the reported baseline: A +18 / +13 / +32 / +38 %, B +32 / +26 / +47 / +54 %.
- Shares. Fanout 4: A +21 / +15 / +29 / +19 %, B +17 / +11 / +24 / +15 % (one more recombination copy, +4,815 um2; NAND devices 2.5x on the largest groups, about +15 um2 of logic per cell under the plates, heavier MSB input lines,
  e_dac about +5 %, not in the table). 64-unit CDAC: area -18,925 um2 (the converter becomes logic-limited, 863 against 1,360 um2), B +19 / +15 / +24 / +35 % and A +3 / 0 / +7 / +17 % on top of fanout 4;
  cost: CDAC static error 0.17 -> 0.24 of its LSB, sampled noise x1.4, static injection x2 (cancels in 'split'), a half-unit LSB to build. Comparator c1: A and B +10 % and +8 % at ss/-40 only (the converter binds there), TOPS/W (sim) -42 %:
  inside the 10 % band, so TOPS/W decides and c1 is not taken. 24 um switch: superseded by the smaller capacitor. Complementary drive: no A or B gain (slower at ss/-40), e_dac +66 %, e_hop -30 %.
- Against the digital bar as the brief gives it (B 40.7 to 41.6 tt, 17.8 to 18.6 ss/-40; A 102.4 / 44.8): NEW has B 38.9 (4 to 7 % under, inside the band) and 25.1 (+35 %), A 49.8 and 32.2 (about half and 0.72).

## 6. What holds without a layout
| gain or number | without layout | depends on |
|---|---|---|
| noise, offset and drift of the comparators | schematic with 2 / 6 fF wiring ASSUMED | kickback, supply and substrate noise, real node wiring; flicker is not in it (the card has no flicker corner for the lvt nfet) |
| 64-unit CDAC: area | yes if the converter logic sits under its plates (charge_pipe's stacking) | if it cannot, the saving is the plates only (578 um2 per converter instead of 497) and still holds |
| 64-unit CDAC: speed, unit | card met4 R and C on a square-cell pitch | extracted line C (unit and noise scale with it), coupling into the floating line |
| fanout-4 gate: -17 to -22 % period | schematic; the row line is one fanout-4 buffer, no wire | row-line RC over four cells, the cell's internal routing, room for the larger gates under the plates |
| cycle confirmed within 6 % of reported | yes for the four corners, no margin for local mismatch between the three control paths | clock distribution, mismatch of unlike paths (needs Monte Carlo) |
| complementary drive x2.02 | card junction and wire C | supply bounce: 0.17 of a line rests at VDD and differs between the two lines by 0.05 of full scale on average (results/line_stats2.json) |
| two-pass verdict | yes: it rests on the card's MIM matching and the floor | a MIM that matches 3x better than the card (extrapolated from 4 um2 to 1 um2) would reopen it |

## 7. Verdict
- Adopt: (a) the cell's driver gate at fanout 4 (largest A gain; risk: the row lines and the logic under the plates were not laid out, and the gain is logic delay, which a real clock tree can eat);
  (b) the 64-unit CDAC (largest B gain; risk: converter linearity now leans on 64 plates of 1 um2 whose matching the card extrapolates, and the half-unit LSB). Both are sizing. No block gets a new topology.
- Keep: StrongARM comparator at its present size (best of three topologies simulated; resizing buys the cold corner only and costs 42 % of TOPS/W), NMOS top-plate sampling with dummy, reset to ground.
- Do not adopt: double tail, dynamic bias, floating inverter, voting, bootstrapping, bottom-plate sampling (section 3); the complementary drive for this mapping; the 'off' mapping in any form; the flipped MIM cell.
- Would change my mind: a measured comparator noise above 2x the simulated one (then the complementary drive, which halves every converter error at no area, becomes the cheapest fix); an extracted cell and row line
  (decides the fanout-4 gain); a Monte Carlo of the three control paths (decides whether the 16 to 61 ps gaps are usable or the ASSUMED 2 FO4 are needed as margin; the periods above assume the former at one setting for all corners).

## 8. For the user: high-level changes that would fix what the blocks cannot (NOT built; nothing in arch/, lib/ or floor.py was touched)
- **Signed pin digits.** Format A pins are unsigned, so a signed 6-bit word costs 'split' four passes (positive and negative parts apart) or 'off' two passes with an offset that eats the output range. If the row also carries the sign of x
  and the cell fires the arm chosen by sign(x) XOR sign(w) (one XOR per cell, the present unipolar drive and line levels), a word is two passes of sign-magnitude digits with weights 1 and 16/15, and 8-bit words are also two.
  Estimate, outside the floor (signed2.py: closed form of one conversion, checked against floor.py on 'off' and 'split' with the same two parameters: 29.6 / 32.3 dB without noise against the floor's 29.6 / 32.3; 24.2 / 31.0 with the reported
  noise and offset against 24.1 / 31.0): signed two-pass 34.0 dB without noise, **30.2 dB with the reported noise and offset** (offsets no longer cancel), 32.2 with the offset calibrated to 0.03, 27.6 at 0.5 LSB noise (where 'split' fails at 25.0).
  That is A x2 and B about x2 on any row of section 5 (NEW: A about 100 / 64 / 65 / 84, B about 77 / 50 / 50 / 65), at an accuracy equal to today's four passes. It needs a pin-format change, a mapping in floor.py and a view: yours to decide.
- **Rows per line.** The margin found here (simulated noise 0.58 to 0.80 of the calculated one; the complementary drive's x2 signal) is what charge_pipe's best equal-area points lack (its record: NR 64 fails by 0.3 dB, NR 32 at 1.25x noise). Not run here: NR is fixed for this study.
- **A power row.** The comparator choice above was decided by TOPS/W inside the band; no row limits power.

## 9. Not tried, failures, choices made after seeing results, slips
- Not tried: the SAR loop at transistor level (CDAC steps, reference, the ASSUMED 3 FO4 of logic per bit), loop-unrolled or alternating comparators, bootstrapped and bottom-plate switches, dynamic-bias and floating-inverter comparators
  (arithmetic only), Monte Carlo of offset and of path mismatch, a brute-force transient-noise check of the noise method, a second sizing of the double tail, launching the return edge before the sample edge (the return path's latency is
  inside the reset time above), driver widths other than charge_pipe's, the 56 other corners (n_il rule on 4), NR other than 16, charge_pipe's fixed-LSB rule, any layout.
- Failures kept: results/superseded (first knock-out list cut by the shell at ';'); cmp.py first transient point did not converge with abstol 1e-15 and chgtol 1e-18, then intermittently (c1 at tt): the runner now steps through
  four tolerance sets, results equal to 4 digits where two converged; hop.py: meas par() not available in .control, .noise refused by the KLU solver (classic solver for that deck), an operating point at ss/-40 found only by
  ngspice's transient fallback (rejected, the line is now held at its settled level with nodesets); cyc.py first sizing below the kit's minimum width.
- Chosen after results: the 64-unit capacitor and the fanout-4 gate (both added after the first table showed no topology gave A); c1 dropped after its TOPS/W; the INL scaling with the floor's LSB (after reading the range statistics);
  best_off4 and best_off4c added after best_off failed; reset-on delay sweep added after the first cycle run showed the line going negative; the design level 0.42 for 'off' timing; "fixed gaps" as the period quoted.
- Slips: for about five minutes two copies of run_floor.py ran (six processes; the second was stopped by PID); ylsb.py and three table lookups ran beside three floor processes. Two web downloads (open PDFs) and seven searches,
  paper titles only. No agent started. Nothing written outside study/topology and my scratch; study/phase1/work had 138 files before my first run and 139 at the end, the new one being c04_lora_border (10:47), not a view I ran.

## 10. Least sure of
- The noise method: card gamma (kit model, not silicon), max(gm, gds) for devices in triode, no flicker, no supply noise; one check against a formula, none against silicon in this kit.
- The baseline moves: charge_pipe's newest A design (NR 16, sizes x2, fixed LSB, 53.5 / 32.5 / 32.6 TOPS, 145,400 um2) doubles the plate drivers behind the same gate and times them with an ideal gate edge; the real-gate bench
  says that gate is the bottleneck, so that gain is not confirmed here, and my "NEW" is not measured against it.
- Areas are charge_pipe's model with my deltas; TOPS/W is the view's. The CDAC static error as rms-equivalent noise at a typical LSB is my reading of a term the view does not have.

## 11. Commands (inside `nix develop`, in this directory) and files
python3 ylsb.py; line_stats2.py; diag.py OUT 48 CORNER name=k:v+k:v ...; cmp.py [c0 c1 c1b c2] [corner ...]; hop.py; HOP_CDAC=64 hop.py; cyc.py; HOP_CDAC=64 cyc.py; params.py; cycsum.py; rank.py; run_floor.py (results/commands.txt);
signed2.py; table.py. Simulator: ngspice-45, single-section include (flow.section_text), one thread, at most 3 at a time; decks and logs of all 80 runs: results/raw/ngspice_decks_logs.tar.gz.
sha256 of every file: results/sha256.txt (its own hash is in the report). Sources of every parameter: params.py (docstring and SETS), results/params_table.md.
