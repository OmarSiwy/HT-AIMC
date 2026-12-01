# 4. Every other architecture, and what to borrow

![families](figures/families.svg)
![same area](figures/same_area.svg)

Only charge-cell tiles and the digital tile have been sized on ASAP7 with one rule. Everything else is a model that has not been costed here: read its page for the idea, not for a number. One page each: [`arch/INDEX.md`](../../arch/INDEX.md).

| Tile | TOPS in 100 mm2 (typical) | Why it is not the winner | Borrow this |
|---|---|---|---|
| `quad 32x4`: four 32-row lines, two comparator cores | 36,100 | inside the 10 % band; needs a comparator with two input pairs | fewer rows per line at the same converter count |
| `c05_pair32`: two 32-row lines | 30,000 | half the rows per converter | when the swing of a long line is the limit |
| pair of 128-row lines | 27,200 | the capacitor grows faster than the noise allowance | nothing: a warning that rows per conversion has an optimum |
| oct 16x8, quad 16x4, quad 8x4 | 22,600 to 14,000 | many comparator cores and lines per conversion | redundancy through many short lines |
| pair of 16-row lines | 16,700 | too few rows per converter | |
| `c01p_onepass`: one 64-row line and a dummy | 12,200 | dummy line; only half of the capacitor budget carries signal | one pass per word, the row DAC |
| `c01_tall_seg`: two passes | 7,600 | dummy line and two passes | the charge cell |
| Digital, carry-save, fastest / densest | 25,500 / 24,600 | the bar | one full adder plus register per stage |
| `n01` charge hop | not sized | few rows per converter | big hold capacitors |
| `n04`, `n08` digital MSBs, analog LSBs | not sized | the digital half is cheap at 7 nm: **worth sizing** | keep the top weight bit out of the analog noise |
| `n03`, `a08` time domain | not sized | the next vector waits for the slowest edge | gates improve with the node |
| `a01` to `a07`, `n02`, `n05`, `n06` current and resistive | not sized | no resistive device in ASAP7 | checksum column (`n06`), one converter per tile (`n02`) |
| `a09` gain cell | not sized | retention at 125 C is short | dense rewritable weights |
| `c03` log codes | not measured | its pins cannot take the exact-codes reference | multiply as an add of exponents |
| `c04` base plus low-rank border | not sized | | write shared weights once |
| Active analog sum chain | not sized | every hold copies noise; the pair does it without a stage | the goal (one converter for many rows) |
| Array capacitors as the converter's DAC | not sized | removes interleaving | if conversion is faster than the array |
| `d01`, `a10` digital baselines | superseded by the native 6-bit tile | | carry-save per stage |
| 3D hybrid bond | an application, not a design input ([notes](../notes.md)) | | analog array above, converters and digital below |
