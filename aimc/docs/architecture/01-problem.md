# 1. The problem, and how tiles are compared

**What a tile does.** One `256 x 256` matrix times a vector: 256 six-bit inputs, 4-bit signed weights, 256 outputs. Bigger matrices are tiled.

**What "passes" means.** A tiny trained transformer (113,664 parameters, 13 weight matrices, character text) runs with every matrix product computed by the tile's own event code (compiled to C, equal to VerA and to the Python interpreter on 22 of 22 views [2nd]). Three rows must hold at every corner (`study/phase1/spec.toml`, frozen):
- loss added over exact arithmetic on the same codes **D <= 0.05 nat with a 20 % margin, so <= 0.04** (mean of 4 draws, 192 sequences);
- output codes at the converter limits **<= 2 %** (margin: 1.6 %);
- **worst of the 13 layers >= 26 dB** signal to error (26.1 with margin).

Six bits were chosen because eight bits are better by only 0.025 to 0.031 nat in all six training seeds [model], and 4 and 5 bits cost 0.47 and 0.10.

**What ranks.** The user's order: **TOPS in 100 mm2** of inclusive area first, TOPS at 256 x 256 second, TOPS/W third, each within a 10 % band. Reason: a small tile can be repeated to fill the same silicon, so a tile that is 3 times smaller and half as fast wins. Inclusive means converters, drivers, references, recombination, block adders, range control and calibration ([`docs/method/AREA.md`](../method/AREA.md)).

**What is easy to get wrong.**
- **Pins fix the format.** A tile that needs two passes per word has half the throughput of the same tile in one pass: that factor of two decided the project.
- **Ideal output scales hide a converter that cannot be built.** A tile's output range differs per block; it must come from hardware (a power-of-two range, or one fixed scale), and its accuracy must be re-run with it.
- **Every sampled node carries kT/C.** A converter that samples a line onto its own small capacitor adds noise that a line model misses. It sank c01 (see [03](03-why-it-wins.md#5-count-every-sampled-node)).
- **The comparison is per corner.** Analog is pinned by slow, cold, low-voltage; digital by the same corner for speed and by fast, hot for power. A single typical number flatters both.
