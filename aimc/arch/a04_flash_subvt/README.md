# a04_flash_subvt: Subthreshold flash

**Status: FAILS in phase 1.** TOPS in 100 mm2 / TOPS at 256 x 256 (typical, sky130): -.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** Weight is a programmed threshold.

**Why it stopped, or why it won.** No flash library in the kit; fails D.

**Worth borrowing.** Nothing here.

View: [`a04_flash_subvt.va`](a04_flash_subvt.va)

Evidence: `study/phase1`. Log items: 9, 13 in [`docs/log/ASK.md`](../../docs/log/ASK.md). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
