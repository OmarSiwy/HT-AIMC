# d01_dig_tree: Digital adder tree, 3-bit slices

**Status: exact (bar).** TOPS in 100 mm2 / TOPS at 256 x 256 (typical, sky130): 34 / 48.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** One 4 x 4 multiplier per weight, carry-save tree.

**Why it stopped, or why it won.** Two passes for a 6-bit word; the native 6-bit tile is better.

**Worth borrowing.** Carry-save per stage.

View: [`d01_dig_tree.va`](d01_dig_tree.va)

Evidence: `study/digital`. Log items: 10, 16, 18 in [`docs/log/ASK.md`](../../docs/log/ASK.md). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
