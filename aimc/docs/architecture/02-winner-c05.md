# 2. The winner: c05_pair32

![block diagram](figures/c05_block.svg)

## Data path, one 64-row block, one column
1. **Input.** A 6-bit word is sent whole: sign and 5-bit magnitude (format Q5). The row decoder connects the row's pair of wires, `+|x|` and `-|x|`, to one of 31 shared analog levels. The bus is per tile, so the level circuits are shared by every row.
2. **Cell.** `|w|` (0 to 7) unit capacitors between the line and the row wire that `sign(x) XOR sign(w)` selects. Weight bits are stored in the cell. The charge put on the line is `x * w` times one unit.
3. **Line.** 32 rows charge-share onto line A, the other 32 onto line B with **opposite polarity**, so `A - B` is the sum over all 64 rows. Neither line is a dummy.
4. **Sample.** Each line is sampled on its own small node per interleaved converter (8 per line). This is where the important noise enters.
5. **Convert.** One 8-bit SAR per channel compares the two nodes. The output range is a power of two per block: a shift, not a multiplier.
6. **Recombine.** Four blocks (256 rows) are added digitally. There is one pass, so no weighting of passes.

## Numbers and where they come from
| Quantity | Value | Kind and source |
|---|---|---|
| Passes per 6-bit word | 1 | [sim] row driver at transistor level, five corners: `study/sota/digit/rowdac.py`; accuracy [2nd] (`study/sota/digit` verdicts rerun by the orchestrator) |
| Product unit on a line | 268 uV (8-step unit) | [derived] `v_ref c_u / (32 C_line)`, `study/sota/pair.py` |
| Noise of one conversion | 379 uV = 1.41 units at 398 K | line kT/C 82 uV per line, sampling 213 uV per node, comparator 198 uV; [model], the sampling part [2nd] |
| Limit | about 1.64 units | [model] `study/sota/wave` |
| Accuracy | 27.4 dB worst layer, D 0.028 | [model] `study/sota/pair.py`, 192 x 4; sota-wave's floor: 27.7 / 27.8 dB at sf / fs 125 C for the two-pass pair |
| TOPS, TOPS in 100 mm2, TOPS/W | 124.6 / 294 / 1.65 (typ) | A, B from one pass with a simulated bus (31 followers at 4 mA) [sim, 43.0 mm2], area reduced to c01-like (R1 is 30.7 against 31.3) [derived]; **combination not simulated** |
| Cheaper drivers (31 x 2 mA, reset 150 ps longer) | 109 / 280 / 2.4 | same |
| Comparator | hn40-class, 153 uV (tt), 198 uV (sf/125) | [sim] linear time-varying noise analysis on the transistor deck (`study/topology/results/c01`, unreported). The method agrees with ngspice transient-noise Monte Carlo for a larger comparator: 203 +- 10 against 210 uV (tt) and 262 +- 13 against 270 (sf/125). hn40 itself was not cross-checked; its untrimmed offset is 3.2 mV |

![where the noise goes](figures/noise_budget.svg)

## What is not known
- **Swing.** A 32-row line moves 0.22 V at the largest range and about 0.16 V is free at c01's resting level on sky130. Either the rest level moves or the largest-range tiles run at a lower supply to the level bus. [not simulated]
- **Droop [sim, c01's lines and samplers, 125 C, 10 of 12 corners finished].** The longest hold of the line and of the sampled node against the dummy path: at fs/125/1.62 the level-dependent error reaches 763 uV at full scale (159 uV rms, gain error 0.31 %),
  at ff/125/1.62 343 uV (74 uV rms), at sf/125/1.62 64 uV (15 uV rms), at tt/27 nothing. c01's LSB is 266 uV. Two of the hot slow/fast combinations did not complete. **c05's accuracy number leaves droop out**; its unit is larger (268 uV), so the same volts matter less,
  but fs/125 is the corner to run first. Source: `study/topology/results/c01/droop.json`, written by an agent that was stopped before it reported.
- **Sampling-switch mismatch [sim].** The opening step of one sampler differs by 140 to 200 uV (one sigma) between devices and a reset switch by about 50 to 80 uV. If that is not trimmed per channel, the tile fails outright:
  c01 with it left outside the trim has D 0.048 to 0.066 (`study/topology` variant p4). c05 has 8192 channel nodes that each need an offset trim to about 66 uV. **This is the assumption the result depends on most.**
- **Row-driver power.** 29 to 58 W for 256 x 256 with the simplest follower [sim]. It is the largest power block and the least designed.
- **Offset, reference, mismatch of the line pair, injection of the sampling switch** are assumptions (0.3 to 0.8 % unit mismatch, 66 uV offset). The tile fails above 5 % unit mismatch and about 3.6 LSB offset [model].
- **The cell.** 43 um2 from 48 transistors at 0.85 um2 each [derived]. No layout exists.
- **Corners.** Accuracy of the combination was run at one process corner set; the 60-corner spec is not.
