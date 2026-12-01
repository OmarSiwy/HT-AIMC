# n01_ascpa: Analog systolic charge passing

**Status: PASSES (27.3 dB, noise calculated).** TOPS in 100 mm2 / TOPS at 256 x 256 (typical, sky130): 46 / 39.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** Each stage adds charge to a packet that hops to the next; one conversion per column at the end.

**Why it stopped, or why it won.** Cell and converter area: 49 % and 23 % of the tile. Two-pass mode fails. The capacitor spacing rule added 17 %.

**Worth borrowing.** Holds that swallow their own kT/C; signed charge without a dummy.

View: [`n01_ascpa.va`](n01_ascpa.va)

Evidence: `study/charge_pipe`. Log items: 13, 15 in [`docs/log/ASK.md`](../../docs/log/ASK.md). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
