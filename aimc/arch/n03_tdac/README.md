# n03_tdac: Time-domain accumulation chain

**Status: NOT SIZED ON ASAP7.** TOPS in 100 mm2 / TOPS at 256 x 256 (ASAP7, typical): not sized on ASAP7.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** Edges race through programmable delays; the TDC measures the difference.

**Why it stopped, or why it won.** The edge spread grows as sqrt(rows), so the next vector waits for it.

**Worth borrowing.** Nothing analog but edges; improves with the gate delay.

View: [`n03_tdac.va`](n03_tdac.va)

Evidence: `experiments/accuracy_floor` (behavioural, shipped parameters). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
