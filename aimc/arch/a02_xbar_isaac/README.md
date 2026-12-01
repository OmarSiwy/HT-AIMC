# a02_xbar_isaac: Bit-serial crossbar, shared ADC

**Status: NOT SIZED ON ASAP7.** TOPS in 100 mm2 / TOPS at 256 x 256 (ASAP7, typical): not sized on ASAP7.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** ISAAC style.

**Why it stopped, or why it won.** No resistive device; bit-serial.

**Worth borrowing.** Flipped encoding to cut the code range.

View: [`a02_xbar_isaac.va`](a02_xbar_isaac.va)

Evidence: `experiments/accuracy_floor` (behavioural, shipped parameters). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
