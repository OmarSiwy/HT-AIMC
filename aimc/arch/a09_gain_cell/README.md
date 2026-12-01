# a09_gain_cell: eDRAM gain cell

**Status: NOT SIZED ON ASAP7.** TOPS in 100 mm2 / TOPS at 256 x 256 (ASAP7, typical): not sized on ASAP7.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** A stored voltage sets the read current.

**Why it stopped, or why it won.** Retention at 125 C is short.

**Worth borrowing.** Rewritable dense weights.

View: [`a09_gain_cell.va`](a09_gain_cell.va)

Evidence: `experiments/accuracy_floor` (behavioural, shipped parameters). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
