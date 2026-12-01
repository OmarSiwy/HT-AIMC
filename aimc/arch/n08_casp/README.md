# n08_casp: Calibrated analog systolic pipeline

**Status: PASSES (fixed YLSB = 4).** TOPS in 100 mm2 / TOPS at 256 x 256 (typical, sky130): 18 / 60.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** n04 and n01 together, with a reference column.

**Why it stopped, or why it won.** The digital tree is 67 % of the tile.

**Worth borrowing.** A reference column for background gain calibration.

View: [`n08_casp.va`](n08_casp.va)

Evidence: `study/charge_pipe`. Log items: 15 in [`docs/log/ASK.md`](../../docs/log/ASK.md). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
