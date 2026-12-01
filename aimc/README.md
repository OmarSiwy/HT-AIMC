# Analog in-memory compute tiles on ASAP7: which architecture wins, and why

> **Withdrawn (2026-12-01): there is no established winner on ASAP7.** The accuracy model left out the share of the line's signal taken by the converter's hold capacitor. Recalibrated at full budget (192 x 4, D <= 0.033), c06 gives 25,400 TOPS in 100 mm2 (slow 16,300, fast 27,900) against digital's 25,500 (20,700, 28,500): a tie at typical, 2 % behind at fast, 21 % behind at slow, and 822 against 880 TOPS at 256 x 256. It is about 3.4 times ahead on TOPS/W (41 against 12) under the bus and comparator assumptions. The c06 figures below and in every chapter are from before the correction and must not be quoted. The Verilog-A views may share the omission. Six combinations are being tested.



**Winner (provisional): [`arch/c06_pair64`](arch/c06_pair64/README.md)**: a charge-domain tile, one 6-bit word per pass, two 64-row MOS-capacitor lines of opposite sign per converter.
On ASAP7 it gives **38,600 TOPS in 100 mm2**, 51 % above the strongest digital tile we can build (25,500), and 822 TOPS at 256 x 256 (digital 880). At the slow corner the lead is 20 %, and it disappears if the capacitor density is half what we assume. A design budget, not a layout or silicon.

![c06](docs/architecture/figures/c06_block.svg)

| | |
|---|---|
| **Why it wins, with diagrams and evidence** | [docs/architecture/README.md](docs/architecture/README.md) |
| **Every architecture, one page each** | [arch/INDEX.md](arch/INDEX.md) |
| **Design something in between** | [docs/architecture/05-combine.md](docs/architecture/05-combine.md) |
| **What we got wrong** | [docs/architecture/06-lessons.md](docs/architecture/06-lessons.md) |
| **The evidence** | [experiments/README.md](experiments/README.md) |

## Layout
    arch/<name>/    one directory per architecture: the Verilog-A view, its block diagram, its page
    lib/  tb/       shared headers and the testbench every architecture uses (tb/views.vh picks the view)
    sim/            tools of the first rounds (interpreter, budget, scaling, report)
    experiments/    the evidence: accuracy floor, ASAP7 sizing, MOS capacitors, charge cell
    docs/           architecture chapters, figures, notes, the generated report

## Run it
    vera --run -I lib -I arch -I tb -D ARCH_C06_PAIR64 tb/tb_aimc_tile.va          # one view (5 to 11 minutes)
    ./run_all.sh C06_PAIR64                                                        # or several
    FAST=1 python3 experiments/asap7/compare7.py                                   # the comparison
    python3 experiments/charge_cell/pair.py experiments/accuracy_floor try 64 2 1 51 14 ch=1.81e-12 cu=1.84e-14 cw=4e-15 cfix=5.4e-13 vref=0.188
