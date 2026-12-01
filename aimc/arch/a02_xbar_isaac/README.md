# a02_xbar_isaac: Bit-serial crossbar, shared ADC

**Status: NOT MEASURED.** TOPS in 100 mm2 / TOPS at 256 x 256 (typical, sky130): -.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** ISAAC style.

**Why it stopped, or why it won.** Fails D in phase 1; family stopped.

**Worth borrowing.** Flipped encoding to cut the code range.

View: [`a02_xbar_isaac.va`](a02_xbar_isaac.va)

Evidence: `study/phase1`. Log items: 9, 13 in [`docs/log/ASK.md`](../../docs/log/ASK.md). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
