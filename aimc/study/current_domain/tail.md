
## 4. What the numbers say (this is information for the orchestrator's table, not a ranking by me)
- At tt 27 C 1.8 V the four a01-class views (a01 n02 n05 n06) pass the 0.04 gate, D 0.023 to 0.028 (a03 pass 2.6 %), in the 4-pass split mapping only. Two-pass "off" mapping fails (D 0.09 to 0.19).
- At the corners none of the four is inside the 0.04 gate at 192 sequences: a01 ss 0.053 (above even 0.05), ff 0.046; n02 ss 0.053, ff 0.044; n05 ss 0.050, ff 0.041, ss125 0.039; n06 ss 0.054, ff 0.047.
  Every ff/125 point also misses the frozen SNR row (25.4 to 25.7 dB at 26; at ss it is 26.5 to 26.8, met). a03's worst-layer SNR is 24.1 dB at every corner: it misses the row everywhere.
- a02 a04 a06 a09 fail at every corner and bit width: D +0.10 to +0.97 at 6 bit, SNR_min 11 to 20 dB (a09: V_T mismatch 6.5 mV; a04: exponential mismatch; a02: TIA noise at its large full scale; a06: pair mismatch).
- Throughput of the passing family: a01 5.5 TOPS (6 bit, tt), 2.9 at ss. The shipped-constant ranking of phase 1 puts the digital tile at 131 TOPS; the gap is the subject, not my call.
- Area (mm2 for the 256 x 256 tile) about 4 to 24: a01 is 19.2 mm2 at tt. Cells 75 um2 each (14 legs, 24 SRAM transistors, 24 gate devices): 4.8 mm2 of it; row DACs 8.3 mm2 (16 tap switches per row, sized so the driver drop is under half a DAC LSB).

## 5. Binding parameter for throughput
- t_bit at ss/-40/1.62 (1233 ps; tt 596 ps), through 8 conversion bits, and through it the passing views' t_iss: a01 88 % conversion. Within it the metastability term dominates: one decision at
  overdrive 1.5e-8 V (p_unresolved 3.8e-8 per bit, meta_frac 0.01 of LSB^2/12: CHOICE) costs 2258 ps at ss/-40, 0.4 ns at tt. The cold corner sets it (tau of the StrongARM 162 to 178 ps in the
  converged last three decades; card latch 123 ps is a different structure). A second term: the CDAC full-swing settling 463 ps at ss/-40 (simulated; the card formula is not valid for large steps).
- Next: TIA tau_bl x 6.24 (a01: 0.9 ns at tt). L = 2 um was chosen inside PLAN's 10 % band on t_iss at smallest area (scan 0.5 to 8 um: 10.5, 10.8, 11.2, 12.6, 15.8 ns at ss/-40/1.62).

## 6. Three largest risks
1. TIA: analytic, no transistor schematic simulated (single-pole OTA, folded-cascode gain ASSUMED = gain_p x gain_n / 3; loop gain 25 to 45; headroom at ss/-40 marginal, pMOS input VGS about 1.08 V).
   If the real gain-bandwidth is lower the 0.9 ns to 2.4 ns of settling grows and D does not see it (model charges no accuracy for settling).
2. Comparator/ADC: the metastability term rests on an exponential extrapolation from 0.2 uV down to 15 nV (well converged in slope but not measured there), and the trim DAC (5 bits, CHOICE) sets the residual
   offset 0.17 LSB. If the cold corner gets body bias or boosted common mode, t_bit roughly halves; that is a spec decision.
3. a09-class density rests on a 2T cell whose storage node leaks: t_ref 28 ns at sf/125 against t_iss 20 ns. Not a fail (no corner has t_ref < t_iss) but a whole-array refresh would not fit in the read window;
   its cost is not in the numbers. Same family of risk for any dynamic storage here.

## 7. ASSUMED and CHOICE (the verifier's list). Everything else is card, rules, or a deck output
- ASSUMED: per-column gain calibrated once (col_gain) so only the spread of the finite-OTA-gain error is charged; global conductance drift tracked by a ratiometric reference (no drift in D);
  a04 tcomp 0.9, a03 a_cco 0.01 and sigma_os_cco 0.2 and cco area 400 um2 (view or scale.py values), folded-cascode gain divisor 3, 5 fJ per digital shift-add (floor.md), e_chk for n06 = that.
- CHOICE: v_rd 0.2 V, column 0.4 V (rows below, so the TIA swings up; the earlier 0.2 V column left 0.1 V of swing, section 8), V_FS 0.8 V, 8-bit split CDAC, 4-bit row DAC,
  trim 5 bits, meta_frac 1 %, 14 legs (7 per polarity), L scan 0.5 to 8 um.
