# 5. Building something in between

![knobs](figures/knobs.svg)

Every tile here is a path through independent choices. A researcher who keeps the evidence but changes one or two choices gets a new architecture. This page gives the equations that decide, what has been tried per choice, and how to test a new combination in an afternoon.

## The equations
Names: `R` rows per line, `H` lines per conversion, `B = R H` rows per conversion, `C_u` unit capacitor, `C_h` converter node, `V_top` row-level swing on the line side, `L` row levels (7 or 31), `P` passes.

    line capacitance       C_line = R (7 C_u + C_w) + C_fix
    product unit           v_u = V_top C_u / (7 C_line) / P-step scale     (one pass: same unit as two passes)
    line noise             s_line = sqrt(kT / C_line)
    sampling noise         s_smp  = sqrt(kT (C_line - C_h) / (C_h C_line))        per sampled node
    conversion noise       n = sqrt((k_c sigma_cmp)^2 + N_node s_smp^2 + N_line s_line^2) / v_u
    must hold              n <= 1.64 (B = 64), 1.93 (128), 1.87 (256)             [model]
    swing                  2 x 128 y_max v_u / sqrt(H) + V_top must fit the headroom
    issue interval         t_iss = max(t_dac + t_sh, nbit t_bit / n_il)
    throughput             TOPS = 2 x 256 x 256 / (P t_iss)
    converters             (256 / B) x 256 x n_il
    share of converters    s = converter area / tile area (0.67 for c01 on sky130): B gain of sharing = 1 / (1 - s (1 - 64/B))

Read them as three budgets: a **noise budget** in product units, a **swing budget** in volts, an **area budget** in converters. Any change that helps one hurts another through `R`, `H`, `C_u` or `V_top`.

## What is tried, per choice
| Choice | Tried | Open |
|---|---|---|
| Input word | bit-serial, 2 passes, 1 pass (31 levels); 7-bit magnitude one pass looks bad by arithmetic | time-coded digits; log digits; 4-bit words (one pass already) |
| Multiply element | MIM, metal fringe, MOS (measured on ASAP7), resistor, delay | ferroelectric, 2T gain cell with a real retention plan |
| Where sums meet | one line, charge hop, active stage, pair at the converter, digital adders | 3 lines on a differential converter with two dummy-free references |
| Rows per line | 16, 32, 64, 128 | 48, or unequal line lengths |
| Rows per conversion | 64, 128, 256 | 128 with two comparator cores (R2, not simulated) |
| Converter | SAR, interleaved 8, shared flash step, array-as-CDAC, dual comparator | single-slope per column (time), oscillator, level shift (LS4, not simulated) |
| Output range | real per tile, power of two, one fixed value | a learned range per layer |

## Untried combinations worth a look
1. **R2 + one pass**: half the converters of c05, same lines. Needs the two-core comparator simulated; margin is thin.
2. **LS4 + one pass**: two lines into one converter by a level shift. About twice R2's density if it is real; unsimulated.
3. **c05 + digital MSBs**: move weight bit 2 to digital (n04's idea) so analog errors scale by 3/7, and use a 7-bit converter. On sky130 digital costs too much; on ASAP7 it costs almost nothing.
4. **c05 + n01's big hold capacitors**: if the capacitor is large enough to swallow its own kT/C, sampling noise stops mattering; it costs area, unless it is a MOS capacitor.
5. **c05 with the bank swap of n07**: compute while converting, then the two-pass time is hidden.
6. **Coarse/fine rails onto a pair** (the document's Harmonic idea, as one pass): the fine rail on the second line, an eighth of the swing. Our arithmetic says the second capacitor set loses; a ratio of 8 in level, not in capacitance, was not tried.

## Test a combination in an afternoon
1. Change the numbers in the equations above. `study/sota/pair.py PHASE1 TAG SEG H PASSES CMP_uV OSV_uV k=v ...` gives D and the worst-layer SNR with the network in the loop, all known noises included, in about a minute. It is independent of the frozen floor.
2. If it passes, write a view: copy `arch/c05_pair32`, edit with `make_c05.py` style declared edits, and run the shared bench (`arch/INDEX.md` has the command).
3. Run it through the frozen floor: `study/phase1/floor.py eval VIEW --bits 6 --params ...` (never use its `best`: it ignores the per-layer row; read `mappings`). A new pin format needs the floor changed (`study/sota/digit/onepass.patch` shows how).
4. Put area in through `docs/method/AREA.md` (all eight lines) before quoting TOPS/mm2.
