# Evidence, by question

Directories keep the layout their authors used, because hashes and relative paths depend on it. `phase1` and `flow/` are frozen (hashes in `flow/frozen.sha256`).

| Directory | Question | Architecture |
|---|---|---|
| `phase0/` | do the tools and models agree (VerA, ngspice, kit card, harness)? | all |
| `phase1/` | the accuracy floor: one definition for every tile; `floor.py`, `engine.py` **frozen** | all |
| `charge_static/` | what do c01, c04, a05, n07 cost on sky130? | c01, c04 |
| `charge_pipe/` | what do n01, n04, n08 cost? area recount | n01, n04, n08 |
| `time_domain/` | can n03 pass (6 sizings, 8 corners)? | n03 |
| `digital/` | the digital bar: native 6-bit, d01, a10 | a10, d01 |
| `current_domain/` | a01 to a09, n02, n05, n06: **stopped, unreported, use nothing** | current domain |
| `topology/` | better circuits for n01; comparator noise and droop for c01 (last part unreported, see `docs/architecture/02`) | n01, c01 |
| `sota/lit/` | which claims of the outside survey have evidence? | x_ tiles |
| `sota/wave/` | sum segments in the analog domain (R1, R2, pair lines) and sampling noise | c05, c01 |
| `sota/digit/` | one pass per word, level bus, MOS levels | c01p, c05 |
| `sota/pair.py`, `sota/c01m.py` | independent models used to check the above | c05, c01 |
| `asap7/`, `moscap/` | ASAP7 device card, MOS capacitors, digital column, sizing | c05 on ASAP7 |

Some scripts in `charge_static` and `current_domain` read `arch/<view>.va` directly: those paths moved to `arch/<view>/<view>.va` on 2026-12-01. Check out commit `cd2ca60` to run them unchanged.
The `SHA256SUMS` files record the files as their authors left them.
