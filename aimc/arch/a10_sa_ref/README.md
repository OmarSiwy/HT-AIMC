# a10_sa_ref: Digital systolic array

**Status: BASELINE.** TOPS in 100 mm2 / TOPS at 256 x 256 (ASAP7, typical): not sized on ASAP7.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** Weight-stationary systolic array: partial sums travel down.

**Why it stopped, or why it won.** Slower than the native 6-bit tile.

**Worth borrowing.** The systolic partial-sum bus (n01 tries it in charge).

View: [`a10_sa_ref.va`](a10_sa_ref.va)

Evidence: `experiments/asap7/digital`. Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
