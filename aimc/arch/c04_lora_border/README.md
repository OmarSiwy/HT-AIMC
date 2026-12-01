# c04_lora_border: Resident base + low-rank border

**Status: NOT SIZED ON ASAP7.** TOPS in 100 mm2 / TOPS at 256 x 256 (ASAP7, typical): not sized on ASAP7.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** The shared weights stay in the c01 array; a small rewritable border adds a per-user change.

**Why it stopped, or why it won.** Same converter as c01; the low-rank part was never exercised.

**Worth borrowing.** Write once, rewrite only the border.

View: [`c04_lora_border.va`](c04_lora_border.va)

Evidence: `experiments/accuracy_floor`. Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
