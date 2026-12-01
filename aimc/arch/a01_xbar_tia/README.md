# a01_xbar_tia: Current crossbar, TIA, SAR

**Status: NOT MEASURED (family stopped).** TOPS in 100 mm2 / TOPS at 256 x 256 (typical, sky130): about 12, own figure, unchecked.

![block](block.svg)

The outlined block is the one that limits it (no outline: not established).

**What it is.** Resistive cells, amplitude inputs.

**Why it stopped, or why it won.** No RRAM or PCM in the kit; family stopped.

**Worth borrowing.** Everything that depends on a real resistive cell.

View: [`a01_xbar_tia.va`](a01_xbar_tia.va)

Evidence: `study/current_domain` (its author says use nothing). Log items: 13 in [`docs/log/ASK.md`](../../docs/log/ASK.md). Comparison with every other tile: [docs/architecture/04-alternatives.md](../../docs/architecture/04-alternatives.md).
