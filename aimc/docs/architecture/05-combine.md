# 5. Building something in between

![knobs](figures/knobs.svg)

A tile here is a path through independent choices. Change one or two and you have a new architecture.

## The equations
`R` rows per line, `H` lines per conversion, `B = R H`, `C_u` unit capacitor, `C_h` converter node, `V_top` swing, `P` passes.

    line capacitance       C_line = R (7 C_u + C_w) + C_fix
    product unit           v_u = V_top eta / (49 R)                              (7-step scale)
    swing in the MOS window  V_top = W / (1 + 256 y_max eta / (49 R sqrt(H)))     W = 0.25 V (PMOS slvt)
    sampling noise         sqrt(kT (C_line - C_h) / (C_h C_line)) per sampled node (one per line)
    conversion noise       n = sqrt(cores sigma_cmp^2 + N_nodes s_smp^2 + N_lines s_line^2) / v_u <= n_max
    issue interval         t_iss = max(row phase, 8 t_bit / n_il)
    throughput             TOPS = 131.072 / (P t_iss [ns])
    area                   lines + sampled nodes + integration capacitors + comparators + row switches + logic

Three budgets: **noise** in product units, **swing** in volts, **area** in capacitors. A change that helps one hurts another through `R`, `H`, `C_u` or `V_top`.

## Tried and open
| Choice | Tried | Open |
|---|---|---|
| Input word | two passes, one pass (31 levels) | 4-bit words, time-coded digits, an 8-bit word in two passes (5 + 2 bits) |
| Capacitor | MOS (measured), metal (assumed) | stacked MOS and metal, PMOS against NMOS windows |
| Where sums meet | one line, charge hop, active stage, converter input (pair, quad, oct) | three lines, asymmetric pairs |
| Rows per line / per conversion | 8 to 128 / 64 to 256 | 48, unequal line lengths |
| Converter | 8-bit SAR, 8 interleaved, coarse then fine comparisons | 4 interleaved with a faster row, dual-slope per column, two-core comparator |
| Digital weight bits | none | top bit digital (cheap at 7 nm) |
| Output range | power of two | a learned range per layer |

## Untried combinations worth an afternoon
1. **c06 + quad**: four 64-row lines, two comparator cores (rows per conversion 256).
2. **c06 + digital top bit** (n04's idea): the analog noise then scales by 3/7 and a 7-bit converter may do.
3. **c06 + 4 interleaved converters**: the row phase, not the converter, would set the interval; half the hold capacitors.
4. **c06 + second capacitor set in metal above the MOS** for the line's fixed part.
5. **c05 with a higher swing** (NMOS cells at 0.35 V window if a +-10 % error can be pre-distorted): 53,700 by the same rule, if the accuracy holds.
6. **Coarse-fine comparators**: the energy figure already assumes it; the area does not use it.

## Size and test one
1. Add a row to `VAR` in `experiments/asap7/compare7.py` and run it (`FAST=1` for seconds, without for a full accuracy calibration; add `NSEQ=192 DRAWS=4 D_OK=0.033`).
2. `experiments/charge_cell/pair.py PHASE1 TAG SEG H PASSES CMP_uV OSV_uV k=v ...` gives D and the worst layer with the network in the loop, all known noises in, in about a minute.
3. Write a view: copy `arch/c06_pair64` and change the default shape and sizes; `make_c06.py` shows the pattern. The shared bench checks it.
4. Check it against the digital bar at all three corners, and against the sensitivity sweep. A lead that disappears when an assumption moves 20 % is a lead on that assumption.
