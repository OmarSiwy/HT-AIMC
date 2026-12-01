# Current-domain family, phase 2 record (a01 a02 a03 a04 a06 a07 a09 n02 n05 n06)

Read with `derive.py` (card in, parameters out; self-check runs with no arguments), `params.json` (60 corners per view), `sim.py`/`sim_data.json` (this kit's own decks),
`table.py`, `results/`. Every number is from a command in section 9. ASSUMED items are in derive.py's `ASSUMED` and repeated in section 7.

## 1. Kit feasibility (looked, not recalled). Every view needs a device the kit lacks, except a09
- Search: `sky130A.tech` (magic), `setup.tcl` (netgen), `sky130.lvs` (klayout): 0 matches for reram|rram|memrist|mram|mtj with comments stripped. All `*.spice` under
  `libs.tech/ngspice`, `libs.tech/combined`, `libs.ref/sky130_fd_pr/spice`: 0. (Only false hits: base64 image data in `xschem/sky130_tests/*.sch`, one RERAM git link in `top.sch`, one magic-tech comment.)
  So RRAM/PCM (a01 a02 a03 a06 n02 n05 n06) and MTJ (a07) are absent from sky130A.
- SONOS (a04): layout and LVS types exist (`sky130A.tech:5966`, 28/13 matches in tech/LVS), and models in `libs.tech/ngspice/sonos_*` in 3 fixed W/L bins and two fixed states (programmed,
  erased), no weight level in between. `all.spice` includes only `sonos_*/begin_of_life/mm.spice` (two mismatch `.param` lines), so no `sky130.lib.spice` section models the device. Erase/program voltages: not in the kit files read. Analog multi-level: not derivable.
- Realisation used for everything that survives (a change from the view's assumption, as the brief allows): weight magnitude in SRAM bits; 7 equal-size (same L, W) NMOS legs per polarity with a static
  gate, triode (transistor as resistor), rows pulled down from 0.4 V: a01 a02 a03 a06 n02 n05 n06. a04: 7 weak-inversion current sources. a09 is the view's own device (2T gain cell, native).
  Each leg is gated by weight bit AND sign (14 legs per weight). An earlier version steered legs with series switches: wrong, removed (section 8).
- a07 (MTJ): out as a CMOS realisation, with a measured test (section 8, ngspice string, sim.py `string`): delay of a 16-cell series string depends on WHERE its R_H cells are by 2 to 42 counts
  (for every sense capacitor from 10 to 800 fF, 3 corners), and counting needs < 0.5. No parameters are claimed for a07; params.json keeps the view's own linear formula, flagged `_out`.

## 2. Back of the envelope for t_iss (tt, 27 C, 1.8 V, from derive.py; every time a sum of simulated or card terms)
- t_bit (StrongARM, async SAR, 8 bit): 8 x 596 ps = 4.8 ns. Split: comparator decisions 1100 ps total of which the one metastability-bound decision is 382 ps, reset 225 ps or CDAC 272 ps, logic 187 ps (3 FO4).
- a01: 232 ps row DAC (4-bit settle + cell settling 81 ps) + 6.24 tau_bl (147 ps: TIA, OTA 0.8 mA) 0.9 ns + 4.8 ns = 5.9 ns. a02: 4 planes x (read/convert overlap) + 4 conversions: 77 ns
  (one shared ADC, t_conv 4.8 ns each). a03: 256 x 136 ps CCO periods = 35 ns. a04: 34 ns, a06: 23 ns, a09: 24 ns (bit-serial, 4 planes each with 8 x t_bit). n02: max(read, 4 x 4.8 ns) = 19 ns.
  n05: 4 x (0.23 + 0.92 ns) + 4.8 ns = 9.4 ns. n06: 5.9 ns + 10 x 569 ps fast pass + checksum, with a retry possible (the floor's t_iss includes it: 13 ns).
- The binding corner (ss, -40 C, 1.62 V) about doubles the conversion and comparator terms: 12 ns for a01, and 2 to 3 x slower for the bit-serial ones.

## 3. Results: 48-sequence D, 192-sequence verdict (4 draws, bars 0.04 gate and 0.05 floor), worst layer SNR (row 26 dB), t_iss, TOPS at 256 x 256, area, TOPS/mm2, TOPS/W

| view | corner | b | D (48 seq) | D 192x4 (se) | gate .04 / .05 | SNR_min | t_iss ns | pass | TOPS | mm2 | TOPS/mm2 | TOPS/W |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a01 | ff/125/1.98 | 6 | +0.045 | +0.046 (0.002) | FAIL / UNRESOLVED | 25.7 | 5.02 | 4 | 6.52 | 18.1 | 0.36 | 1.02 |
| a01 | ss/-40/1.62 | 6 | +0.044 | +0.053 (0.002) | FAIL / UNRESOLVED | 26.8 | 11.18 | 4 | 2.93 | 22.2 | 0.13 | 1.40 |
| a01 | tt/27/1.8 | 4 | +0.035 | - | - | 25.3 | 5.92 | 2 | 11.08 | 19.2 | 0.58 | 2.59 |
| a01 | tt/27/1.8 | 6 | +0.025 | +0.028 (0.001) | PASS / PASS | 26.6 | 5.92 | 4 | 5.54 | 19.2 | 0.29 | 1.30 |
| a01 | tt/27/1.8 | 8 | +0.040 | - | - | 23.9 | 5.92 | 4 | 5.54 | 19.2 | 0.29 | 1.30 |
| a02 | ff/125/1.98 | 6 | +0.195 | - | - | 18.1 | 58.89 | 4 | 0.56 | 16.7 | 0.03 | 0.53 |
| a02 | ss/-40/1.62 | 6 | +0.143 | - | - | 19.5 | 158.59 | 4 | 0.21 | 16.7 | 0.01 | 0.79 |
| a02 | tt/27/1.8 | 6 | +0.169 | - | - | 18.9 | 76.94 | 4 | 0.43 | 16.7 | 0.03 | 0.64 |
| a03 | ff/125/1.98 | 6 | +0.033 | - | - | 24.2 | 25.77 | 2 | 2.54 | 6.6 | 0.38 | 1.44 |
| a03 | ss/-40/1.62 | 6 | +0.027 | +0.037 (0.003) | UNRESOLVED / PASS | 24.1 | 62.24 | 2 | 1.05 | 6.6 | 0.16 | 0.74 |
| a03 | tt/27/1.8 | 6 | +0.036 | +0.037 (0.003) | UNRESOLVED / PASS | 24.1 | 34.94 | 2 | 1.88 | 6.6 | 0.28 | 1.17 |
| a04 | ff/125/1.98 | 6 | +0.917 | - | - | 11.4 | 66.81 | 4 | 0.49 | 8.7 | 0.06 | 0.48 |
| a04 | ss/-40/1.62 | 6 | +0.326 | - | - | 15.9 | 51.27 | 4 | 0.64 | 8.7 | 0.07 | 0.71 |
| a04 | ss/125/1.62 | 6 | +0.970 | - | - | 11.1 | 100.91 | 4 | 0.32 | 8.7 | 0.04 | 0.71 |
| a04 | tt/27/1.8 | 6 | +0.281 | - | - | 17.0 | 33.86 | 4 | 0.97 | 8.7 | 0.11 | 0.58 |
| a06 | ff/125/1.98 | 6 | +0.190 | - | - | 17.7 | 18.57 | 4 | 1.76 | 8.0 | 0.22 | 0.57 |
| a06 | ss/-40/1.62 | 6 | +0.104 | - | - | 19.7 | 43.80 | 4 | 0.75 | 8.1 | 0.09 | 1.49 |
| a06 | tt/27/1.8 | 6 | +0.132 | - | - | 18.9 | 22.68 | 4 | 1.44 | 8.0 | 0.18 | 1.08 |
| a09 | ff/125/1.98 | 6 | +0.308 | - | - | 16.6 | 20.26 | 4 | 1.62 | 4.2 | 0.38 | 0.57 |
| a09 | ss/-40/1.62 | 6 | +0.275 | - | - | 17.2 | 45.06 | 4 | 0.73 | 4.5 | 0.16 | 0.86 |
| a09 | tt/27/1.8 | 6 | +0.290 | - | - | 17.0 | 24.18 | 4 | 1.36 | 4.3 | 0.32 | 0.70 |
| n02 | ff/125/1.98 | 6 | +0.031 | +0.044 (0.002) | FAIL / PASS | 25.5 | 14.55 | 4 | 2.25 | 16.4 | 0.14 | 0.98 |
| n02 | ss/-40/1.62 | 6 | +0.037 | +0.053 (0.003) | FAIL / UNRESOLVED | 26.7 | 39.45 | 4 | 0.83 | 20.5 | 0.04 | 1.34 |
| n02 | tt/27/1.8 | 4 | +0.033 | - | - | 25.2 | 19.08 | 2 | 3.44 | 17.4 | 0.20 | 2.48 |
| n02 | tt/27/1.8 | 6 | +0.022 | +0.028 (0.003) | PASS / PASS | 26.5 | 19.08 | 4 | 1.72 | 17.4 | 0.10 | 1.24 |
| n02 | tt/27/1.8 | 8 | +0.031 | - | - | 23.8 | 19.08 | 4 | 1.72 | 17.4 | 0.10 | 1.24 |
| n05 | ff/125/1.98 | 6 | +0.040 | +0.041 (0.002) | UNRESOLVED / PASS | 25.6 | 9.18 | 4 | 3.57 | 18.1 | 0.20 | 0.39 |
| n05 | ss/-40/1.62 | 6 | +0.044 | +0.050 (0.003) | FAIL / UNRESOLVED | 26.8 | 15.15 | 4 | 2.16 | 22.2 | 0.10 | 0.51 |
| n05 | ss/125/1.62 | 6 | +0.037 | +0.039 (0.003) | UNRESOLVED / PASS | 25.9 | 15.83 | 4 | 2.07 | 19.6 | 0.11 | 0.35 |
| n05 | tt/27/1.8 | 4 | +0.031 | - | - | 25.3 | 9.36 | 2 | 7.00 | 19.2 | 0.37 | 1.02 |
| n05 | tt/27/1.8 | 6 | +0.024 | +0.023 (0.002) | PASS / PASS | 26.6 | 9.36 | 4 | 3.50 | 19.2 | 0.18 | 0.51 |
| n05 | tt/27/1.8 | 8 | +0.044 | - | - | 23.9 | 9.36 | 4 | 3.50 | 19.2 | 0.18 | 0.51 |
| n06 | ff/125/1.98 | 6 | +0.039 | +0.047 (0.002) | FAIL / UNRESOLVED | 25.5 | 10.70 | 4 | 3.06 | 20.0 | 0.15 | 0.72 |
| n06 | ss/-40/1.62 | 6 | +0.038 | +0.054 (0.003) | FAIL / UNRESOLVED | 26.6 | 24.84 | 4 | 1.32 | 24.2 | 0.05 | 1.00 |
| n06 | tt/27/1.8 | 4 | +0.033 | - | - | 25.1 | 13.36 | 2 | 4.90 | 21.1 | 0.23 | 1.84 |
| n06 | tt/27/1.8 | 6 | +0.026 | +0.028 (0.003) | PASS / PASS | 26.4 | 13.36 | 4 | 2.45 | 21.1 | 0.12 | 0.92 |
| n06 | tt/27/1.8 | 8 | +0.043 | - | - | 23.8 | 13.36 | 4 | 2.45 | 21.1 | 0.12 | 0.92 |

## 4. What the numbers say (this is information for the orchestrator's table, not a ranking by me)
- At tt 27 C 1.8 V the four a01-class views (a01 n02 n05 n06) pass the 0.04 gate at 192 sequences, D 0.023 to 0.028, in the 4-pass split mapping only. Two-pass "off" mapping fails (D 0.09 to 0.19).
- At the corners none of the four is inside the 0.04 gate at 192 sequences: a01 ss 0.053 (above even 0.05), ff 0.046; n02 ss 0.053, ff 0.044; n05 ss 0.050, ff 0.041, ss125 0.039; n06 ss 0.054, ff 0.047.
  Every ff/125 point also misses the frozen SNR row (25.4 to 25.7 dB at 26; at ss it is 26.5 to 26.8, met). a03's worst-layer SNR is 24.1 dB at every corner: it misses the row everywhere.
- a02 a04 a06 a09 fail at every corner and width run (6 bit D +0.10 to +0.97, SNR_min 11 to 20 dB). Not attributed by test; consistent with the mismatch they carry (a09 sigma_vt 6.5 mV, a04 exponential, 4.6 mV).
- a03 (2-pass off mapping, the only view that passes D at 2 passes) at 192 sequences: D 0.037 at tt and ss (PASS at 0.05, UNRESOLVED at 0.04); its worst-layer SNR is 23.5 dB at both and 24.2 at ff: it misses the 26 dB row everywhere.
- Throughput of the passing family: a01 5.5 TOPS (6 bit, tt), 2.9 at ss; the 4-pass split mapping costs a factor 2 against off. The shipped-constant ranking of phase 1 gave the digital tile 131 TOPS.
- Area, 256 x 256, about 4 (a09) to 24 mm2 (n06): a01 19.2 at tt = row DACs 8.5 (16 tap switches per row sized for half an LSB of driver drop), cells 5.0 (75 um2 each), TIAs 3.0, ADCs 2.7. Cells are 26 % of a01.

### 4a. Measured-silicon anchors (read from search summaries and abstracts, not from the papers' own tables; no anchor enters a parameter)
- IBM HERMES-Core (14 nm CMOS + PCM, 256 x 256, CCO-based ADCs): 1.59 TOPS/mm2, 10.5 TOPS/W at 1 GHz, IEEE JSSC 57(4) 1027 (2022), doi 10.1109/JSSC.2022.3140414. Same CCO readout class as a03, in 14 nm PCM.
- 65 nm 2T1C gain-cell eDRAM CIM macro (VLSI 2022): 7.4 to 236 TOPS/W and 13.1 to 411 GOPS/mm2 ([slides](https://sites.utexas.edu/CRL/files/2022/06/Gain_cell_CIM_VLSI2022.pdf)). This table's a09 (D fails) would be 0.32 TOPS/mm2.
- t_bit cross-check: Chen and Brodersen's 0.13 um asynchronous SAR, 6 bit, 600 MS/s as two 300 MS/s interleaved channels, JSSC 41(12) 2669 (2006), about 555 ps per bit; mine 596 ps at tt.
- NeuRRAM (130 nm RRAM, voltage-mode sensing, 1024 x 1024 MVM) is the a06 anchor: Wan et al., Nature 608, 504 (2022). Numbers not read from its tables here.

## 5. Binding parameter for throughput
- t_bit at ss/-40/1.62 (1233 ps; tt 596 ps) through 8 conversion bits: conversion is 81 % of a01's t_iss at tt, 88 % at ss. Within it the metastability term dominates: one decision at
  overdrive 1.5e-8 V (p_unresolved 3.8e-8 per bit, meta_frac 0.01 of LSB^2/12: CHOICE) costs 2258 ps at ss/-40, 0.4 ns at tt. The cold corner sets it (tau of the StrongARM 162 to 178 ps in the
  converged last three decades; card latch 123 ps is a different structure). A second term: the CDAC full-swing settling 463 ps at ss/-40 (simulated; the card formula is not valid for large steps).
- Next: TIA tau_bl x 6.24 (a01: 0.9 ns at tt). L = 2 um was chosen inside PLAN's 10 % band on t_iss at smallest area (scan 0.5 to 8 um: 10.5, 10.8, 11.2, 12.6, 15.8 ns at ss/-40/1.62).

## 6. Three largest risks
1. TIA: analytic, no transistor schematic simulated (single-pole OTA, folded-cascode gain ASSUMED = gain_p x gain_n / 3; loop gain 25 to 45; headroom at ss/-40 marginal, pMOS input VGS about 1.08 V).
   If the real gain-bandwidth is lower the 0.9 ns to 2.4 ns of settling grows and D does not see it (model charges no accuracy for settling).
2. Comparator/ADC: the metastability term rests on an exponential extrapolation from 0.2 uV down to 15 nV (well converged in slope but not measured there), and the trim DAC (5 bits, CHOICE) sets the residual
   offset 0.17 LSB. If the cold corner gets body bias or boosted common mode, t_bit roughly halves; that is a spec decision.
3. Dynamic storage: a09's t_ref at sf/125/1.98 is 27.9 ns against a t_iss of 27.3 ns (t_iss 27 to 45 ns across corners), so a whole-array refresh (NR row writes) does not fit at all; its time is not in the numbers.
   a09 already fails D, so this only matters if the cell is ever revived.

## 7. ASSUMED and CHOICE (the verifier's list). Everything else is card, rules, or a deck output
- ASSUMED: per-column gain calibrated once (col_gain) so only the spread of the finite-OTA-gain error is charged; global conductance drift tracked by a ratiometric reference (no drift in D);
  a04 tcomp 0.9, a03 a_cco 0.01 and sigma_os_cco 0.2 and cco area 400 um2 (view or scale.py values), folded-cascode gain divisor 3, 5 fJ per digital shift-add (floor.md), e_chk for n06 = that.
- CHOICE: v_rd 0.2 V, column 0.4 V (rows below, so the TIA swings up; the earlier 0.2 V column left 0.1 V of swing, section 8), V_FS 0.8 V, 8-bit split CDAC, 4-bit row DAC,
  trim 5 bits, meta_frac 1 %, 14 legs (7 per polarity), L scan 0.5 to 8 um.
- Mismatch of the CDAC unit (kit k_c, 1 um2) is charged as 0.5 sigma_u sqrt(256) LSB, an upper form for a split array (no INL simulation). Kit gm/ID tables are tt at 27 C: corners use the own-corner table.
- TOPS uses passes x t_iss with the floor's t_iss, which equals the header formula within 2 % at every run point (n06: includes a retry).
- 1.95 V is interpolated between 1.8 and 1.98 (card has no 1.95 point).

## 8. Failures, discarded results and choices made after seeing results (disclosed)
- Error 1: `c_drain` used the OFF-device capacitance for legs that are on, omitting the channel: at L 2 um a column of 112 on-legs is 0.4 pF, not 60 fF (sim.py cap). All crossbar t_iss, TOPS, tau_bl made before this
  (a01 at 3 corners, a02 at ss and ff, a04 at ss) are in `results/superseded_no_gate_cap/` with the parameters they used; nothing in this table comes from them. Found by asking why a07's string was 5x slower than RC.
- Error 2: the column at 0.2 V with currents INTO the virtual ground leaves about 0.1 V of TIA output swing against an assumed 0.4 V. Fixed (column 0.4 V, rows pulled down); all cell,
  capacitance and mismatch decks rerun with that bias.
- Error 3: `settle_time_curve` used for a full-swing CDAC step (a PMOS passing 0 V): predicted 5 us. Replaced by simulation.
- Error 4: sign-steering series switches (R_switch 1.9 k against R_leg 2.2 k per leg-group at short L) would break weight linearity. Replaced by 14 legs with weight-AND-sign gating.
- Error 5: the first a07 string test precharged only the sense node (uic); with every node precharged it still fails: position dependence 2 to 42 counts (tt/ss/fs corners, Cs 10 to 800 fF). A fixed-delay a07 is not supported by this cell.
- Error 6: `dac_inl` was filtered out of the parameter string when it is 0 (a floor default of 0.005 would silently apply). Removed before any use.
- Wrong turns, declared as they happened: one scratch script written outside my subdirectory (moved at once); L chosen by "fastest t_iss" then replaced by the 10 % band rule after seeing the scan; the comparator's reset width and common mode (0.7 VDD, W 2 um) chosen from the simulated scan.
- One earlier claim in my first notes, "a09 cannot hold between refreshes at the hot corner", was not true (no corner has t_ref < t_iss); corrected in section 6.
- a03 was not run at 4 and 8 bit, and its ff/125 point has the 48-sequence value only (15 slices per vector: the slowest view).

## 9. Reproduce. Simulators: at most 3 at once, one thread. Raw times in results/ (not in git). Scratch: `$SCRATCH/p2_current_domain/` (sim/ raw outputs, `aimc/` mirror: hash-checked copy of the frozen phase1 files, so
floor.py's work/ and pycache writes stay in scratch; `cp` of study/phase1/{engine,floor,net}.py and prim/card/`flow/kit/sky130A`, sha256 verified by `sha256sum -c` against flow/frozen.sha256).
  nix develop ; python3 sim.py $S cell mc comp cdac cap string     (decks/ = the 186 decks; sim_data.json)
  python3 derive.py            (params.json, self-check, 60 corners x 10 views)
  ./run_all.sh                 (run_floor.py: 29 runs; a03 at 6 bit only) -> results/*.json, commands in results/commands.txt
  python3 run_final.py $S      (192 seq, 4 draws, 12+3 runs) -> results/final/  ; python3 table.py ; python3 mktab.py
- sha256: see the list at the end of this file.

## 10. Least sure of
- sigma_g and all "kit" mismatch rest on the Monte Carlo slopes of a single PDK (unchecked against silicon, card.missing). The cell bow residual (dac_inl) is the difference of one trimmed
  point at tt and the corner, with the same fixed tap network: if the taps cannot be trimmed, D at the corners is worse than reported.
- D at a given SNR depends on what the error looks like (floor.md finding 2), so near-threshold "PASS/FAIL" at the gate is not a statement about a chip.
- The a07 "out" verdict is for this particular leg geometry (W .42, L .5, ratio 2.5, Cs explicit); a different cell might do better and I did not search for one.
- The digital 131 TOPS figure (phase 1) is not mine and is not re-derived here.
