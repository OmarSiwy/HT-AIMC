# Evidence

| Directory | What it is | Run it |
|---|---|---|
| `accuracy_floor/` | one accuracy definition for every tile: trained network, views compiled to C, controls, VerA confirmation. `floor.py`, `engine.py` (equal to VerA and the Python interpreter on 22 of 22 views), `spec.toml` (requirements). The corpus and trained weights are included. Some scripts here name paths of an earlier layout in comments | `cd accuracy_floor && python3 floor.py eval c01_tall_seg --bits 6` |
| `charge_cell/pair.py` | independent numpy tile for paired charge lines, all known noises, network in the loop | `python3 charge_cell/pair.py accuracy_floor TAG SEG H PASSES CMP_uV OSV_uV k=v` |
| `asap7/` | device card (27 corners), comparator and cell-energy simulations, digital sweep, the one-rule comparison (`compare7.py`), the winner's stress test (`winner_acc.py`) | `python3 asap7/compare7.py accuracy_floor` (add `FAST=1` to skip the calibration) |
| `moscap/` | MOS capacitor C-V over nine corners (`cv7.py`), nonlinearity tests | see the docstrings |

Needs `nix develop` at the repository root, the ASAP7 kit at `~/pdks/asap7_pdk_r1p7`, and the BSIM-CMG OSDI model in the Nix store.
