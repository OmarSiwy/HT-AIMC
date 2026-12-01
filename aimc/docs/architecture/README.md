# Architecture: the winner on ASAP7, and why

> **Withdrawn (2026-12-01): there is no established winner on ASAP7.** The accuracy model left out the share of the line's signal taken by the converter's hold capacitor. Recalibrated at full budget (192 x 4, D <= 0.033), c06 gives 25,400 TOPS in 100 mm2 (slow 16,300, fast 27,900) against digital's 25,500 (20,700, 28,500): a tie at typical, 2 % behind at fast, 21 % behind at slow, and 822 against 880 TOPS at 256 x 256. It is about 3.4 times ahead on TOPS/W (41 against 12) under the bus and comparator assumptions. The c06 figures below and in every chapter are from before the correction and must not be quoted. The Verilog-A views may share the omission. Six combinations are being tested.



**Winner (provisional): [`arch/c06_pair64`](../../arch/c06_pair64/README.md).** A charge-domain compute-in-memory tile in 7 nm (ASAP7, 0.7 V). A 6-bit word goes in as **one pass**; **two 64-row lines of opposite sign** share one converter, with no dummy line; the cell capacitors are MOS capacitors.

![c06](figures/c06_block.svg)

| ASAP7, 256 x 256, 6-bit inputs, 4-bit weights | TOPS at 256 x 256 | TOPS/mm2 | **TOPS in 100 mm2** | TOPS/W | Accuracy (needs D <= 0.04, 26.1 dB worst layer) |
|---|---|---|---|---|---|
| **c06_pair64**, typical / slow / fast corner | 822 / 529 / 898 | 386 / 248 / 423 | **38,600 / 24,800 / 42,300** | about 63 (see [02](02-winner.md)) | D 0.031, 28.4 dB [model] |
| Digital native 6 bit, strongest (carry-save, scaled) | 880 / 714 / 983 | 255 / 207 / 285 | 25,500 / 20,700 / 28,500 | 12 to 18 [derived] | exact |
| Digital, this repository's plain adders | 386 | 192 | 19,200 | - | exact |
| `c05_pair32` (two 32-row lines) | 822 | 300 | 30,000 | 49 | calibrated to the same margin |
| `quad 32x4` (four lines, two comparator cores) | 822 | 361 | 36,100 | 63 | inside the 10 % band, more complex |
| `c01p` (one pass, one line) | 822 | 122 | 12,200 | 27 | passes, sized for it |
| `c01` (two passes, one line) | 411 | 76 | 7,600 | 17 | passes, sized for it |

**The lead over digital:** 51 % typical, 20 % slow, 49 % fast in TOPS in 100 mm2, with digital 7 % ahead on TOPS at 256 x 256. In the sweep it holds at the slow, fast, gamma-2 and wide-window points, ties digital when the capacitor's flat window is 0.20 V, and loses when capacitor density is halved and when all three worst assumptions meet ([corners](figures/corners.svg)). **It is a design budget, not a layout or silicon.**

## Read in this order
| File | For |
|---|---|
| [01-problem.md](01-problem.md) | what a tile must do, what ranks, how area is counted |
| [02-winner.md](02-winner.md) | c06 block by block, sizes, numbers with their sources, what is not known |
| [03-why-it-wins.md](03-why-it-wins.md) | the six ideas, each with intuition, evidence, and where it stops working |
| [04-alternatives.md](04-alternatives.md) | every other architecture, its state, what to borrow |
| [05-combine.md](05-combine.md) | the design space as knobs and equations; untried combinations; how to size and test one in an afternoon |
| [06-lessons.md](06-lessons.md) | results that were wrong, and how each was found |
| [07-prior-art.md](07-prior-art.md) | published and proposed ideas, what survived, and what the literature says about the digital bar |

One page per architecture: [`arch/INDEX.md`](../../arch/INDEX.md). Marks: **[sim]** transistor or network simulation here, **[model]** behavioural model with the network in the loop, **[derived]** arithmetic, **[assumed]** typed. Everything is pre-layout.
