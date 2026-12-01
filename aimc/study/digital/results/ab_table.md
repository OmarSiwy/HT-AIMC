A = TOPS at 256 x 256; B = TOPS/mm2 x 100 mm2 (inclusive area); W = TOPS/W (column energy simulated, liberty; blocks at 0.5 activity, estimated registers by flop count). * = the clock is set by an output unit or adder, not by the column.

| row | mm2 (tt) | tt_25 A / B / W | ss_m40 A / B / W | ss_100 A / B / W | ff_m40 A / B / W | ff_100 A / B / W |
|---|---|---|---|---|---|---|
| native_fast (best for A) | 248.8 | 98.3 / 39.5 / 0.33 | 45.2 / 17.8 / 0.43 | 51.4 / 20.7 / 0.42 | 149.7 / 60.2 / 0.28 | 154.6 / 61.6 / 0.26 |
| native_dense | 202.1 | 83.3 / 41.2 / 0.42 | 37.4 / 18.5 / 0.56 | 42.9 / 21.5 / 0.55 | 128.4 / 63.5 / 0.36 | 124.6 / 62.5 / 0.34 |
| native_cool | 162.5 | 54.5 / 33.5 / 0.59 | 24.4 / 15.2 / 0.78 | 27.2 / 16.8 / 0.76 | 83.6 / 52.1 / 0.51 | 84.3 / 52.3 / 0.48 |
| d01_fast | 181.5 | 51.6 / 28.4 / 0.23 | 23.7 / 13.1 / 0.30 | 27.7 / 15.2 / 0.29 | 78.8 / 43.4 / 0.19 | 80.5 / 44.3 / 0.18 |
| d01_dense | 115.4 | 36.1 / 31.2 / 0.40 | 15.4 / 13.4 / 0.52 | 17.3 / 14.9 / 0.51 | 58.8 / 50.7 / 0.34 | 56.8 / 49.5 / 0.32 |
| d01_cool | 119.3 | 27.7 / 23.2 / 0.40 | 12.5 / 10.4 / 0.52 | 14.1 / 11.7 / 0.51 | 43.1 / 35.8 / 0.34 | 42.7 / 35.8 / 0.32 |
| a10_fast split, 4 passes (valid as synthesised) | 182.8 | 16.1 / 8.8 / 0.14 | 7.4 / 4.1 / 0.18 | 8.3 / 4.5 / 0.18 | 24.6 / 13.4 / 0.12 | 23.8 / 13.0 / 0.11 |
| a10_mac split, 4 passes (valid as synthesised) | 183.9 | 11.4 / 6.2 / 0.17 | 5.4 / 2.9 / 0.23 | 5.8 / 3.1 / 0.22 | 17.4 / 9.3 / 0.15 | 16.8 / 9.0 / 0.14 |
| a10_dense split, 4 passes (valid as synthesised) | 171.2 | 15.0 / 8.8 / 0.16 | 7.0 / 4.1 / 0.20 | 7.5 / 4.4 / 0.20 | 22.8 / 13.3 / 0.13 | 22.4 / 13.1 / 0.12 |
| a10_fast off, 2 passes (NOT valid as synthesised: needs the bias constant) | 181.3 | 32.2 / 17.8 / 0.25 | 14.8 / 8.2 / 0.33 | 16.6 / 9.1 / 0.32 | 49.1 / 27.1 / 0.21 | 47.6 / 26.3 / 0.20 |
| a10_mac off, 2 passes (NOT valid as synthesised: needs the bias constant) | 182.8 | 22.7 / 12.4 / 0.29 | 10.8 / 5.9 / 0.38 | 11.7 / 6.3 / 0.36 | 34.7 / 18.8 / 0.24 | 33.6 / 18.1 / 0.23 |
| a10_dense off, 2 passes (NOT valid as synthesised: needs the bias constant) | 169.7 | 30.0 / 17.7 / 0.28 | 14.0 / 8.3 / 0.37 | 15.1 / 9.0 / 0.36 | 45.6 / 26.9 / 0.24 | 44.7 / 26.3 / 0.23 |
| native density: bx 5 cs2 lvl 2 fa True tx 0 | 165.9 | 69.6 / 41.9 / 0.52 | 30.1 / 18.1 / 0.68 | 33.4 / 20.1 / 0.67 | 113.3 / 68.6 / 0.44 | 111.5 / 67.1 / 0.42 |
| native density: bx 5 heap lvl 1 fa None tx 1.15 | 239.4 | 99.0 / 41.3 / 0.33 | 43.4 / 18.1 / 0.44 | 50.5 / 20.9 / 0.43 | 150.7 / 63.0 / 0.28 | 155.9 / 65.1 / 0.27 |
| native density: bx 5 cpa lvl 2 fa True tx 1.15 | 147.0 | 61.2 / 41.7 / 0.62 | 28.2 / 19.2 / 0.82 | 30.3 / 20.6 / 0.80 | 95.1 / 63.5 / 0.53 | 92.0 / 61.4 / 0.50 |
| native density: bx 5 cs2 lvl 1 fa True tx 0 | 202.1 | 83.3 / 41.2 / 0.42 | 37.4 / 18.5 / 0.55 | 42.9 / 21.5 / 0.54 | 128.4 / 63.5 / 0.36 | 124.6 / 62.5 / 0.34 |
| native density: bx 5 cs2 lvl 2 fa True tx 1.35 | 157.2 | 66.0 / 42.0 / 0.53 | 28.1 / 17.9 / 0.70 | 31.6 / 20.0 / 0.68 | 108.9 / 69.1 / 0.45 | 109.1 / 69.3 / 0.43 |
| d01 density: bx 3 cs2 lvl 1 fa True tx 1.15 | 144.5 | 48.4 / 33.5 / 0.28 | 21.0 / 14.5 / 0.37 | 23.6 / 16.3 / 0.37 | 75.3 / 52.2 / 0.24 | 73.8 / 51.2 / 0.23 |
| d01 density: bx 3 cs2 lvl 1 fa None tx 0 | 160.4 | 52.6 / 32.8 / 0.27 | 22.3 / 14.4 / 0.35 | 27.2 / 16.5 / 0.35 | 77.2 / 50.2 / 0.23 | 80.7 / 50.3 / 0.22 |
| d01 density: bx 3 cpa lvl 2 fa True tx 1.35 | 109.0 | 34.2 / 31.4 / 0.42 | 14.7 / 13.5 / 0.55 | 16.5 / 15.1 / 0.54 | 55.6 / 51.1 / 0.35 | 56.2 / 51.5 / 0.34 |
| native fastest finalist of the density search: bx 5 heap lvl 1 fa None tx 0 | 252.3 | 105.1 / 41.7 / - | 46.5 / 18.4 / - | 53.1 / 21.5 / - | 156.7 / 63.5 / - | 158.1 / 64.1 / - |

Best row for A: tt_25: native fastest finalist of the density search: bx 5 heap lvl 1 fa None tx 0; ss_m40: native fastest finalist of the density search: bx 5 heap lvl 1 fa None tx 0; ss_100: native fastest finalist of the density search: bx 5 heap lvl 1 fa None tx 0; ff_m40: native fastest finalist of the density search: bx 5 heap lvl 1 fa None tx 0; ff_100: native fastest finalist of the density search: bx 5 heap lvl 1 fa None tx 0

Best row for B: tt_25: native density: bx 5 cs2 lvl 2 fa True tx 1.35; ss_m40: native density: bx 5 cpa lvl 2 fa True tx 1.15; ss_100: native fastest finalist of the density search: bx 5 heap lvl 1 fa None tx 0; ff_m40: native density: bx 5 cs2 lvl 2 fa True tx 1.35; ff_100: native density: bx 5 cs2 lvl 2 fa True tx 1.35

Area lines of native_fast (mm2): columns 239.65, output_units 1.33, block_and_pass_adders 4.11, est_weight_write 0.53, est_input_tree 2.59, est_output_deskew 0.44, est_top_clock 0.07, est_clock_generator 0.05
