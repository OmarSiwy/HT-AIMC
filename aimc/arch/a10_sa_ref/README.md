# a10_sa_ref: Digital systolic array

**Status: exact (bar).** TOPS in 100 mm2 / TOPS at 256 x 256 (typical, sky130): 9 / 16.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** Weight-stationary systolic array: partial sums travel down.

**Why it stopped, or why it won.** The shift-only output needs a bias constant that is not in its area, so the 2-pass figure is not valid.

**Worth borrowing.** The systolic partial-sum bus (n01 tries it in charge).

View: [`a10_sa_ref.va`](a10_sa_ref.va)

Evidence: `study/digital`. Log items: 10, 18 in [`docs/log/ASK.md`](../../docs/log/ASK.md). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
