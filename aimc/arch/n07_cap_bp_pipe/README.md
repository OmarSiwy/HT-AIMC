# n07_cap_bp_pipe: Charge, bit-parallel, pipelined

**Status: WITHDRAWN.** TOPS in 100 mm2 / TOPS at 256 x 256 (typical, sky130): 15 / 4.35.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** 4-bit row DACs on metal capacitors, two banks.

**Why it stopped, or why it won.** Lines rise above the rail at full input; needs 4 passes and a 200:1 output range.

**Worth borrowing.** A bank swap to hide the conversion.

View: [`n07_cap_bp_pipe.va`](n07_cap_bp_pipe.va)

Evidence: `study/charge_static`. Log items: 14, 21 in [`docs/log/ASK.md`](../../docs/log/ASK.md). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
