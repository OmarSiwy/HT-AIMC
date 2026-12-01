# 7. ASAP7 (7 nm, 0.7 V): what is known and what is assumed

![range](figures/asap7_range.svg)

**There is no winner yet on ASAP7.** A first budget puts c05 at about 22,700 TOPS in 100 mm2 (11,000 to 41,000 over the assumptions) and the native digital tile at about 19,200 (14,500 to 26,000). The ranges overlap. The analog view exists (`arch/c05_pair32`), compiles in VerA, and its accuracy with the ASAP7 parameter set is 27.0 dB and D 0.026 [model].

| Known | Source |
|---|---|
| FO4 8.1 ps (tt), 6.2 to 11.4 ps over 27 corners; latch tau 2.0 ps (tt), 6.3 ps worst (its own load only) | `study/asap7/card7.py` [sim] |
| MOS capacitor 45 fF/um2 of footprint (6.58 fF per 100 fins), flat to +-5 % over 0.20 to 0.25 V, PMOS leaks 4 times less than NMOS | `study/moscap/cv7.py` [sim] |
| Digital native 64-row column: 1,264 um2 of cells, 278 ps path, no wires | `study/asap7/digital` [sim, synthesis] |
| c05 at ASAP7 parameters: 27.0 dB, D 0.026; fails at +25 % comparator noise (26.0) and is at the limit with 60 uV offset (26.1) | `study/sota/pair.py` [model] |

| Assumed, and what would change it |
|---|
| capacitor density 45 fF/um2 without contacts or breaks; 22 halves TOPS in 100 mm2 |
| 0.3 to 0.8 % unit mismatch (no ASAP7 data); tolerance is 3 % safe, 5 % edge |
| comparator: gamma 1.0, gm/Id 12, 0.25 V integration swing, 60 ps integration; gamma 2 costs 17 % |
| issue interval 207 ps typical, 390 ps slow: row driver and line settling not simulated |
| c_line from `C_h / C_line = 0.1`; another agent finds the cell capacitor 7 to 9 fF, not 64, when only the line's kT/C counts |
| digital estimate: 70 % density, 0.34 ns clock, 5 % overhead |

**Missing from the kit:** SF and FS corners, any mismatch data, MIM and resistors, SRAM compiler, bonding.
**First steps:** re-optimise `C_h / C_line`; simulate the row driver into the real cell load; get a comparator noise number at 0.7 V; then redo the area table with everything counted.
