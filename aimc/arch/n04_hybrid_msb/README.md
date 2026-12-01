# n04_hybrid_msb: Digital MSB, analog LSB

**Status: PASSES (fixed YLSB = 4).** TOPS in 100 mm2 / TOPS at 256 x 256 (typical, sky130): 11 / 8.7.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** Weight bit 2 digital, bits 1 and 0 in charge.

**Why it stopped, or why it won.** The converter interleaves poorly and the digital part is 53 % of the tile.

**Worth borrowing.** Keep the top weight bit out of the analog noise.

View: [`n04_hybrid_msb.va`](n04_hybrid_msb.va)

Evidence: `study/charge_pipe`. Log items: 13, 15 in [`docs/log/ASK.md`](../../docs/log/ASK.md). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
