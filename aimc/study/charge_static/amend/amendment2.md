# Amendment 2 (charge static): droop and the LSB rules

record.md and amendment.md are unchanged. Where they differ from this file, this file is right.

## 1. Droop: NOT MEASURED. No c01 or c04 design here is passed at fs/125/1.62
- The deck (`droop.py`: line, dummy, real hvt reset and samplers in 5 um fingers, sampled CDAC, 7 levels, +1 sigma dVT copies, quiet and busy line) was stopped by "Timestep too small" for c01_A at fs/125/1.62 and ss/-40/1.62.
  First at t = 0 with my too-tight tolerances (abstol 1e-18, gmin 1e-16), then with the tolerances of the decks that run, at the sampler edge (2.6394 ns, step 2.5e-23 s). The same error twice: stopped, no workaround.
  Diagnosis from the deck text, not verified: source breakpoints coincide at 2.6394 and 2.6594 ns. Proposed, needs your word: spread the edges by distinct amounts and drop the 0 V gate-series sources. Decks: `droop_*.sp`.
  A fault of my own in droop.py, to fix before any rerun: for corners that params_extra.json does not hold (fs, sf/1.98, ...) `own_hold` and the t_sh maximum come from other corners. The longest hold (17.2 ns) does not depend on it.
- Therefore nothing is charged to accuracy for droop: not the common part, the gain part, or the mismatch. I did not replace them by an estimate.
- What your own runs imply for c01_A at fs/125 (independent error, arithmetic on your 28.9 and 25.3 dB): 26.1 dB is reached at about 0.17 mV rms with the real LSB, about 0.09 mV with a fixed LSB of 4 (26.8 dB without droop).
- **What the report left out.** `droop_V` counts only the line during t_sh. The longest hold is the sampled CDAC (107 fF, 8 bit cycles, 17.2 ns if the clock is the slow corner's), through the off sampler. Upper bound from the card
  (off current at |V_DS| = VDD, gate at the source: the real V_DS is tens of mV and the gate is 0.16 V above the source, so the true value is lower by an amount I do not know; differential and signal-dependent parts unknown):
| design | corner | line, t_sh, reset + samplers, mV | CDAC, 8 bit cycles at the slowest corner (17.2 ns), sampler, mV | LSB at YLSB 1.66, mV |
|---|---|---|---|---|
| c01_A | tt/125/1.62 | 0.007 | 0.061 | 0.266 |
| c01_A | ss/125/1.62 | 0.000 | 0.003 | 0.266 |
| c01_A | ff/125/1.62 | 0.115 | 1.399 | 0.266 |
| c01_A | sf/125/1.62 | 0.000 | 0.002 | 0.266 |
| c01_A | fs/125/1.62 | 0.688 | 4.911 | 0.266 |
| c01_A | tt/125/1.98 | 0.007 | 0.091 | 0.325 |
| c01_A | ss/125/1.98 | 0.001 | 0.005 | 0.325 |
| c01_A | ff/125/1.98 | 0.127 | 2.153 | 0.325 |
| c01_A | sf/125/1.98 | 0.000 | 0.003 | 0.325 |
| c01_A | fs/125/1.98 | 0.638 | 7.526 | 0.325 |
| c01_B | tt/125/1.62 | 0.009 | 0.167 | 0.269 |
| c01_B | ss/125/1.62 | 0.001 | 0.008 | 0.269 |
| c01_B | ff/125/1.62 | 0.144 | 3.815 | 0.269 |
| c01_B | sf/125/1.62 | 0.000 | 0.004 | 0.269 |
| c01_B | fs/125/1.62 | 0.987 | 13.393 | 0.269 |
| c01_B | tt/125/1.98 | 0.009 | 0.249 | 0.328 |
| c01_B | ss/125/1.98 | 0.001 | 0.014 | 0.328 |
| c01_B | ff/125/1.98 | 0.156 | 5.872 | 0.328 |
| c01_B | sf/125/1.98 | 0.000 | 0.008 | 0.328 |
| c01_B | fs/125/1.98 | 0.883 | 20.522 | 0.328 |
| c04_A | tt/125/1.62 | 0.009 | 0.122 | 0.265 |
| c04_A | ss/125/1.62 | 0.001 | 0.006 | 0.265 |
| c04_A | ff/125/1.62 | 0.142 | 2.798 | 0.265 |
| c04_A | sf/125/1.62 | 0.000 | 0.003 | 0.265 |
| c04_A | fs/125/1.62 | 1.046 | 9.822 | 0.265 |
| c04_A | tt/125/1.98 | 0.009 | 0.182 | 0.324 |
| c04_A | ss/125/1.98 | 0.001 | 0.010 | 0.324 |
| c04_A | ff/125/1.98 | 0.155 | 4.306 | 0.324 |
| c04_A | sf/125/1.98 | 0.000 | 0.006 | 0.324 |
| c04_A | fs/125/1.98 | 0.906 | 15.051 | 0.324 |
- record.md says 0.9 mV at fs/125/1.62: that value belongs to earlier widths. For the delivered c01_A it is 0.69 mV, as you read. Its "hot corners: every process at 125 C" did not include droop either.

## 2. a05 and n07: the circuit does not work as designed. Their rows in record.md and amendment.md are withdrawn
I rested every view's line at 0.9 VDD, which leaves 0.16 V of headroom at 1.62 V. c01 and c04 move by at most +-0.12 V inside their range. A single line of a05 or n07 moves up by 0.71 V and 0.92 V at full input (tenth of that: 0.07, 0.09 V).
The one completed deck (a05, fs/125/1.62, the only a05 run): at 0.36 V step the sampled difference loses 172 mV during the hold, gain 0.82 at the sampling instant already. (Output was printed, not saved; deck: `droop_a05_fs_125_1.62.sp`.)
n07 was not simulated; the same range argument applies. A line resting low with a PMOS-input comparator would fit: a first probe (4 sizes besides the smallest) gave 2.6 to 3.4 ns decisions at ss/-40/1.62, 4 nV, against 1.2 ns for the NMOS-input one, so t_bit 1.7 to 2.1 times as long. I have not designed it.
Their accuracy rows came from the behavioural model, which has no line-range limit, so they say nothing about this.

## 3. LSB rules for c01 and c04 (t_bit at the smallest LSB each rule uses; droop NOT included)
Rules fixed before the runs (`amend2.py`): 14 corners (tt/27/1.8, ss/-40/1.62, ff/-40/1.95, ff/125/1.95, five processes at 125 C and 1.62, 1.98 V), 48 sequences, 2 tile seeds; then 4 draws (192 sequences) at each design and rule's lowest-SNR corner.
fixed4 = YLSB 4 for every tile and pass: no range bank, no multiplier. A / B / TOPS/W: TOPS at 256 x 256, TOPS in 100 mm2 (inclusive), TOPS per W with the reference buffers (7.5 W for c01_A; each design's own value).
The smallest overdrives of the real and pow2 rules (2.6 to 4 nV) lie below the simulated 4 nV: the late slope is continued (measured constant to 2 nV at three corners).
| design | LSB rule | incl. mm2 | ss/-40/1.62: A / B / TOPS/W | tt/27/1.8: A / B / TOPS/W | fs/125/1.62: SNR dB, D | lowest SNR (corner) | max D | max clip | fails without droop | 4 draws at the lowest-SNR corner: D, s.e., t rule, SNR |
|---|---|---|---|---|---|---|---|---|---|---|
| c01_A | real | 33.4 | 30.5 / 91 / 2.2 | 62.3 / 187 / 2.7 | 28.9, 0.0227 | 28.5 (sf/125/1.62) | 0.0244 | 0.0002 | none | 0.0275, 0.0044, PASS, 28.5 |
| c01_A | pow2 | 30.3 | 30.9 / 102 / 2.3 | 62.3 / 205 / 2.7 | 28.7, 0.0195 | 28.4 (sf/125/1.62) | 0.0230 | 0.0000 | none | 0.0272, 0.0044, PASS, 28.3 |
| c01_A | fixed4 | 27.0 | 31.7 / 118 / 2.3 | 62.3 / 231 / 2.7 | 26.8, 0.0239 | 26.6 (sf/125/1.62) | 0.0289 | 0.0000 | none | 0.0328, 0.0056, UNRESOLVED, 26.5 |
| c01_B | real | 30.1 | 29.2 / 97 / 2.9 | 64.1 / 213 / 4.0 | 27.5, 0.0259 | 27.0 (sf/125/1.62) | 0.0279 | 0.0002 | none | 0.0342, 0.0043, UNRESOLVED, 26.9 |
| c01_B | pow2 | 27.0 | 29.6 / 109 / 2.9 | 64.1 / 237 / 4.0 | 27.3, 0.0264 | 26.9 (sf/125/1.62) | 0.0348 | 0.0000 | none | 0.0353, 0.0045, UNRESOLVED, 26.8 |
| c01_B | fixed4 | 23.6 | 31.9 / 135 / 3.0 | 64.1 / 272 / 4.0 | 25.9, 0.0352 | 25.5 (sf/125/1.62) | 0.0356 | 0.0000 | tt/125/1.62, ss/125/1.62, ff/125/1.62, sf/125/1.62, fs/125/1.62 | 0.0395, 0.0050, UNRESOLVED, 25.5 FAIL |
| c01_nr128 | real | 20.2 | 30.2 / 150 / 3.0 | 67.2 / 333 / 4.3 | 27.5, 0.0267 | 27.0 (sf/125/1.62) | 0.0327 | 0.0002 | none | 0.0393, 0.0038, UNRESOLVED, 27.0 |
| c01_nr128 | pow2 | 18.7 | 31.0 / 166 / 3.0 | 67.2 / 360 / 4.3 | 27.4, 0.0307 | 26.9 (sf/125/1.62) | 0.0355 | 0.0000 | none | 0.0390, 0.0051, UNRESOLVED, 26.9 |
| c01_nr128 | fixed4 | 16.9 | 32.1 / 190 / 3.1 | 67.2 / 397 / 4.3 | 26.7, 0.0303 | 26.3 (sf/125/1.62) | 0.0382 | 0.0000 | none | 0.0437, 0.0046, UNRESOLVED, 26.3 |
| c04_A | real | 48.0 | 30.5 / 64 / 1.6 | 63.4 / 132 / 1.9 | 28.8, 0.0231 | 28.5 (sf/125/1.62) | 0.0256 | 0.0002 | none | 0.0303, 0.0015, PASS, 28.4 |
| c04_A | pow2 | 43.4 | 30.9 / 71 / 1.6 | 63.4 / 146 / 1.9 | 28.6, 0.0220 | 28.3 (sf/125/1.62) | 0.0303 | 0.0000 | none | 0.0308, 0.0023, PASS, 28.2 |
| c04_A | fixed4 | 38.2 | 32.4 / 85 / 1.6 | 63.4 / 166 / 1.9 | 26.8, 0.0340 | 26.5 (sf/125/1.62) | 0.0370 | 0.0000 | none | 0.0346, 0.0020, PASS, 26.5 |
| c04_B | real | 43.9 | 29.2 / 67 / 1.9 | 63.7 / 145 / 2.6 | 27.5, 0.0293 | 27.0 (sf/125/1.62) | 0.0341 | 0.0002 | none | 0.0342, 0.0011, PASS, 26.9 |
| c04_B | pow2 | 39.4 | 29.6 / 75 / 1.9 | 63.7 / 162 / 2.6 | 27.3, 0.0290 | 26.8 (sf/125/1.62) | 0.0308 | 0.0000 | none | 0.0368, 0.0024, UNRESOLVED, 26.8 |
| c04_B | fixed4 | 34.2 | 31.9 / 93 / 2.0 | 63.7 / 186 / 2.6 | 25.9, 0.0313 | 25.5 (sf/125/1.62) | 0.0402 | 0.0000 | tt/125/1.62, ss/125/1.62, ff/125/1.62, sf/125/1.62, fs/125/1.62 | 0.0416, 0.0026, UNRESOLVED, 25.5 FAIL |
- Your checks agree: pow2 28.4 dB at sf/125 (you 28.3), fixed4 26.6 at sf/125 for c01_A (you 26.6). Fixed 2 and 1.66 were not run by me.
- fixed4 passes the rows at all 14 corners for c01_A and c04_A and for c01_nr128 at 48 sequences. In the 4-draw check c01_A is 0.0328 +- 0.0056 (UNRESOLVED by the t rule, mean passes, 26.5 dB), c04_A 0.0346 +- 0.0020 (PASS, 26.5 dB) and c01_nr128 fails the mean (0.0437). c01_B and c04_B fail the 26 dB row.
- For c01_A its B at ss/-40 is 118 against 102 for pow2 (+16 %) and 91 for real (+30 %), part of it from the larger LSB (shorter t_bit), but its margin is 0.4 to 0.5 dB before droop, and at fs/125 it has only the 0.09 mV computed above.
- c01_nr128 stays UNRESOLVED under pow2 (0.0390 +- 0.0051); record.md's and amendment.md's "best B" is therefore not a pass and, before droop is measured, not a claim.

## Status
c01_A with the pow2 rule is the only design I would put forward, and it is NOT passed at fs/125 until droop is measured. Nothing in a05 or n07 can be used. c04 has the same open droop question.
