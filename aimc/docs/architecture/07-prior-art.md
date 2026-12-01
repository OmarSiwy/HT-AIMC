# 7. Prior art: ideas from the literature and from proposals, and what survived

Ideas surveyed: measured and simulated analog macros (charge, current, time, ferroelectric, photonic), digital compute-in-memory, and proposed tiles for planar, bonded and 3D processes. Each was judged on evidence and on this kit.

| Idea | Evidence | What happened here |
|---|---|---|
| Several segments summed in the analog domain before one converter | proposed; a chain of track-and-hold stages | the pair of lines does it with no stage ([x_wavecharge_sa](../../arch/x_wavecharge_sa/README.md)) |
| Both digits of a word at once | proposed for time-coded rails; multi-bit inputs measured at 28 and 22 nm (Lee et al., VLSI 2021, full text read; Intel, JSSC 2023) | one pass with 31 levels: A x 2 ([c06](../../arch/c06_pair64/README.md)) |
| Array capacitors reused as the converter's DAC | 65 nm silicon (arXiv 2302.06463) | removes interleaving; open |
| Flash step inside the SAR | 0.18 um simulation at 100 MS/s | no gain once redundancy is added |
| Digital MSBs with analog LSBs | 28 nm silicon | not sized on ASAP7, where the digital half is cheap |
| Bonded second die | application, not design ([notes](../notes.md)) | |
| Vernier TDC at 1.8 fJ per step | the cited paper says 25 fJ | not used |
| Statistical clipping of outputs | the cited paper calls it not permitted | a power-of-two range at 4 sigma is fixed, not clipped |
| Centring of partial sums, N^-1/2 swing | supported | already in the cell |
| Gain-cell weights | 28 nm and 16 nm silicon (abstracts) | retention at 125 C is short; open |
| VTC and ReLU links between layers | 22 nm (abstract) | cannot be measured: the accuracy floor checks every layer |
| Resistive, flash and ferroelectric arrays | measured chips (HERMES, NeuRRAM, Mythic, ...) | no such devices in ASAP7 |
| MOS capacitors as charge elements | no measured macro found; gate capacitors at 45 fF/um2 measured here | the capacitor of the winner |

**Sources.** Proposals were judged only on checkable claims; three numbers that the proposals rested on cite entries that read `unknown_url`. Digital macros measured at 22, 12, 5 and 3 nm give 16, 42, 221 and 55 TOPS/mm2 with different operation counts; only the direction is usable: logic gains 100 to 500 times from 130 nm to 5 nm, kT/C does not.

**Proposed tiles kept as pages** (not ours, not sized): [x_wavecharge_sa](../../arch/x_wavecharge_sa/README.md), [x_splitdomain_hysa](../../arch/x_splitdomain_hysa/README.md), [x_harmonic_tdc_pipe](../../arch/x_harmonic_tdc_pipe/README.md).
