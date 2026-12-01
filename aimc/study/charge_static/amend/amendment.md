# Amendment to record.md (charge static)

Written after the report, in answer to five team-lead messages that were queued while I worked. No reported file is edited (`results/SHA256SUMS` still verifies).
Where this file and record.md differ, this file is right. Rules of the runs were written in `amend.py` before they were run. Data: `amend.json`, `params_extra.json`, `amend.log`.

## Errors in the report
1. **Range (AREA.md item 5).** c01, c04, n07: YLSB is the converter's full scale in volts, so a digital multiplier on the codes cannot replace a programmable analog range. The report charged only the multiplier.
   Corrected: + one CDAC-sized capacitor bank and its select register per converter. c01_A inclusive 29.2 -> 33.4 mm2 (real-valued LSB) or 30.3 (power of two, no multiplier). The bank is ESTIMATED and not simulated.
   n07's YLSB spans 0.05 to 9.89 (200:1): I do not believe a converter range that wide, and n07 pow2 would need 9 steps where I counted 3 bits. n07's rows below are optimistic.
2. **Metastability used a typical YLSB.** At the smallest YLSB in use the overdrive is smaller. t_iss at ss/-40/1.62: c01, c04 +4 % (2.06 -> 2.15 ns), B +4 %, n07 +22 % (15.8 -> 19.4 ns, extrapolated below 4 nV), a05 0.
   The tables below are NOT corrected for it: multiply c01/c04 TOPS at ss/-40 by 0.96, n07 by 0.82. (`checks.py`)
3. **TOPS/W of c01_A and c04_A was too high by about 1.6x**: derive.py charged every view the 'big' comparator capacitor. Corrected here (e_cmp only; no accuracy or timing effect).
4. **MIM.** Plate arrangement: shared plate = met3 (the column line, one net, capm.2a 0.84 um between units); driven plates = capm, contacted from met4. Rules: sky130A_mr.drc capm.2a, capm.2b / 2b_a (810-822, 1.2 um
   between bottom plates of neighbouring columns and to other met3), Magic sky130A.tech:4908 (capm.11, 1.34 um from capm to unrelated met3 = 0.14 + 1.2). The report left no room for the met3 island each driven plate
   needs to reach the transistors. With it (4 x 2 units): 35.0 um2 per cell, column pitch 9.5 um, still under the 43 to 48 um2 of transistors; the dummy column grows from 29.4 to 35.0 um2 per row (+0.3 % of a tile).
   Line and row-wire lengths were not recomputed for that pitch. record.md's "raises line C by 0.8 fF per row" is false: C_line went from 1548 to 1529 fF. The row wires (met2) under the line plate couple into it: not modelled.
5. "The nr-128 4-draw check was run once" is false: twice (D 0.0400 on the earlier parameters, 0.0393 on the final ones), now a third time with the new rule. "All earlier results are archived" is false: n07's first
   evaluations were overwritten by a re-run and several first-version variants overwrote each other (colliding tags), before the archive was made. UNRESOLVED in the report is my 2.353 s.e. rule; the frozen row uses the mean.
6. The nr-128 equal-area number came from a script left in scratch: delivered as `nr128_B.py`.
7. Typed numbers in derive.py that its ASSUMED list does not name: MIM_GAP_UM 1.2 (kit file and line given, not parsed), FO4 factor 1.07 (ASK 8), gm/Id 10 (offset) and 8 (reference buffers), settling to 8 bits, frac_top 0.4,
   utilisations 0.80 and 0.90, multiplier 64 FA, 16-bit adders, c_s, the comparator and switch width grids, the fallback 0.5 ns. Reference-buffer topology factor 8 DA(W).
8. I deleted the first-design traces of `cmp` inside a command described as "archive", without listing them. Today's removal is listed (below).
9. My final message says 57 of 60 corners were not run while also saying the 125 C ones were: 3 + 4 further process corners had been run for 6 bit. With this file: 6 corners + 125 C/1.62 for tt, ff, fs.

