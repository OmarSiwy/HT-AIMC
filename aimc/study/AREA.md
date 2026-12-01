# Throughput is compared at equal area (user, 2026-12-01: "When we compare TOPS, we compare them at the same area usage")

Metric 1 = TOPS at equal silicon area = TOPS/mm2 of the whole 256 x 256 tile, at the same corner (process, temperature; digital liberty at the nearest VDD, named).
It merges the old priorities 1 and 2. A beats B if more than 10 % ahead; inside the band, TOPS/W decides. Accuracy rows unchanged (a tile that fails one is not ranked).
TOPS at the fixed shape is still reported, but ranks nothing.

## What every area must contain (digital and analog alike). State each: included / estimated (method) / missing
1. Weight storage (bits, cell, per weight). 2. Multiply elements and lines. 3. Row and input drivers, DAC or input registers.
4. Converters or adders, comparators, references, bias. The CDAC or ramp reference buffer is sized, not ideal.
5. Range control: `floor.py` uses a different real-valued YLSB for each tile instance and pass, so a real tile needs either a programmable converter range or a digital
   multiplier on its codes (or a power-of-two LSB, which must be re-run for accuracy: it changed a10's D from 0.012 to 0.073).
6. Recombination of passes (adder + register per output) and the adders that join the K/NR blocks of one column. Pipelined to the tile's rate.
7. Calibration, trim, timing, clock generation and distribution. 8. Routing and density: standard cells at 0.70 for everyone (a different value is argued in writing),
   analog blocks at the utilisation stated, plus overhead.
Anything `missing` is estimated and added, with the estimate shown, so the headline number is the inclusive one. The bare-cell number may be shown next to it.

## For the digital family
The bar is the digital tile with the highest TOPS/mm2 at each corner (not the fastest), re-optimised for that objective within the sweep's honest effort: same generator, same 5 seeds. State what was not tried.
Compare inclusive areas at each corner.
