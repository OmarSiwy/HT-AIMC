# d01_dig_tree: Digital adder tree, 3-bit slices

**Status: BASELINE.** TOPS in 100 mm2 / TOPS at 256 x 256 (ASAP7, typical): not sized on ASAP7.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** One multiplier per weight, carry-save tree.

**Why it stopped, or why it won.** Two passes for a 6-bit word; the native 6-bit tile is the bar.

**Worth borrowing.** Carry-save per stage.

View: [`d01_dig_tree.va`](d01_dig_tree.va)

Evidence: `experiments/asap7/digital`. Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
