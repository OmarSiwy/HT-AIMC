# Analog in-memory compute tiles: which architecture wins, and why

**Current winner (provisional): [`arch/c05_pair32`](arch/c05_pair32/README.md)**, a charge-domain tile with a 6-bit word in one pass and two 32-row lines per converter.
On sky130 it leads the best digital tile about **7 times on TOPS in 100 mm2** and 1.1 to 1.3 times on TOPS at 256 x 256 (estimates combined from separate results). On ASAP7 no tile is the winner yet. Nothing is laid out or silicon.

![c05](docs/architecture/figures/c05_block.svg)

| | |
|---|---|
| **Why it wins, with diagrams and evidence** | [docs/architecture/README.md](docs/architecture/README.md) |
| **Every architecture, one page each** | [arch/INDEX.md](arch/INDEX.md) |
| **Design something in between** | [docs/architecture/05-combine.md](docs/architecture/05-combine.md) |
| **What we got wrong** | [docs/architecture/06-corrections.md](docs/architecture/06-corrections.md) |
| **All documentation** | [docs/README.md](docs/README.md) |
| **Decisions, retractions, open questions** | [docs/log/ASK.md](docs/log/ASK.md), plan in [docs/log/PLAN.md](docs/log/PLAN.md) |
| **Evidence** | [study/README.md](study/README.md) |

## Layout
    arch/<name>/   one directory per architecture: the Verilog-A view, its block diagram, its page
    lib/  tb/      shared headers and the testbenches every architecture uses (tb/views.vh picks the view)
    sim/           models and tools used by the first rounds (vamini, scale, budget, report)
    flow/          the gated flow and the kit card (flow/kit/sky130A)
    study/         the evidence, by question
    docs/          everything written: architecture, method, log, notes, reference, report

## Run it
    vera --run -I lib -I arch -I tb -D ARCH_C05_PAIR32 tb/tb_aimc_tile.va              # one view (5 to 11 minutes)
    ./run_all.sh C05_PAIR32                                                            # or several
    python3 study/sota/pair.py study/phase1 try 32 2 1 198 66 vref=0.6689             # c05's accuracy, one minute
    cd study/phase1 && python3 floor.py eval c01_tall_seg --bits 6                     # the frozen accuracy floor
    python3 flow/flow.py status                                                        # frozen files and gates

The notes on the first three rounds (a GPU comparison, LLM-scale energy, resident weights) are in [docs/notes/readme_rounds_1_to_3.md](docs/notes/readme_rounds_1_to_3.md) and [docs/notes](docs/notes); their absolute numbers rest on typed constants that were measured later. Start with `docs/architecture` instead.