- Mismatch of the CDAC unit (kit k_c, 1 um2) is charged as 0.5 sigma_u sqrt(256) LSB, an upper form for a split array (no INL simulation). Kit gm/ID tables are tt at 27 C: corners use the own-corner table.
- TOPS uses passes x t_iss with the floor's t_iss, which equals the header formula within 2 % at every run point (n06: includes a retry).
- 1.95 V is interpolated between 1.8 and 1.98 (card has no 1.95 point).

## 8. Failures, discarded results and choices made after seeing results (disclosed)
- Error 1: `c_drain` used the OFF-device capacitance for legs that are on, omitting the channel: a column of 112 on-legs is 0.6 to 0.7 pF, not 60 fF. All crossbar t_iss, TOPS, tau_bl made before this
  (a01 a02 a04 a06 ss and ff) are in `results/superseded_no_gate_cap/` with the parameters they used; nothing in this table comes from them. Found by asking why a07's string was 5x slower than RC.
- Error 2: the column at 0.2 V with currents INTO the virtual ground leaves about 0.1 V of TIA output swing against an assumed 0.4 V. Fixed (column 0.4 V, rows pulled down); all cell,
  capacitance and mismatch decks rerun with that bias.
- Error 3: `settle_time_curve` used for a full-swing CDAC step (a PMOS passing 0 V): predicted 5 us. Replaced by simulation.
- Error 4: sign-steering series switches (R_switch 1.9 k against R_leg 2.2 k per leg-group at short L) would break weight linearity. Replaced by 14 legs with weight-AND-sign gating.
- Error 5: the first a07 string test precharged only the sense node (uic) and, once corrected, still fails: position dependence 2 to 42 counts. A fixed-delay a07 is therefore not supported.
- Error 6: `dac_inl` was filtered out of the parameter string when it is 0 (a floor default of 0.005 would silently apply). Removed before any use.
- Wrong turns by me, each reported in the transcript as it happened: a search `search` on my first hunt, writing a scratch file outside my subdirectory once (moved, declared);
  L chosen by "fastest t_iss" then replaced by the 10 % band rule after seeing the scan; the comparator's reset width and common mode (0.7 VDD, W 2 um) chosen from the simulated scan.
- One earlier claim in my first notes, "a09 cannot hold between refreshes at the hot corner", was not true (no corner has t_ref < t_iss); corrected in section 6.
- a03 is limited to 6 bit at 3 corners, and its 192-sequence verdicts may be missing below (3 runs of 40 to 60 min each: it is 12 x slower per sequence).

## 9. Reproduce. Simulators: at most 3 at once, one thread. Scratch: `$SCRATCH/p2_current_domain/` (sim/ raw outputs, `aimc/` mirror: hash-checked copy of the frozen phase1 files, so
floor.py's work/ and pycache writes stay in scratch; `cp` of study/phase1/{engine,floor,net}.py and prim/card/`flow/kit/sky130A`, sha256 verified by `sha256sum -c` against flow/frozen.sha256).
  nix develop ; python3 sim.py $S cell mc comp cdac cap string     (decks/ = the 186 decks; sim_data.json)
  python3 derive.py            (params.json, self-check, 60 corners x 10 views)
  ./run_all.sh                 (run_floor.py: 29 runs; a03 at 6 bit only) -> results/*.json, commands in results/commands.txt
  python3 run_final.py $S      (192 seq, 4 draws, 12+3 runs) -> results/final/  ; python3 table.py ; python3 mktab.py
  Wall-clock: cell 90 s, comparator 4 min, mc, cdac, cap 60 s; floor about 90 min at 3 processes; the 192-sequence verdicts about 60 min.
- sha256: see the list at the end of this file.

## 10. Least sure of
- sigma_g and all "kit" mismatch rest on the Monte Carlo slopes of a single PDK (unchecked against silicon, card.missing). The cell bow residual (dac_inl) is the difference of one trimmed
  point at tt and the corner, with the same fixed tap network: if the taps cannot be trimmed, D at the corners is worse than reported.
- D at a given SNR depends on what the error looks like (floor.md finding 2), so near-threshold "PASS/FAIL" at the gate is not a statement about a chip.
- The a07 "out" verdict is for this particular leg geometry (W .42, L .5, ratio 2.5, Cs explicit); a different cell might do better and I did not search for one.
- The digital 131 TOPS figure (phase 1) is not mine and is not re-derived here.
