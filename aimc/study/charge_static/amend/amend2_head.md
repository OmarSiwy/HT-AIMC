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
@@B@@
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
@@T@@
- Your checks agree: pow2 28.4 dB at sf/125 (you 28.3), fixed4 26.6 at sf/125 for c01_A (you 26.6). Fixed 2 and 1.66 were not run by me.
- fixed4 passes the rows at all 14 corners for c01_A and c04_A and for c01_nr128 at 48 sequences. In the 4-draw check c01_A is 0.0328 +- 0.0056 (UNRESOLVED by the t rule, mean passes, 26.5 dB), c04_A 0.0346 +- 0.0020 (PASS, 26.5 dB) and c01_nr128 fails the mean (0.0437). c01_B and c04_B fail the 26 dB row.
- For c01_A its B at ss/-40 is 118 against 102 for pow2 (+16 %) and 91 for real (+30 %), part of it from the larger LSB (shorter t_bit), but its margin is 0.4 to 0.5 dB before droop, and at fs/125 it has only the 0.09 mV computed above.
- c01_nr128 stays UNRESOLVED under pow2 (0.0390 +- 0.0051); record.md's and amendment.md's "best B" is therefore not a pass and, before droop is measured, not a claim.

## Status
c01_A with the pow2 rule is the only design I would put forward, and it is NOT passed at fs/125 until droop is measured. Nothing in a05 or n07 can be used. c04 has the same open droop question.
