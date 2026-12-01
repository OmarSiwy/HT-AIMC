# x_harmonic_tdc_pipe: Harmonic-TDC-Pipe

Not a design of this project: a proposed tile, kept so its idea stays findable.

**Status: PROPOSED TILE, not sized.** TOPS in 100 mm2 / TOPS at 256 x 256 (ASAP7, typical): not sized on ASAP7.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** Two radix-16 pulse rails at once, time-domain between layers.

**Why it stopped, or why it won.** Two radix-16 rails at once; the idea of sending both digits at once became one pass per word. The accuracy floor checks codes at every layer, so layer-to-layer analog chaining cannot be measured by it.

**Worth borrowing.** Both digits of a word at once: that idea became one pass.

Evidence: `docs/architecture/07-prior-art.md`. Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
