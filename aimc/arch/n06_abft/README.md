# n06_abft: Checksum-protected tile

**Status: NOT MEASURED (family stopped).** TOPS in 100 mm2 / TOPS at 256 x 256 (typical, sky130): -.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** Convert fast and check; convert again if wrong.

**Why it stopped, or why it won.** Family stopped; its nbit escapes the accuracy guard.

**Worth borrowing.** Detect column-local errors with a row sum.

View: [`n06_abft.va`](n06_abft.va)

Evidence: `study/current_domain`. Log items: 13 in [`docs/log/ASK.md`](../../docs/log/ASK.md). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
