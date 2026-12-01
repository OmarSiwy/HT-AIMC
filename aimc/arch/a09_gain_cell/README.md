# a09_gain_cell: eDRAM gain cell

**Status: NOT MEASURED.** TOPS in 100 mm2 / TOPS at 256 x 256 (typical, sky130): -.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** A stored voltage sets the read current.

**Why it stopped, or why it won.** Retention of 0.1 to 2.7 us at 125 C; no DRAM capacitor in the kit.

**Worth borrowing.** Rewritable dense weights.

View: [`a09_gain_cell.va`](a09_gain_cell.va)

Evidence: `study/phase1`, `study/sota/lit`. Log items: 9, 26 in [`docs/log/ASK.md`](../../docs/log/ASK.md). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
