# x_wavecharge_sa: WaveCharge-SA

Not a design of this project: a proposed tile, kept so its idea stays findable.

**Status: PROPOSED TILE, not sized.** TOPS in 100 mm2 / TOPS at 256 x 256 (ASAP7, typical): not sized on ASAP7.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** Partial sums pass through track-and-hold stages between sub-arrays; converters only at the bottom.

**Why it stopped, or why it won.** Needs a hold stage at every segment; on this kit 20 fF holds carry several converter steps of kT/C. A pair of lines reaches the same goal with no stage.

**Worth borrowing.** The goal: one converter for many rows. c05 reaches it with two lines and no stage.

Evidence: `docs/architecture/07-prior-art.md`. Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
