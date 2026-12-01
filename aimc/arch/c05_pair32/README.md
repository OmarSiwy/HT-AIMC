# c05_pair32: Paired 32-row lines, one pass per word

**Status: PICK (provisional).** TOPS in 100 mm2 / TOPS at 256 x 256 (typical, sky130): 294 / 124.6 (stronger drivers), 280 / 109 (cheaper).

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** c01's charge cell with the whole 6-bit word in one pass, and each 64-row block as two 32-row lines of opposite sign on the two inputs of one converter. No dummy line.

**Why it stopped, or why it won.** Passes accuracy with every noise counted (27.4 dB, D 0.028). The level bus is the block that limits it: 29 to 58 W of followers. Everything else is in [the winner page](../../docs/architecture/02-winner-c05.md).

**Worth borrowing.** The pair of short lines and the one-pass word are each usable alone.

View: [`c05_pair32.va`](c05_pair32.va)

Evidence: VerA bench on this view: ideal 48 of 48 codes, typical 46 of 48 (two codes 1.8 LSB off, tolerance 1.5). TOPS/W printed by the bench uses typed energy constants; do not quote it. `study/sota/pair.py`, `study/sota/wave`, `study/sota/digit`, `study/asap7/tile7.py`. Log items: 31, 32, 33 in [`docs/log/ASK.md`](../../docs/log/ASK.md). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