## A and B at the requested corners. Cell: A (TOPS at 256 x 256) / B (TOPS in 100 mm2, inclusive) / TOPS/W floor energy / TOPS/W with the reference buffers
Mapping = the fastest in `mappings` with D <= 0.04, clip <= 0.016, worst-layer SNR >= 26.1 dB; "fails" = none does. 48 sequences, 2 tile seeds.
ff is at 1.95 V and ss at 1.62 V (choice: model limits). Not corrected for item 2. A and B include every AREA.md line except wells, taps and wiring beyond the utilisation factors (missing).

### LSB rule: real

| design (rows, comparator) | tt/27/1.8 | ss/-40/1.62 | ss/125/1.62 | ff/-40/1.95 | ff/125/1.95 | sf/125/1.62 | incl. mm2 | passes rows at all 6 |
|---|---|---|---|---|---|---|---|---|
| a05 (16, small) | 1.06 / 3.5 / 0.7 / 0.6 | 0.49 / 1.6 / 0.9 / 0.7 | 0.59 / 1.9 / 0.9 / 0.7 | 1.63 / 5.4 / 0.6 / 0.6 | 1.40 / 4.6 / 0.6 / 0.6 | 0.80 / 2.7 / 0.9 / 0.7 | 30.2 | yes |
| n07 (16, big) | 4.35 / 15.0 / 2.8 / 1.4 | 2.07 / 7.1 / 3.4 / 0.9 | 2.41 / 8.3 / 3.4 / 1.0 | 6.63 / 22.8 / 2.4 / 1.5 | 5.63 / 19.4 / 2.4 / 1.4 | 3.30 / 11.3 / 3.4 / 1.3 | 29.1 | yes |
| c01_A (64, huge) | 62.31 / 186.6 / 4.0 / 2.7 | 31.74 / 95.1 / 4.9 / 2.3 | 33.46 / 100.2 / 4.9 / 2.3 | 96.97 / 290.4 / 3.4 / 2.7 | 87.65 / 262.5 / 3.4 / 2.6 | 40.16 / 120.3 / 4.9 / 2.6 | 33.4 | yes |
| c04_A (64, huge) | 63.37 / 132.1 / 2.7 / 1.9 | 31.74 / 66.2 / 3.3 / 1.6 | 32.22 / 67.2 / 3.3 / 1.6 | 101.76 / 212.1 / 2.3 / 1.9 | 87.00 / 181.4 / 2.3 / 1.8 | 43.54 / 90.8 / 3.3 / 1.9 | 48.0 | yes |
| c01_B (64, big) | 64.11 / 213.0 / 6.8 / 4.0 | 30.39 / 101.0 / 8.4 / 3.0 | 30.88 / 102.6 / 8.4 / 3.0 | 102.36 / 340.1 / 5.8 / 4.2 | 82.24 / 273.3 / 5.8 / 3.9 | 43.64 / 145.0 / 8.4 / 3.7 | 30.1 | yes |
| c04_B (64, big) | 63.67 / 144.9 / 4.5 / 2.6 | 30.40 / 69.2 / 5.5 / 2.0 | 32.22 / 73.3 / 5.5 / 2.0 | 102.30 / 232.8 / 3.8 / 2.8 | 87.38 / 198.9 / 3.8 / 2.7 | 43.81 / 99.7 / 5.5 / 2.4 | 43.9 | yes |
| c01_nr128 (128, huge) | 67.25 / 333.2 / 7.9 / 4.3 | 30.68 / 152.0 / 9.8 / 3.0 | 34.42 / 170.5 / 9.8 / 3.2 | 107.18 / 531.0 / 6.8 / 4.7 | 90.23 / 447.0 / 6.8 / 4.4 | 45.83 / 227.1 / 9.8 / 3.9 | 20.2 | yes |
| c01_nr128_big (128, big) | 59.23 / 315.9 / 12.9 / 5.0 | 29.37 / 156.7 / 15.9 / 3.3 | fails | 93.49 / 498.7 / 11.0 / 6.0 | fails | fails | 18.7 | NO |
| c04_nr128 (128, huge) | 63.92 / 224.8 / 5.4 / 3.0 | 30.68 / 107.9 / 6.6 / 2.1 | 32.17 / 113.1 / 6.6 / 2.2 | 102.74 / 361.3 / 4.6 / 3.2 | 87.68 / 308.3 / 4.6 / 3.0 | fails | 28.4 | NO |
| c04_nr128_big (128, big) | fails | 29.37 / 111.1 / 10.9 / 2.3 | fails | 102.57 / 388.2 / 7.6 / 4.4 | fails | fails | 26.4 | NO |

