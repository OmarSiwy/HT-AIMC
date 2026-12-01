Kit-free noise allowance per conversion (product units), floor screens 96 x 2 at sf/125/1.62
| rows per conversion | mapping | n at 26.1 dB | n at D 0.04 | n_max | points (n: dB, D) |
|---|---|---|---|---|---|
| 64 | as they are | 1.64 | 1.67 | 1.64 | 1: 28.9, 0.027; 1.5: 26.7, 0.035; 2: 24.8, 0.049; 3: 21.7, 0.090 |
| 128 | as they are | 2.33 | 1.93 | 1.93 | 1: 30.4, 0.024; 1.5: 28.7, 0.029; 2: 27.1, 0.042; 3: 24.4, 0.063 |
| 128 | narrow layers replicated | 2.33 | 3.79 | 2.33 | 1.5: 28.7, 0.018; 2: 27.1, 0.020; 3: 24.4, 0.029; 4: 22.2, 0.043 |
| 256 | as they are | 2.73 | 1.87 | 1.87 | 1.5: 29.6, 0.030; 2: 28.1, 0.043; 3: 25.5, 0.072; 4: 23.3, 0.103 |
| 256 | narrow layers replicated | 3.32 | 5.15 | 3.32 | 2: 29.0, 0.017; 3: 26.8, 0.019; 4: 24.9, 0.030; 6: 21.8, 0.048 |

Sensitivities (same screens)
| swept (block, noise n) | values: worst dB, D |
|---|---|
| gain error per line, sigma (128 rows, n1.5) | 0.01: 28.4, 0.032; 0.03: 26.5, 0.052; 0.05: 23.8, 0.095 |
| gain error per line, sigma (256 rows, n2.0) | 0.01: 27.7, 0.048; 0.03: 25.7, 0.068; 0.05: 23.3, 0.114 |
| offset per conversion, product units (64 rows, n1.0) | 0.5: 28.2, 0.032; 1: 26.0, 0.041; 2: 21.9, 0.074 |
| offset per conversion, product units (128 rows, n1.5) | 0.5: 28.3, 0.034; 1: 27.3, 0.038; 2: 24.9, 0.061 |
| capacitor voltage coefficient on the line, 1/V at v_unit 160 uV (x 0.164 V = bend at the largest range) (64 rows, n1.0) | 0.23: 28.9, 0.025; 1: 28.2, 0.037; 3: 21.4, 0.119 |
| capacitor voltage coefficient on the line, 1/V at v_unit 160 uV (x 0.164 V = bend at the largest range) (128 rows, n1.5) | 0.23: 28.7, 0.032; 1: 28.2, 0.045; 3: 21.4, 0.116 |
| unit capacitor mismatch, sigma (128 rows, n1.5) | 0.01: 29.7, 0.024; 0.05: 27.3, 0.043 |

sky130 with c01's numbers
| lines per converter (sky130, sf/125/1.62, hn40) | v_unit uV | line swing at the largest range V | n today | n with sampler kT/C | n_max(B) | predicted dB, D | floor 192x4 sf; fs (sampler counted) | mm2 | A / B at tt | A / B at ss/-40 |
|---|---|---|---|---|---|---|---|---|---|---|
| c01: 64-row line against a dummy | 160 | 0.16 | 1.35 | 2.22 | 1.64 | 24.0, 0.059 | 0.059, 23.8 FAIL; 0.058, 24.0 FAIL | 31.3 | 62.3 / 199 | 25.1 / 80 |
| two 32-row lines, one converter (block 64) | 297 | 0.22 | 0.77 | 1.20 | 1.64 | 27.9, 0.030 | 0.029, 27.7 pass; 0.026, 27.8 pass | 30.7 | 62.3 / 203 | 25.1 / 82 |
| four 16-row lines, two cores (block 64) | 520 | 0.27 | 0.68 | 0.98 | 1.64 | 29.0, 0.027 | 0.036, 27.9 pass; 0.035, 28.0 pass | 37.5 | 62.3 / 166 | 25.1 / 67 |
| P2: two 64-row lines (block 128) | 160 | 0.16 | 1.35 | 2.22 | 1.93 | 26.4, 0.047 | 0.050, 26.3 FAIL | 18.9 | 62.3 / 330 | 25.1 / 133 |
| four 32-row lines, two cores (block 128) | 297 | 0.22 | 1.09 | 1.70 | 1.93 | 28.0, 0.034 | 0.038, 27.4 pass; 0.036, 27.5 pass | 22.2 | 62.3 / 280 | 25.1 / 113 |
| P4x: four 64-row lines, two cores (block 256) | 160 | 0.16 | 1.90 | 3.14 | 1.87 | 25.1, 0.077 | 0.073, 24.8 FAIL | 14.6 | 62.3 / 427 | 25.1 / 172 |

