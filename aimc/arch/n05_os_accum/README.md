# n05_os_accum: Output-stationary accumulator

**Status: NOT MEASURED (family stopped).** TOPS in 100 mm2 / TOPS at 256 x 256 (typical, sky130): -.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** Short sub-arrays take turns on one integrator per column.

**Why it stopped, or why it won.** Family stopped.

**Worth borrowing.** Take turns: less line per read.

View: [`n05_os_accum.va`](n05_os_accum.va)

Evidence: `study/current_domain`. Log items: 13 in [`docs/log/ASK.md`](../../docs/log/ASK.md). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
