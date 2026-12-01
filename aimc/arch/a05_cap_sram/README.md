# a05_cap_sram: Charge, bit-serial

**Status: WITHDRAWN.** TOPS in 100 mm2 / TOPS at 256 x 256 (typical, sky130): 3.5 / 1.06.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** Verma-style switched capacitor cells, one bit at a time.

**Why it stopped, or why it won.** Four passes; lines rise above the rail.

**Worth borrowing.** The charge cell that c01 improves.

View: [`a05_cap_sram.va`](a05_cap_sram.va)

Evidence: `study/charge_static`. Log items: 14, 21 in [`docs/log/ASK.md`](../../docs/log/ASK.md). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
