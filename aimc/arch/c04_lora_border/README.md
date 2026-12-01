# c04_lora_border: Resident base + low-rank border

**Status: expected to FAIL (same converter as c01; not run with sampling noise).** TOPS in 100 mm2 / TOPS at 256 x 256 (typical, sky130): 76-162 / 32-64.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** The shared weights stay in the c01 array; a small rewritable border adds a per-user change.

**Why it stopped, or why it won.** Same noise as c01; the low-rank part was zero in the floor, so its border was never exercised.

**Worth borrowing.** Write once, rewrite only the border.

View: [`c04_lora_border.va`](c04_lora_border.va)

Evidence: `study/charge_static`. Log items: 14, 21 in [`docs/log/ASK.md`](../../docs/log/ASK.md). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
