# c01p_onepass: One pass per word on one tall line

**Status: SUPERSEDED.** TOPS in 100 mm2 / TOPS at 256 x 256 (ASAP7, typical): 12,200 / 822.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** One 64-row line against a dummy line, one pass.

**Why it stopped, or why it won.** The dummy line carries no signal and costs capacitor and noise.

**Worth borrowing.** One pass per word, the 31-level row DAC.

View: [`c01p_onepass.va`](c01p_onepass.va)

Evidence: `experiments/asap7/compare7.py`. Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
