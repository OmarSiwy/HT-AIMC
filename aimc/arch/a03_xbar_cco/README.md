# a03_xbar_cco: PWM crossbar, oscillator ADC

**Status: NOT MEASURED.** TOPS in 100 mm2 / TOPS at 256 x 256 (typical, sky130): -.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** HERMES style.

**Why it stopped, or why it won.** A 309 ns issue interval in phase 1.

**Worth borrowing.** Counting as a converter.

View: [`a03_xbar_cco.va`](a03_xbar_cco.va)

Evidence: `study/phase1`. Log items: 9, 13 in [`docs/log/ASK.md`](../../docs/log/ASK.md). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
