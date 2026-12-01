# 8. The outside survey, merged

Source: an AI-written document, *Analog In-Memory Compute Competitors to Digital Systolic Arrays*, kept verbatim at [`docs/reference/gemini_survey_original.md`](../reference/gemini_survey_original.md) with its Verilog-A at [`docs/reference/gemini_models`](../reference/gemini_models).
It states itself that nothing was compiled with VerA; all 14 stand-alone modules do compile in VerA 0.23.0 (the two-layer testbench needs its sub-module passed along). That is syntax, not correctness. It projects 14 to 16 nm and 3D bonding; none of its TOPS figures applies here.

## What it got us
Three things survived contact with the kit:
1. **The goal "one converter for many rows, summed in the analog domain"**, which is the right goal. Its own means (a track-and-hold chain) cannot be built at our line level; two paired lines reach it (c05).
2. **Both digits of a word at once** (its Harmonic idea) became one pass per word (c01p, c05).
3. **Testing it is how the converter's own sampling noise was found.** Building its summing stage on our lines exposed the kT/C of every sampled node, which c01, the floor and our models had all missed. That is what sank c01 and led to c05.

## Every idea, with our verdict (evidence agent `sota-lit`, text read and cited in `study/sota/lit/record.md`)
| Idea | Its evidence | On sky130 | On ASAP7 | Where it lives now |
|---|---|---|---|---|
| WaveCharge-SA | none: cited to a works-cited entry that reads `unknown_url` | cannot: 20 fF hold is 2 converter steps of kT/C | cannot (5 steps) | [x_wavecharge_sa](../../arch/x_wavecharge_sa/README.md) |
| SplitDomain-HySA | none | is n04 and n08 plus a second die | not assessable | [x_splitdomain_hysa](../../arch/x_splitdomain_hysa/README.md), [application note](../notes/application_3d.md) |
| Harmonic-TDC-Pipe | none | 7 ticks of 2 FO4 = 0.93 to 1.7 ns before integration | not assessable, no mismatch model | [x_harmonic_tdc_pipe](../../arch/x_harmonic_tdc_pipe/README.md) |
| Array capacitors as the converter's DAC | 65 nm silicon (arXiv 2302.06463); Charge-CIM is a post-layout simulation | loses the interleave: A x 0.125 | open if the tile issues slower than 0.5 to 1.1 ns | [05](05-combine.md) |
| Flash-SAR in 1.5 to 2.5 ns | its citation is a 0.18 um simulation at 100 MS/s | at most 1.07 x | untested | [04](04-alternatives.md) |
| Vernier TDC at 1.8 fJ per step | the cited paper's title says 25 fJ per step | not used | not used | |
| Statistical clipping | its citation says clipping is "not permitted" | our power-of-two range is a fixed 4 sigma range, not clipping | same | [03](03-why-it-wins.md#6-quantise-by-powers-of-two-and-design-the-converter-for-the-worst-layer) |
| RAELLA centring, N^-1/2 swing | read, supported | c01 and c05 already have both | same | [03](03-why-it-wins.md) |
| Gain-cell weights | 28 nm silicon (abstract) | no DRAM capacitor in the kit, retention 0.1 to 2.7 us at 125 C | possible, benefit unknown | [a09](../../arch/a09_gain_cell/README.md) |
| VTC + ReLU links between layers | PANNA, abstract | cannot be measured: the floor checks codes at every layer | same | |
| Multi-bit input in one pass | 28 nm (Lee et al., VLSI 2021, full text), 22 nm (Intel, JSSC 2023) | **helped: A x 2.0** | **carries over** (31 levels, 22.6 mV apart at 0.7 V) | [c05](../../arch/c05_pair32/README.md) |
| Digital MSBs / analog LSBs on one die | 28 nm silicon | lost on sky130 (digital is 53 to 67 % of the tile) | untested, might win | [05](05-combine.md) |

Its survey of commercial and measured chips (TPU, Groq, Mythic, HERMES, EnCharge, d-Matrix) and of substrates (NOR flash, RRAM, PCM, FeFET, MRAM) is in the original. Treat its power and area columns as it marks them: estimates and vendor claims.

## Digital bar at small nodes, from the literature it made us read
Measured macros: 16.3 (22 nm, 4b x 4b), 41.6 (12 nm), 221 (5 nm, 4b x 4b), 55.0 (3 nm, INT12) TOPS/mm2. Operation counts differ between papers, so only the direction is usable: logic gains a factor of 100 to 500 from 130 nm to 5 nm, and kT/C does not.
