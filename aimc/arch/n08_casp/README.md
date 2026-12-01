# n08_casp: Calibrated analog systolic pipeline

**Status: NOT SIZED ON ASAP7.** TOPS in 100 mm2 / TOPS at 256 x 256 (ASAP7, typical): not sized on ASAP7.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** n04 and n01 together, with a reference column.

**Why it stopped, or why it won.** The digital half was the tile on an older node; at 7 nm it is cheap.

**Worth borrowing.** A reference column for background gain calibration.

View: [`n08_casp.va`](n08_casp.va)

Evidence: `experiments/accuracy_floor` (behavioural, shipped parameters). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