### LSB rule: pow2

| design (rows, comparator) | tt/27/1.8 | ss/-40/1.62 | ss/125/1.62 | ff/-40/1.95 | ff/125/1.95 | sf/125/1.62 | incl. mm2 | passes rows at all 6 |
|---|---|---|---|---|---|---|---|---|
| a05 (16, small) | fails | fails | fails | fails | fails | fails | 22.8 | NO |
| n07 (16, big) | 4.35 / 20.7 / 2.8 / 1.4 | 2.07 / 9.8 / 3.4 / 0.9 | 2.41 / 11.5 / 3.4 / 1.0 | 6.63 / 31.5 / 2.4 / 1.5 | 5.63 / 26.8 / 2.4 / 1.4 | 3.30 / 15.7 / 3.4 / 1.3 | 21.0 | yes |
| c01_A (64, huge) | 62.31 / 205.4 / 4.0 / 2.7 | 31.74 / 104.6 / 4.9 / 2.3 | 33.46 / 110.3 / 4.9 / 2.3 | 96.97 / 319.6 / 3.4 / 2.7 | 87.65 / 288.9 / 3.4 / 2.6 | 40.16 / 132.4 / 4.9 / 2.6 | 30.3 | yes |
| c04_A (64, huge) | 63.37 / 146.0 / 2.7 / 1.9 | 31.74 / 73.1 / 3.3 / 1.6 | 32.22 / 74.2 / 3.3 / 1.6 | 101.76 / 234.5 / 2.3 / 1.9 | 87.00 / 200.5 / 2.3 / 1.8 | 43.54 / 100.3 / 3.3 / 1.9 | 43.4 | yes |
| c01_B (64, big) | 64.11 / 237.0 / 6.8 / 4.0 | 30.39 / 112.4 / 8.4 / 3.0 | 30.88 / 114.2 / 8.4 / 3.0 | 102.36 / 378.4 / 5.8 / 4.2 | 82.24 / 304.1 / 5.8 / 3.9 | 43.64 / 161.4 / 8.4 / 3.7 | 27.0 | yes |
| c04_B (64, big) | 63.67 / 161.7 / 4.5 / 2.6 | 30.40 / 77.2 / 5.5 / 2.0 | 32.22 / 81.8 / 5.5 / 2.0 | 102.30 / 259.9 / 3.8 / 2.8 | 87.38 / 222.0 / 3.8 / 2.7 | 43.81 / 111.3 / 5.5 / 2.4 | 39.4 | yes |
| c01_nr128 (128, huge) | 67.25 / 360.4 / 7.9 / 4.3 | 30.68 / 164.4 / 9.8 / 3.0 | 34.42 / 184.4 / 9.8 / 3.2 | 107.18 / 574.4 / 6.8 / 4.7 | 90.23 / 483.6 / 6.8 / 4.4 | 45.83 / 245.6 / 9.8 / 3.9 | 18.7 | yes |
| c01_nr128_big (128, big) | 59.23 / 343.9 / 12.9 / 5.0 | 29.37 / 170.5 / 15.9 / 3.3 | fails | 93.49 / 542.9 / 11.0 / 6.0 | fails | fails | 17.2 | NO |
| c04_nr128 (128, huge) | 63.92 / 244.4 / 5.4 / 3.0 | 30.68 / 117.3 / 6.6 / 2.1 | fails | 102.74 / 392.8 / 4.6 / 3.2 | 87.68 / 335.3 / 4.6 / 3.0 | fails | 26.2 | NO |
| c04_nr128_big (128, big) | fails | 29.37 / 121.7 / 10.9 / 2.3 | fails | 102.57 / 424.9 / 7.6 / 4.4 | fails | fails | 24.1 | NO |

