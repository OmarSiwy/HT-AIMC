# x_splitdomain_hysa: SplitDomain-HySA (Gemini document)

Not a design of this project: proposed in an AI-written survey ([docs/reference](../../docs/reference)), kept so its idea stays findable.

**Status: NOT OURS, not evaluated.** TOPS in 100 mm2 / TOPS at 256 x 256 (typical, sky130): -.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** Digital MSBs on a bonded logic die, analog LSBs on the other.

**Why it stopped, or why it won.** 3D bonding is an application here, not a design input; on one die this is n04 and n08.

**Worth borrowing.** The split, and the bonding as a way to pay for the digital half.

Evidence: `docs/notes/application_3d.md`. Log items: 25, 26 in [`docs/log/ASK.md`](../../docs/log/ASK.md). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
