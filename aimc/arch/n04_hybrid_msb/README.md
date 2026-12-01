# n04_hybrid_msb: Digital MSB, analog LSB

**Status: NOT SIZED ON ASAP7.** TOPS in 100 mm2 / TOPS at 256 x 256 (ASAP7, typical): not sized on ASAP7.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** Weight bit 2 digital, bits 1 and 0 in charge.

**Why it stopped, or why it won.** The digital half was the tile on an older node; at 7 nm it is cheap.

**Worth borrowing.** Keep the top weight bit out of the analog noise.

View: [`n04_hybrid_msb.va`](n04_hybrid_msb.va)

Evidence: `experiments/accuracy_floor` (behavioural, shipped parameters). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