## 4 draws, 192 sequences, sf/125/1.62
| design | rule | mean D (192 seq, 4 draws) | s.e. | frozen row (mean <= 0.04) | t rule (2.353 s.e.) | lowest worst-layer SNR dB |
|---|---|---|---|---|---|---|
| a05 | real | 0.0292 | 0.0026 | pass | PASS | 27.9 |
| a05 | pow2 | 0.0342 | 0.0027 | pass | UNRESOLVED | 25.3 FAIL |
| n07 | real | 0.0266 | 0.0041 | pass | PASS | 27.6 |
| n07 | pow2 | 0.0221 | 0.0034 | pass | PASS | 28.4 |
| c01_A | real | 0.0275 | 0.0044 | pass | PASS | 28.5 |
| c01_A | pow2 | 0.0272 | 0.0044 | pass | PASS | 28.3 |
| c04_A | real | 0.0303 | 0.0015 | pass | PASS | 28.4 |
| c04_A | pow2 | 0.0308 | 0.0023 | pass | PASS | 28.2 |
| c01_B | real | 0.0342 | 0.0043 | pass | UNRESOLVED | 26.9 |
| c01_B | pow2 | 0.0353 | 0.0045 | pass | UNRESOLVED | 26.8 |
| c04_B | real | 0.0342 | 0.0011 | pass | PASS | 26.9 |
| c04_B | pow2 | 0.0368 | 0.0024 | pass | UNRESOLVED | 26.8 |
| c01_nr128 | real | 0.0393 | 0.0038 | pass | UNRESOLVED | 27.0 |
| c01_nr128 | pow2 | 0.0390 | 0.0051 | pass | UNRESOLVED | 26.9 |
| c01_nr128_big | real | 0.0576 | 0.0046 | FAIL | FAIL | 25.0 FAIL |
| c04_nr128 | real | 0.0441 | 0.0021 | FAIL | UNRESOLVED | 27.2 |
| c04_nr128 | pow2 | 0.0465 | 0.0028 | FAIL | UNRESOLVED | 27.1 |

## A-format views, both mappings (LSB rule real)
| view | mapping | tt/27/1.8 | ss/-40/1.62 | ss/125/1.62 | ff/-40/1.95 | ff/125/1.95 | sf/125/1.62 |
|---|---|---|---|---|---|---|---|
| a05 | off (2 passes) | 0.913, 10.1 dB, clip 0.0000, fails | 0.905, 10.1 dB, clip 0.0000, fails | 0.921, 10.1 dB, clip 0.0000, fails | 0.905, 10.1 dB, clip 0.0000, fails | 0.926, 10.2 dB, clip 0.0000, fails | 0.914, 10.1 dB, clip 0.0000, fails |
| a05 | split (4 passes) | 0.023, 28.0 dB, clip 0.0010, ok | 0.028, 28.0 dB, clip 0.0010, ok | 0.024, 28.0 dB, clip 0.0010, ok | 0.030, 28.1 dB, clip 0.0010, ok | 0.024, 28.0 dB, clip 0.0010, ok | 0.024, 27.9 dB, clip 0.0009, ok |
| n07 | off (2 passes) | 0.571, 12.9 dB, clip 0.0000, fails | 0.572, 12.9 dB, clip 0.0000, fails | 0.569, 12.8 dB, clip 0.0000, fails | 0.568, 12.9 dB, clip 0.0000, fails | 0.576, 12.9 dB, clip 0.0000, fails | 0.574, 12.8 dB, clip 0.0000, fails |
| n07 | split (4 passes) | 0.024, 28.4 dB, clip 0.0009, ok | 0.023, 28.5 dB, clip 0.0009, ok | 0.026, 28.2 dB, clip 0.0009, ok | 0.026, 28.6 dB, clip 0.0009, ok | 0.025, 28.4 dB, clip 0.0009, ok | 0.024, 28.2 dB, clip 0.0009, ok |
a05's converter LSB is one product unit, so its YLSB is a digital divide and needs no analog range; a power-of-two divide fails it (25.3 dB), so a05 keeps the multiplier.

