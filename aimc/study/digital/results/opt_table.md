| kind | corner | TOPS/mm2 median (min..max of 5 seeds) | fresh seeds 11..15 | config | t_vec ns | TOPS | inclusive mm2 | bare columns mm2 | TOPS/W |
|---|---|---|---|---|---|---|---|---|---|
| native | tt_25 | 0.423 (0.414..0.429) | 0.421 | bx 5 csa cs2 lvl 2 fa True tx 0 ncol 1 | 1.88 | 69.6 | 164.6 | 157.9 | 0.52 |
| native | tt_100 | 0.428 (0.406..0.430) | 0.419 | bx 5 csa heap lvl 1 fa None tx 1.15 ncol 1 | 1.26 | 104.0 | 242.8 | 233.5 | 0.32 |
| native | ss_m40 | 0.192 (0.183..0.199) | 0.194 | bx 5 csa cpa lvl 2 fa True tx 1.15 ncol 1 | 4.65 | 28.2 | 146.9 | 140.2 | 0.83 |
| native | ss_100 | 0.216 (0.208..0.221) | 0.211 | bx 5 csa cs2 lvl 1 fa True tx 0 ncol 1 | 3.06 | 42.9 | 198.9 | 191.1 | 0.55 |
| native | ff_m40 | 0.692 (0.683..0.698) | 0.685 | bx 5 csa cs2 lvl 2 fa True tx 1.35 ncol 1 | 1.20 | 108.9 | 157.4 | 150.7 | 0.46 |
| native | ff_100 | 0.693 (0.689..0.698) | 0.695 | bx 5 csa cs2 lvl 2 fa True tx 1.35 ncol 1 | 1.20 | 109.1 | 157.5 | 150.8 | 0.43 |
| d01 | tt_25 | 0.336 (0.299..0.337) | 0.318 | bx 3 csa cs2 lvl 1 fa True tx 1.15 ncol 1 | 2.71 | 48.4 | 144.1 | 132.5 | 0.29 |
| d01 | tt_100 | 0.335 (0.299..0.339) | 0.323 | bx 3 csa cs2 lvl 1 fa True tx 1.15 ncol 1 | 2.71 | 48.3 | 144.1 | 132.5 | 0.28 |
| d01 | ss_m40 | 0.146 (0.129..0.148) | 0.135 | bx 3 csa cs2 lvl 1 fa True tx 1.15 ncol 1 | 6.23 | 21.0 | 144.6 | 133.0 | 0.38 |
| d01 | ss_100 | 0.166 (0.161..0.168) | 0.166 | bx 3 csa cs2 lvl 1 fa None tx 0 ncol 1 | 4.81 | 27.2 | 164.3 | 152.3 | 0.35 |
| d01 | ff_m40 | 0.523 (0.465..0.531) | 0.500 | bx 3 csa cs2 lvl 1 fa True tx 1.15 ncol 1 | 1.74 | 75.3 | 143.9 | 132.4 | 0.25 |
| d01 | ff_100 | 0.516 (0.502..0.524) | 0.518 | bx 3 csa cpa lvl 2 fa True tx 1.35 ncol 1 | 2.33 | 56.2 | 108.8 | 99.0 | 0.34 |

Each native winner at every corner (one netlist, sized at ss/-40; 5-seed medians):

| config | tt_25 | tt_100 | ss_m40 | ss_100 | ff_m40 | ff_100 |
|---|---|---|---|---|---|---|
| bx 5 csa cs2 lvl 2 fa True tx 0 | 0.423 | 0.427 | 0.182 | 0.201 | 0.687 | 0.672 |
| bx 5 csa heap lvl 1 fa None tx 1.15 | 0.414 | 0.429 | 0.182 | 0.209 | 0.631 | 0.652 |
| bx 5 csa cpa lvl 2 fa True tx 1.15 | 0.417 | 0.412 | 0.192 | 0.206 | 0.636 | 0.615 |
| bx 5 csa cs2 lvl 1 fa True tx 0 | 0.413 | 0.421 | 0.185 | 0.216 | 0.637 | 0.627 |
| bx 5 csa cs2 lvl 2 fa True tx 1.35 | 0.420 | 0.428 | 0.179 | 0.201 | 0.692 | 0.693 |

Inclusive area, um2 (mm2 in brackets), winner of each corner:

| AREA.md line | status | native tt_25 | native ss_m40 | native ss_100 | native ff_m40 | native ff_100 | d01 tt_25 |
|---|---|---|---|---|---|---|---|
| 1 weight storage (4 x dlxtp_1 per weight, 85.8 um2 placed) | included in columns | 5.62 | 5.62 | 5.62 | 5.62 | 5.62 | 5.62 |
| 1 weight write (word and data line repeaters) | estimated (buf counts) | 0.53 | 0.53 | 0.53 | 0.53 | 0.53 | 0.53 |
| 2, 3, 4 multipliers, x registers and forwarding, trees, column clock tree | included | 152.24 | 134.61 | 185.44 | 145.11 | 145.15 | 126.87 |
| 3 input distribution tree | estimated | 2.35 | 2.29 | 2.46 | 2.33 | 2.33 | 1.51 |
| 4, 5 output: shift, round, saturate (power-of-two range, programmable 0..7) | included | 1.14 | 1.14 | 1.19 | 1.14 | 1.14 | 3.85 |
| 6 block adders (3 per column, pipelined) | included | 2.13 | 2.13 | 3.14 | 2.13 | 2.13 | 3.85 |
| 6 pass recombination | included (none for 1 pass) | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.28 |
| 7 output deskew (columns are 1 clock apart within 16) | estimated | 0.44 | 0.44 | 0.44 | 0.44 | 0.44 | 0.44 |
| 7 top clock distribution | estimated | 0.07 | 0.07 | 0.07 | 0.07 | 0.07 | 0.07 |
| 7 clock generator | ASSUMED 0.05 mm2 | 0.05 | 0.05 | 0.05 | 0.05 | 0.05 | 0.05 |
| 8 density | 0.70 everywhere, tap cells and decap inside the 0.30 | - | - | - | - | - | - |
| total | | 164.6 | 146.9 | 198.9 | 157.4 | 157.5 | 144.1 |

First-report designs, corrected (all endpoints timed, resized, same inclusive area rule, 5-seed median by ss/-40):

| design | tt_25 | ss_m40 | ss_100 | ff_m40 | ff_100 |
|---|---|---|---|---|---|
| native_fast | 0.408 | 0.178 | 0.208 | 0.621 | 0.634 |
| native_dense | 0.419 | 0.187 | 0.221 | 0.652 | 0.653 |
| native_cool | 0.342 | 0.152 | 0.170 | 0.527 | 0.524 |
| d01_fast | output unit cannot keep up |
| d01_dense | 0.314 | 0.135 | 0.151 | 0.513 | 0.493 |
| d01_cool | 0.230 | 0.105 | 0.118 | 0.358 | 0.355 |
