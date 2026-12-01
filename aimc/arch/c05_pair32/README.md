# c05_pair32: Pair of 32-row lines, one pass per word

**Status: RUNNER-UP.** TOPS in 100 mm2 / TOPS at 256 x 256 (ASAP7, typical): 30,000 / 822.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** The same as c06 with lines of half the length. One converter per 64 rows.

**Why it stopped, or why it won.** More swing per unit, so it is the safer choice when the capacitor window is short; it needs twice the converters.

**Worth borrowing.** Use it when a 64-row line does not fit the window.

View: [`c05_pair32.va`](c05_pair32.va)

Evidence: `experiments/asap7/compare7.py`. VerA: ideal 48 of 48, noisy 46 of 48 (two codes 1.8 LSB off, tolerance 1.5). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
