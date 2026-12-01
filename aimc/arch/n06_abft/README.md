# n06_abft: Checksum-protected tile

**Status: NOT SIZED ON ASAP7.** TOPS in 100 mm2 / TOPS at 256 x 256 (ASAP7, typical): not sized on ASAP7.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** Convert fast and check; convert again if wrong.

**Why it stopped, or why it won.** A current array that converts twice.

**Worth borrowing.** Detect column-local errors with a row sum.

View: [`n06_abft.va`](n06_abft.va)

Evidence: `experiments/accuracy_floor` (behavioural, shipped parameters). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
