# x_wavecharge_sa: WaveCharge-SA (Gemini document)

Not a design of this project: proposed in an AI-written survey ([docs/reference](../../docs/reference)), kept so its idea stays findable.

**Status: NOT OURS, fails on sky130.** TOPS in 100 mm2 / TOPS at 256 x 256 (typical, sky130): 443 (upper bound) / 62.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** Partial sums pass through track-and-hold stages between sub-arrays; converters only at the bottom.

**Why it stopped, or why it won.** Its active stage follows 0.54 to 0.82 V against lines at 1.30 to 1.67 V; 20 fF holds carry about 2 converter steps of kT/C.

**Worth borrowing.** The goal: one converter for many rows. c05 reaches it with two lines and no stage.

Evidence: `study/sota/wave`, `docs/reference`. Log items: 26, 32 in [`docs/log/ASK.md`](../../docs/log/ASK.md). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