## Inclusive area and range
- a05: inclusive area as reported 30.2 mm2; with the programmable range: real 30.2, pow2 22.8. YLSB used across tiles and passes: 0.05 to 9.89.
- n07: inclusive area as reported 27.5 mm2; with the programmable range: real 29.1, pow2 21.0. YLSB used across tiles and passes: 0.05 to 9.89.
- c01_A: inclusive area as reported 29.2 mm2; with the programmable range: real 33.4, pow2 30.3. YLSB used across tiles and passes: 0.78 to 5.97.
- c04_A: inclusive area as reported 41.5 mm2; with the programmable range: real 48.0, pow2 43.4. YLSB used across tiles and passes: 0.78 to 5.97.
- c01_B: inclusive area as reported 25.8 mm2; with the programmable range: real 30.1, pow2 27.0. YLSB used across tiles and passes: 0.78 to 5.97.
- c04_B: inclusive area as reported 37.5 mm2; with the programmable range: real 43.9, pow2 39.4. YLSB used across tiles and passes: 0.78 to 5.97.
- c01_nr128: inclusive area as reported 18.0 mm2; with the programmable range: real 20.2, pow2 18.7. YLSB used across tiles and passes: 1.21 to 5.97.
- c01_nr128_big: inclusive area as reported 16.6 mm2; with the programmable range: real 18.7, pow2 17.2. YLSB used across tiles and passes: 1.21 to 5.97.
- c04_nr128: inclusive area as reported 25.2 mm2; with the programmable range: real 28.4, pow2 26.2. YLSB used across tiles and passes: 1.21 to 5.97.
- c04_nr128_big: inclusive area as reported 23.2 mm2; with the programmable range: real 26.4, pow2 24.1. YLSB used across tiles and passes: 1.21 to 5.97.

## Best designs
- Best A: at ss/-40/1.62 c01_A (31.74 TOPS) and c01_nr128 (30.68) are 3 % apart, which is inside item 2's correction; at tt c01_nr128 is ahead (67.3 against 62.3).
- Best B: c01_nr128, pow2 range: 164 TOPS in 100 mm2 at ss/-40/1.62, 360 at tt. It passes the frozen row by 0.001 nat (D 0.0390, s.e. 0.0051), i.e. by a fifth of its own standard error, and was picked after seeing some 13 c01 points.
  I would not call that passed. Next: c01_B pow2 (112, D 0.0353 +- 0.0045, t rule UNRESOLVED), c01_A pow2 (105, D 0.0272 +- 0.0044, clear).
- c04: c04_B pow2 77 at ss/-40; 128 rows fails. c04's delta is zero in the floor.
- LSB rule I would build: power of two for c01, c04, n07 (D changes by -0.004 to +0.003 in the 4-draw means); the real-valued rule for a05.

## Disk
Listed, then removed by explicit path: 876 `out.txt` (1.37 GB) in scratch `p2_charge_static/cmp/*/` (list: `removed_traces.txt`), all of runs whose numbers are in results/cmp.json or results/verify_switch.json. Decks (2141 deck.sp), logs and scripts are kept.
`cmp_deck_trim.patch` makes the decks save only the measured nodes and delete their raw file; tested on a copy (same t, dvdt, dv_int as cmp.json for huge/tt/27/1.8, no file left). Not applied, because cmp_deck.py is a reported file: apply it before the next sweep.

## Commands (nix develop, OMP_NUM_THREADS=1, in amend/)
python3 amend.py; python3 checks.py; python3 nr128_B.py; python3 mkamend.py. Hashes: `amend/SHA256SUMS`.
