# c01p_onepass: One pass per word on one tall line

**Status: FAILS (about 24 dB).** TOPS in 100 mm2 / TOPS at 256 x 256 (typical, sky130): 290 / 125.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** c01 with a 31-level row DAC on a level bus: one pass for a 6-bit word instead of two.

**Why it stopped, or why it won.** Doubles throughput for free on c01, but keeps c01's sampling noise.

**Worth borrowing.** The input format and the row DAC. Everything except the line.

View: [`c01p_onepass.va`](c01p_onepass.va)

Evidence: `study/sota/digit` (patch, rowdac.py); verdicts rerun by the orchestrator. Log items: 31, 32 in [`docs/log/ASK.md`](../../docs/log/ASK.md). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
