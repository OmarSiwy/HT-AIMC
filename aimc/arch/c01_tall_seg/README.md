# c01_tall_seg: Tall segmented charge line

**Status: FAILS (24.0 dB).** TOPS in 100 mm2 / TOPS at 256 x 256 (typical, sky130): 205 / 62.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** Signed charge on one line from a complementary row pair; a cell is |w| unit capacitors; 4-bit weights in the cell; converter per 64-row segment.

**Why it stopped, or why it won.** The best analog tile until the converter's own sampling noise was counted (310 uV against a 160 uV unit). It also needs seven times the level-bus current assumed.

**Worth borrowing.** The cell, the power-of-two output range, statistical scaling.

View: [`c01_tall_seg.va`](c01_tall_seg.va)

Evidence: `study/charge_static` and its `amend/`; `study/topology`. Log items: 14, 17, 21, 23, 31, 32 in [`docs/log/ASK.md`](../../docs/log/ASK.md). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
