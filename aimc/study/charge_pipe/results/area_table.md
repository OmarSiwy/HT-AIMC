# Inclusive area (study/AREA.md). I included, E estimated. tt 27 C 1.8 V is the objective of the sweep; other corners read the same tile

| view      | point                        |    mm2 | TOPS tt | TOPS/mm2 tt/27/1.8 | TOPS/mm2 ss/-40/1.62 | TOPS/mm2 ss/125/1.62 | TOPS/mm2 ff/-40/1.95 | TOPS/mm2 ff/125/1.95 |
|---|---|---|---|---|---|---|---|---|
| n01       | NR 16, LSB rule calibrated per tile (needs scale, not counted), n_il 6, M 4 |  120.4 |    41.6 | 0.345 | 0.190 | 0.204 | 0.487 | 0.382 |
| n01       | NR 16, LSB rule fixed 4 units, n_il 6, M 4 |  120.4 |    44.1 | 0.366 | 0.198 | 0.217 | 0.515 | 0.408 |
| n01       | NR 32, LSB rule fixed 4 units, n_il 6, M 3 |   83.2 |    38.6 | 0.464 | 0.233 | 0.263 | 0.626 | 0.507 |
| n01       | NR 64, LSB rule fixed 4 units, n_il 5, M 3 |   64.8 |    29.4 | 0.454 | 0.279 | 0.306 | 0.563 | 0.485 |
| n01       | NR 16, fixed LSB, n_il 2, n_il 2, M 2 |   76.0 |    14.7 | 0.193 | 0.105 | 0.116 | 0.278 | 0.239 |
| n01       | NR 16, fixed LSB, n_il 4, n_il 4, M 3 |   98.2 |    29.4 | 0.299 | 0.162 | 0.179 | 0.430 | 0.369 |
| n01       | NR 16, fixed LSB, n_il 8, n_il 8, M 4 |  137.7 |    44.1 | 0.320 | 0.173 | 0.190 | 0.450 | 0.357 |
| n01       | NR 32, fixed LSB, n_il 2, n_il 2, M 2 |   62.9 |    14.2 | 0.227 | 0.122 | 0.136 | 0.323 | 0.278 |
| n01       | NR 32, fixed LSB, n_il 4, n_il 4, M 3 |   74.6 |    28.5 | 0.382 | 0.206 | 0.230 | 0.545 | 0.468 |
| n01       | NR 32, fixed LSB, n_il 8, n_il 8, M 3 |   91.9 |    38.6 | 0.420 | 0.211 | 0.239 | 0.568 | 0.459 |
| n04       | native, n_il 1, M 1          |   78.5 |     8.5 | 0.109 | 0.058 | 0.065 | 0.156 | 0.135 |
| n08       | native, n_il 5, M 4          |  248.8 |    42.6 | 0.171 | 0.092 | 0.102 | 0.246 | 0.212 |

Cells alone (bare, the earlier kind of number) and shares, for the two points used:

## n01_ascpa NR 32, LSB rule fixed 4 units (n_il 6, M 3): 162570 um2 per tile, 83.2 mm2, estimated share 27 %
- [I] 1 weight storage (4 dlxtp per weight, in the cell): 0 um2 (0.0 %)
- [I] 2 cells: MIM (bottom plates 1.2 um apart) or logic at 0.70, the larger: 79080 um2 (48.6 %)
- [E] 3 row: input registers 4 flops + drivers (8 inv per bit), liberty: 9152 um2 (5.6 %)
- [I] 4a ADC: logic (flops, trim latches) at 0.70 vs CDAC MIM footprint, the larger: 37527 um2 (23.1 %)
- [E] 4b ADC clocks, channel registers and 8 output flops per channel: 10982 um2 (6.8 %)
- [I] 4c reset and sample switches: 1693 um2 (1.0 %)
- [E] 4d CDAC reference: MOS decap 5 pF and buffer (droop model): 1351 um2 (0.8 %)
- [E] 6 pass recombination and the 8-block adder column (yosys, 3 copies, share of this tile): 17288 um2 (10.6 %)
- [E] 7a clock tree, tile timing generation (3 % of the above): 4712 um2 (2.9 %)
- [E] 7b calibration / trim sequencer, shared by 1024 tiles (0.5 % of the above): 785 um2 (0.5 %)
- [I] 8 routing inside blocks: density 0.70 for std cells, analog overhead 15 % (already in each item): 0 um2 (0.0 %)

## n04_hybrid_msb native (n_il 1, M 1): 76625 um2 per tile, 78.5 mm2, estimated share 19 %
- [I] 1 weight storage (4 dlxtp per weight, in the cell): 0 um2 (0.0 %)
- [I] 2 cells: MIM (bottom plates 1.2 um apart) or logic at 0.70, the larger: 19665 um2 (25.7 %)
- [E] 3 row: input registers 4 flops + drivers (8 inv per bit), liberty: 4576 um2 (6.0 %)
- [I] 4a ADC: logic (flops, trim latches) at 0.70 vs CDAC MIM footprint, the larger: 3597 um2 (4.7 %)
- [E] 4b ADC clocks, channel registers and 8 output flops per channel: 1830 um2 (2.4 %)
- [I] 4c reset and sample switches: 364 um2 (0.5 %)
- [E] 4d CDAC reference: MOS decap 2 pF and buffer (droop model): 720 um2 (0.9 %)
- [E] 6 pass recombination and block adders (per column share; digital MSB tree separate): 4652 um2 (6.1 %)
- [I] 4e digital MSB tree, P0, 1 copies, at 0.70 (liberty): 38630 um2 (50.4 %)
- [E] 7a clock tree, tile timing generation (3 % of the above): 2221 um2 (2.9 %)
- [E] 7b calibration / trim sequencer, shared by 1024 tiles (0.5 % of the above): 370 um2 (0.5 %)
- [I] 8 routing inside blocks: density 0.70 for std cells, analog overhead 15 % (already in each item): 0 um2 (0.0 %)

## n08_casp native (n_il 5, M 4): 242984 um2 per tile, 248.8 mm2, estimated share 17 %
- [I] 1 weight storage (4 dlxtp per weight, in the cell): 0 um2 (0.0 %)
- [I] 2 cells: MIM (bottom plates 1.2 um apart) or logic at 0.70, the larger: 21578 um2 (8.9 %)
- [E] 3 row: input registers 4 flops + drivers (8 inv per bit), liberty: 4576 um2 (1.9 %)
- [I] 4a ADC: logic (flops, trim latches) at 0.70 vs CDAC MIM footprint, the larger: 22480 um2 (9.3 %)
- [E] 4b ADC clocks, channel registers and 8 output flops per channel: 9152 um2 (3.8 %)
- [I] 4c reset and sample switches: 623 um2 (0.3 %)
- [E] 4d CDAC reference: MOS decap 2 pF and buffer (droop model): 720 um2 (0.3 %)
- [E] 6 pass recombination and block adders (per column share; digital MSB tree separate): 18609 um2 (7.7 %)
- [I] 4e digital MSB tree, P1, 3 copies, at 0.70 (liberty): 157029 um2 (64.6 %)
- [E] 7a clock tree, tile timing generation (3 % of the above): 7043 um2 (2.9 %)
- [E] 7b calibration / trim sequencer, shared by 1024 tiles (0.5 % of the above): 1174 um2 (0.5 %)
- [I] 8 routing inside blocks: density 0.70 for std cells, analog overhead 15 % (already in each item): 0 um2 (0.0 %)

