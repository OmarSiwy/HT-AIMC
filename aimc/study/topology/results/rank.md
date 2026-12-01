| weak spot, halved | n_il | A tt | A ss/125 | B tt | B ss/125 | B ss/-40 |
|---|---|---|---|---|---|---|
| passes (4 -> 2) | 8 | x2.00 | x2.00 | x2.00 | x2.00 | x2.00 |
| non-overlap gaps (2 x 2 FO4, ASSUMED) | 8 | x1.18 | x1.17 | x1.18 | x1.17 | x1.17 |
| settling of line and sampling capacitor | 8 | x1.21 | x1.20 | x1.21 | x1.20 | x1.15 |
| reset with driver return | 8 | x1.12 | x1.12 | x1.12 | x1.12 | x1.08 |
| row path (2 FO4, ASSUMED) | 8 | x1.08 | x1.08 | x1.08 | x1.08 | x1.10 |
| whole transfer cycle | 8 | x1.60 | x1.61 | x1.60 | x1.61 | x1.21 |
| conversion time (-> fewer converters) | 4 | x1.00 | x1.00 | x1.32 | x1.32 | x1.32 |
| converter area (CDAC or logic, per converter) | 8 | x1.00 | x1.00 | x1.23 | x1.23 | x1.23 |
| converter registers and clocks | 8 | x1.00 | x1.00 | x1.06 | x1.06 | x1.06 |
| cell area | 8 | x1.00 | x1.00 | x1.17 | x1.17 | x1.17 |
| recombination and block adders | 8 | x1.00 | x1.00 | x1.09 | x1.09 | x1.09 |
| row registers and drivers | 8 | x1.00 | x1.00 | x1.02 | x1.02 | x1.02 |
| reset and sampling switches | 8 | x1.00 | x1.00 | x1.00 | x1.00 | x1.00 |
| converter noise and offset (no direct gain: margin only; they block 4 -> 2) | 8 | x1.00 | x1.00 | x1.00 | x1.00 | x1.00 |

base: n_il 8, inclusive area 139320 um2 per tile (M 5); A / B at tt, ss/-40, ss/125, fs/125: 39.1 / 27.4, 27.1 / 19.0, 23.2 / 16.2, 28.2 / 19.8
area shares, %: {"2 cells: MIM (bottom plates 1.2 um apart) or log": 28.4, "3 row: input registers 4 flops + drivers (8 inv ": 3.3, "4a ADC: logic (flops, trim latches) at 0.70 vs C": 35.9, "4b ADC clocks, channel registers and 8 output fl": 10.5, "4c reset and sample switches": 0.9, "4d CDAC reference: MOS decap 5 pF and buffer (dr": 1.0, "6 pass recombination and the 16-block adder colu": 16.7, "7a clock tree, tile timing generation (3 % of th": 2.9, "7b calibration / trim sequencer, shared by 1024 ": 0.5}
cycle, ps: {"tt/27/1.8": {"t_rst": 175, "nov": 125, "row": 125, "t_sh": 289, "t_hop": 838, "t_ch": 4572}, "ss/-40/1.62": {"t_rst": 177, "nov": 215, "row": 215, "t_sh": 387, "t_hop": 1208, "t_ch": 8607}, "ss/125/1.62": {"t_rst": 310, "nov": 210, "row": 210, "t_sh": 473, "t_hop": 1414, "t_ch": 7664}, "fs/125/1.62": {"t_rst": 313, "nov": 135, "row": 135, "t_sh": 442, "t_hop": 1160, "t_ch": 5515}}
