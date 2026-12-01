# c06_pair64: Pair of 64-row lines, one pass per word

**Status: WINNER (provisional).** TOPS in 100 mm2 / TOPS at 256 x 256 (ASAP7, typical): 38,600 / 822 (slow 24,800 / 529, fast 42,300 / 898).

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** c01's charge cell with the whole 6-bit word in one pass and two 64-row lines of opposite sign on the two inputs of one converter. MOS cell capacitors. No dummy line.

**Why it stopped, or why it won.** Beats the strongest digital tile by 51 % typical, 20 % slow, 49 % fast in TOPS in 100 mm2, passing accuracy with every noise counted (D 0.031, 28.4 dB). It loses if capacitor density is halved. See [the winner page](../../docs/architecture/02-winner.md).

**Worth borrowing.** All of it: start here.

View: [`c06_pair64.va`](c06_pair64.va)

Evidence: `experiments/asap7/compare7.py`, `winner_acc.py`, `comparator7.py`; `experiments/charge_cell/pair.py`. Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
