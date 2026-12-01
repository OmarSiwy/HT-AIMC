# n05_os_accum: Output-stationary accumulator

**Status: NOT SIZED ON ASAP7.** TOPS in 100 mm2 / TOPS at 256 x 256 (ASAP7, typical): not sized on ASAP7.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** Short sub-arrays take turns on one integrator per column.

**Why it stopped, or why it won.** A current array with an integrator per column.

**Worth borrowing.** Take turns: less line per read.

View: [`n05_os_accum.va`](n05_os_accum.va)

Evidence: `experiments/accuracy_floor` (behavioural, shipped parameters). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
