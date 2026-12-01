# c03_log_ramp: Logarithmic codes on a ramp

**Status: NOT MEASURED.** TOPS in 100 mm2 / TOPS at 256 x 256 (typical, sky130): -.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** Multiply as an addition of exponents, in time.

**Why it stopped, or why it won.** Its pins take log codes, so the exact-codes reference cannot be computed; it has no accuracy floor.

**Worth borrowing.** Exponent addition as a multiply.

View: [`c03_log_ramp.va`](c03_log_ramp.va)

Evidence: `study/time_domain` (no accuracy). Log items: 9, 20 in [`docs/log/ASK.md`](../../docs/log/ASK.md). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
