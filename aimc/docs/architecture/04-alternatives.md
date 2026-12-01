# 4. Every other architecture, what it did, and what to borrow

One page per architecture: [`arch/INDEX.md`](../../arch/INDEX.md).

![families](figures/families.svg)

Read the last column as the design lesson. Numbers are TOPS in 100 mm2 at typical and at 256 x 256 (typical), sky130 unless said. Details and sources: the item of [`docs/log/ASK.md`](../log/ASK.md) in brackets.

![same area](figures/same_area_sky130.svg)

| Architecture | Accuracy | TOPS in 100 mm2 / 256 x 256 | Why it stopped | Borrow this |
|---|---|---|---|---|
| **c01** tall charge line, 64 rows, dummy line [14, 17, 21] | **fails** with sampling noise (24.0 dB) | 205 / 62 | kT/C of its own sampled node; level bus needs 7 times the current assumed (49 W) | charge cell, power-of-two range, statistical output range |
| **one pass** on c01's line [31, 32] | **fails** (about 24 dB) | 290 / 125 | same noise | the one-pass format and the row DAC (31 levels, 5-bit magnitude) |
| **R1** paired 32-row lines, 2 passes [32] | 27.7 dB | 203 / 62 | superseded by c05 (one pass) | the pair itself; no dummy line |
| **R2** four 32-row lines, two comparator cores [32] | 27.4 dB (floor), 28.6 (our model) | 280 / 62 | two-core converter not simulated, D 0.038 of 0.040 | half the converters of R1 for the same lines |
| **LS4** level-shifted samples in the CDAC [32] | 27.1 dB | 382 / 62 | not simulated; the shift ratio depends on a gate capacitance | sampling two lines into one converter with a level shift |
| **n01** charge hop, 16 or 32 rows [13, 15] | 27.3 dB (noise calculated) | 46 / 39 | converter per 16 to 32 rows costs area; a MIM spacing rule (1.2 um, not 0.84) added 17 % | signed charge without a dummy line; large hold capacitors that swallow kT/C |
| **n08, n04** digital MSB, analog LSB [15] | pass | 18 / 60 and 11 / 8.7 | digital part is 53 to 67 % of the tile; YLSB hard-coded at 4 | keep the multiplier's high bits out of the analog noise: use when digital is free (a second die, or 7 nm) |
| **n03** time domain, delay chain and TDC [20] | 3 of 6 sizings pass 8 corners | 18 / 22 | the issue interval waits for the slowest of many edges and grows as sqrt(rows) | gate-delay scaling: it improves most with the node |
| **c03** log codes [9] | **not measured** (cannot compute the exact-codes reference) | none | no accuracy floor exists for log pins | multiply as an add of exponents |
| **c04** resident base plus low-rank border | passes without sampling noise; **shares c01's converter, not run with it** | 76 to 162 / 32 to 64 (c01's numbers) | the low-rank part was set to zero in the floor; border area | write the shared weights once, rewrite only the border |
| **a01, a02, a03, a06, n02, n05, n06** current domain, resistive | **not finished**: the family was stopped with no report, its author said to use nothing | a01 about 12 (own figure, unchecked) | no RRAM or PCM in sky130 | n06's checksum column; n02's one converter per tile |
| **a04** subthreshold flash, **a07** MRAM, **a09** gain cell | not measured here | none | device or cell absent from the kit; a09's retention is microseconds at 125 C | a09: dynamic weights in a logic process (16 nm) |
| **a05, n07** charge, metal capacitors | **withdrawn by their author** | 3.5, 15 | lines rise above the rail at full input; need 4 passes | why unit capacitance must fit the line's headroom |
| **a08** PWM and TDC | never measured here | none | no derivation delivered | none yet |
| **Active analog sum chain** (Gemini document, WaveCharge-SA) [32] | 15.9 dB with a simulated stage | 443 / 62 (upper bound) | stage follows only 0.54 to 0.82 V against lines at 1.30 to 1.67 V; gain spread 0.87 to 0.94; 20 fF holds carry 2 converter steps of noise | the goal (one converter for many rows) is right; the passive pair is how to reach it |
| **Array capacitors as the converter's DAC** | not simulated | 0.26 to 0.32 of c01 [26] | it removes interleaving: the array is busy while it converts | useful when the conversion is faster than the array's issue interval |
| **Flash-SAR** | not simulated | about 1.07 x at best [26] | two extra comparators per converter, no cycle saved with redundancy | none |
| **Digital, native 6 bit** [18] | exact | 42 / 66 (best for area), 40 / 98 (best for speed) | the bar; clock power 74 %, no layout; 294 W at the fast point | one pass per word; carry-save per stage |
| **d01, a10** digital baselines | exact; a10's 2-pass rows need a bias constant that is not in its area | 34 / 48 (d01), 9 / 16 (a10) | slower than native | none |
| **3D hybrid bond** | not part of the design | | user: an application, [docs/notes/application_3d.md](../notes/application_3d.md) | analog array above, converters and digital below |

## Reading guide by what you want to change
- **Rows per converter too small?** n01 (16 to 32), c01 (64), R2 (128): the noise limit in units says how many rows you may merge (1.64, 1.93, 1.87).
- **Converter too big?** c01 and R1: half the tile is converters. LS4 and the flash-SAR idea are the two published-shaped ways out, neither proven here.
- **Digital too big?** n04, n08, d01, a10: look at what must be digital. Move it, or give it a second die.
- **Cells too big?** n01 (537 um2 with DRC-correct spacing) against c05 (43 um2, not laid out).
