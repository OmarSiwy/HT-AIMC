# 1. The problem, and how tiles are compared

**What a tile does.** One `256 x 256` matrix times a vector: 256 six-bit inputs, 4-bit signed weights, 256 outputs.

**Passes.** A small trained transformer (113,664 parameters, 13 matrices, character text) runs with every product computed by the tile. Three rows must hold (`experiments/accuracy_floor/spec.toml`): added loss D <= 0.05 nat with a 20 % margin (0.04), clipped output codes <= 2 %, and the worst of the 13 layers at 26 dB or better. Six bits were chosen because eight bits gain only 0.025 to 0.031 nat and four and five lose 0.47 and 0.10.

**Ranking.** TOPS in 100 mm2 of inclusive area first, TOPS at 256 x 256 second, TOPS/W third, each inside a 10 % band: a small tile can be repeated to fill the same silicon.

**Inclusive area, every tile, the same eight lines:** weight storage; multiply elements and lines; row and input drivers and DAC; converters, comparators, references; range control; pass recombination and block adders; calibration and timing; routing overhead. A line left out must be estimated and shown. A number without all eight is not a tile area.

**What ASAP7 does and does not have.** It has TT, SS, FF device models at 0.7 V and standard cells. It has no MIM or resistors, no mismatch data, no SF or FS corners, no SRAM compiler. Capacitors here are MOS gate capacitors; matching is assumed ([02](02-winner.md#what-is-not-known)).

**Easy to get wrong.** Passes cost throughput directly. Ideal output scales hide a converter that cannot be built. **Every sampled node carries kT/C.** A single typical number flatters both sides: analog is pinned by the slow corner, digital by clock and leakage.
