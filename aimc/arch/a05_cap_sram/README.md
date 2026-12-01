# a05_cap_sram: Charge, bit-serial

**Status: NOT SIZED ON ASAP7.** TOPS in 100 mm2 / TOPS at 256 x 256 (ASAP7, typical): not sized on ASAP7.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** Verma-style switched capacitor cells, one bit at a time.

**Why it stopped, or why it won.** Bit-serial needs four passes.

**Worth borrowing.** The charge cell that c01 improves.

View: [`a05_cap_sram.va`](a05_cap_sram.va)

Evidence: `experiments/accuracy_floor` (behavioural, shipped parameters). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
