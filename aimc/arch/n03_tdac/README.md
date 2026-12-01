# n03_tdac: Time-domain accumulation chain

**Status: PASSES at 48 sequences (3 sizings).** TOPS in 100 mm2 / TOPS at 256 x 256 (typical, sky130): 18 / 22.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** Edges race through programmable delays; the TDC measures the difference.

**Why it stopped, or why it won.** The edge spread grows as sqrt(rows), so the next vector waits.

**Worth borrowing.** Nothing analog but edges; improves with the gate delay.

View: [`n03_tdac.va`](n03_tdac.va)

Evidence: `study/time_domain`. Log items: 20 in [`docs/log/ASK.md`](../../docs/log/ASK.md). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
