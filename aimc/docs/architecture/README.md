# Architecture: the winner, and why

**Winner (provisional, not signed): `c05_pair32`.** A charge-domain compute-in-memory tile. One 6-bit word goes in as one pass, each 64-row block is two 32-row lines of opposite sign on the two inputs of one converter,
and there is no dummy line. View: [`arch/c05_pair32/c05_pair32.va`](../../arch/c05_pair32/c05_pair32.va).

![c05](figures/c05_block.svg)

| sky130, 256 x 256, 6-bit inputs, 4-bit weights | TOPS | TOPS/mm2 | TOPS in 100 mm2 | TOPS/W | Accuracy, worst layer (needs 26.1 dB) |
|---|---|---|---|---|---|
| **c05, stronger row drivers** (typ / slow -40 C) | 124.6 / 50.1 | 2.94 / 1.18 | **294 / 118** | 1.65 / 0.79 | **27.4 dB, D 0.028** |
| **c05, cheaper row drivers** | 109 / 50.1 | 2.80 / 1.28 | **280 / 128** | 2.4 / 1.4 | same |
| Digital, native 6 bit, best for area | 66.0 / 28.1 | 0.42 / 0.18 | 42 / 18 | 0.53 / 0.70 | exact |
| Digital, fastest | 98.3 / 45.2 | 0.40 / 0.18 | 40 / 18 | 0.33 / 0.43 | exact |
| n01, best other analog (32 rows) | 38.6 / 19.4 | 0.46 / 0.23 | 46 / 23 | 1.1 / 1.3 | 27.3 dB (noise calculated) |

The two c05 rows are a **combination by arithmetic** of two separate results (one pass, with its simulated level bus; paired lines at about c01's area). No one has simulated them together. See [What is not known](02-winner-c05.md#what-is-not-known).
On ASAP7 (7 nm) the winner is **not established**: [07-asap7.md](07-asap7.md).

## Read in this order
| File | For |
|---|---|
| [01-problem.md](01-problem.md) | what is measured, what "passes" means, why TOPS in 100 mm2 ranks first |
| [02-winner-c05.md](02-winner-c05.md) | block diagrams, data path, timing, budget, numbers and their sources |
| [03-why-it-wins.md](03-why-it-wins.md) | the seven ideas behind it, each with the intuition, the measurement and where it stops working |
| [04-alternatives.md](04-alternatives.md) | every other architecture, its block diagram, its result, and what is worth borrowing from it |
| [05-combine.md](05-combine.md) | the design space as knobs and equations; how to build and test something in between; untried combinations |
| [06-corrections.md](06-corrections.md) | results and claims that turned out wrong, and how each was found. Read it before quoting any older number |
| [07-asap7.md](07-asap7.md) | the 7 nm target: what is known, what is assumed |
| [08-survey.md](08-survey.md) | the outside survey (Gemini document) merged in: each idea with our verdict |

## How sure is each number
Each number in these files is marked: **[sim]** transistor-level or network simulation in this repository, **[model]** behavioural model with the network in the loop, **[derived]** arithmetic from the kit card,
**[assumed]** typed, with no measurement behind it, **[2nd]** reproduced by a second, independently written program. Everything is pre-layout. Nothing is silicon. The log of every decision and every retraction is [`docs/log/ASK.md`](../log/ASK.md).
