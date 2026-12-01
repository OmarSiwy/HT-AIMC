# n07_cap_bp_pipe: Charge, bit-parallel, pipelined

**Status: NOT SIZED ON ASAP7.** TOPS in 100 mm2 / TOPS at 256 x 256 (ASAP7, typical): not sized on ASAP7.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** 4-bit row DACs on metal capacitors, two banks.

**Why it stopped, or why it won.** Needs four passes and a very wide output range.

**Worth borrowing.** A bank swap to hide the conversion.

View: [`n07_cap_bp_pipe.va`](n07_cap_bp_pipe.va)

Evidence: `experiments/accuracy_floor` (behavioural, shipped parameters). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