Requirement on a 0.7 V kit with capacitors in a flat window (expressions of arch.py, section 3; not a number of that kit)
| window W (V) | lines per converter | V_top mV | v_unit uV | allowed noise per conversion uV | of which comparator uV | C_h pF | C_line pF | C_u fF | line capacitors mm2 | hold capacitors mm2 (n_il 8) |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.15 | 64 against a dummy | 94 | 27 | 45 | 32 | 11.08 | 110.8 | 223 | 3.15 | 4.03 |
| 0.15 | 2 x 32 | 82 | 47 | 77 | 55 | 3.68 | 36.8 | 148 | 1.68 | 1.34 |
| 0.15 | 4 x 16, two cores | 69 | 79 | 130 | 65 | 2.60 | 26.0 | 209 | 2.37 | 1.89 |
| 0.15 | 2 x 64 | 94 | 27 | 52 | 37 | 8.06 | 80.6 | 162 | 1.83 | 1.47 |
| 0.15 | 4 x 32, two cores | 82 | 47 | 91 | 45 | 5.36 | 53.6 | 215 | 2.44 | 1.95 |
| 0.20 | 64 against a dummy | 126 | 36 | 59 | 42 | 6.23 | 62.3 | 125 | 1.77 | 2.27 |
| 0.20 | 2 x 32 | 109 | 63 | 103 | 73 | 2.07 | 20.7 | 83 | 0.94 | 0.75 |
| 0.20 | 4 x 16, two cores | 92 | 106 | 173 | 87 | 1.46 | 14.6 | 117 | 1.33 | 1.06 |
| 0.20 | 2 x 64 | 126 | 36 | 70 | 49 | 4.53 | 45.3 | 91 | 1.03 | 0.82 |
| 0.20 | 4 x 32, two cores | 109 | 63 | 121 | 60 | 3.01 | 30.1 | 121 | 1.37 | 1.10 |
| 0.25 | 64 against a dummy | 157 | 45 | 74 | 53 | 3.99 | 39.9 | 80 | 1.13 | 1.45 |
| 0.25 | 2 x 32 | 137 | 78 | 129 | 91 | 1.33 | 13.3 | 53 | 0.60 | 0.48 |
| 0.25 | 4 x 16, two cores | 115 | 132 | 217 | 108 | 0.94 | 9.4 | 75 | 0.85 | 0.68 |
| 0.25 | 2 x 64 | 157 | 45 | 87 | 62 | 2.90 | 29.0 | 58 | 0.66 | 0.53 |
| 0.25 | 4 x 32, two cores | 137 | 78 | 151 | 75 | 1.93 | 19.3 | 77 | 0.88 | 0.70 |
| 0.35 | 64 against a dummy | 220 | 63 | 104 | 74 | 2.03 | 20.3 | 41 | 0.58 | 0.74 |
| 0.35 | 2 x 32 | 191 | 110 | 180 | 127 | 0.68 | 6.8 | 27 | 0.31 | 0.25 |
| 0.35 | 4 x 16, two cores | 161 | 185 | 304 | 152 | 0.48 | 4.8 | 38 | 0.43 | 0.35 |
| 0.35 | 2 x 64 | 220 | 63 | 122 | 86 | 1.48 | 14.8 | 30 | 0.34 | 0.27 |
| 0.35 | 4 x 32, two cores | 191 | 110 | 211 | 106 | 0.98 | 9.8 | 40 | 0.45 | 0.36 |
