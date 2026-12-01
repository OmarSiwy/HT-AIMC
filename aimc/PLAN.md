# AIMC analog flow: Verilog-A to GDS on sky130

Status: phases 0 and 1 closed, G0a provisional (delegated). Phase 2 running. G0 unsigned by a human.
Flow: `skills/analog-design-flow/SKILL.md`. Read it before any phase.

## Goal

Analog in-memory tile that replaces the digital systolic array.
Objective order: (1) throughput, (2) TOPS/mm², (3) TOPS/W. Accuracy is a floor, not an objective.
Kit: sky130A. Every number is derived from a kit card through gm/ID, so another kit is another card.

## Where things stand (checked 2026-11-30)

- `nix develop` at the repo root gives magic 8.3.703, netgen 1.5.331, klayout 0.30.13, ngspice 45,
  vacask + openvaf-r, vera 0.23.0, and since phase 0 numpy, scipy, klayout.db, yosys, iverilog and gmidw, sprack, cktimg, rla.
  `PDK_ROOT` is ciel 8afc834 with `sky130_fd_pr` and `sky130_fd_sc_hd`. Use no other kit copy:
  `~/.volare` is a different version (fa87f8f).
- ESPice is not in the shell (source at `EDA-Tools/Simulator/ESPice`, no release binary in `sources.json`).
- **layoutrack is not used** (user, 2026-11-30). KLayout and Magic directly. `rla.sky130` and
  `rla.verify` need layoutrack, so only rla's kit-free core is available.
- **Verilog-A for ngspice compiles with VerA only** (`vera --emit-osdi`). The shell's openvaf-r runs `@(cross)` and
  `@(timer)` bodies at every evaluation with no error, misplaces `transition`, and rejects `$rdist_normal`,
  so compiling there does not mean correct (`study/phase0/cosim`). Reproduced by the orchestrator: cross,
  timer, transition, the native-vs-VA check at tt and ss, the bench-as-ports run at 10p, and stop/fix on c01.
- Known limits of VerA OSDI in ngspice: "Timestep too small" when a timer lands one rounding residue
  before a step (a one-line fix exists, `study/phase0/cosim/boundstep.diff`; not applied, `ask` at G0a);
  no `$strobe` or `final_step` output, so checks read saved nodes; start from DC.
- Deck cost: ngspice expands all 51 sections of `sky130.lib.spice` (about 100 s). `flow.py run` includes
  only the wanted section. The `mc` section fails for `nfet_01v8` on ngspice 45: use `*_mm`.
- Schemify `builtin/`: sprack `_core` is built. secular (`rla`) and layoutrack `_core` are not.
  gmidw and cktimg are pure Python. By plain `PYTHONPATH` gmidw, sprack, cktimg and rla fail to import;
  layoutrack imports (its core is loaded lazily). The flake now builds the other four as packages.
- `tb_ml_layer.va` drives format-Q views only (c01, d01, c04). The 18 round-one views have no ML bench.
- gm/ID tables: sky130 `nfet_01v8`, `pfet_01v8` at tt, 27 °C only (`gmidw/tests/golden/sky130/`).
- `aimc/` models have been executed by `sim/vamini.py` only, never by VerA (`README.md`, Status).
- Every timing, energy and area constant is typed, not derived: tile parameters
  (`t_bit = 250p`, `t_dac = 300p`, `c_u = 0.15f`, `v_ref = 0.8`), `AREA` in `sim/scale.py`
  ("16 nm-class guesses"), `ASSUME` in `sim/scale_codesign.py` ("3 nm-class guesses").
- Round one (a01..n08) and round two (c01, c03, c04, d01) were never ranked on one table.
- The benches check 4-bit activation codes (`XMAX 15`). The density and ML numbers assume 8-bit.
- Machine: 16 cores, 15 GB RAM, 53 GB free (disk 95 % full).
- `aimc/` is committed on `aimc-flow`. `flake.nix` is the user's uncommitted file; do not commit it.

## Definitions to sign at G0 (defaults)

- Throughput is given as **two values** (user, 2026-12-01): A, TOPS at 256 × 256 = 2·K·N / (passes · t_iss); B, TOPS at the same area
  (TOPS/mm² × 100 mm², inclusive area, `study/AREA.md`). First instruction: "When we compare TOPS, we compare them at the same area usage"; second: "give two values then 256x256 and same area".
- Issue interval for ranking is the tile's own `t_iss`, derived from the card, never the value the bench
  measures on its 50 ps grid: that quantisation is up to 11 %, as large as the band (models agent, phase 0).
- Order is lexicographic with a band (user, 2026-12-01: "Both, but TOPS in 100mm^2 is preferred more."): one tile beats another on TOPS in 100 mm²
  if more than 10 % ahead; inside the band TOPS at 256 × 256 decides, then TOPS/W. The frozen row tops_mm2_vs_digital gates on TOPS in 100 mm².
- Accuracy floor: SNR ≥ 26 dB, clipping ≤ 2 % (the `tb/tb_ml_layer.va` criterion), at every corner.
  The bench drives format-Q views only, so phase 1 must make one floor that every surviving view is
  measured by before it ranks anything. Today a01..n08 are checked only on synthetic 4-bit format-A data,
  and only c01 and d01 share the 26 dB layer floor, so a ranking across both groups does not exist yet. A view that cannot be measured by it is not ranked.
- Bar to clear: the digital baseline (d01, a10) on the same kit, format and floor.
- Corners: every process section in the kit's own `sky130.lib.spice` (`sprack.PDK.entries()` lists tt
  only) × {−40, 27, 125} °C × VDD ± 10 %.
  Mismatch as seeds on the `_mm` corners. Margin per spec row: 20 % relative unless the row says otherwise.

## Kit-independence contract

Three layers. Only the first changes per kit.

1. **Kit card** `flow/kit/<pdk>/`: one `.glut` per device per corner (gmidw), plus `card.json` with
   switch R_on·W at V_DS = 0, A_VT and A_β from the kit's mismatch Monte Carlo, capacitor density and
   matching, sheet and wire R and C per layer, rule pitches (Magic tech file or KLayout deck, file and line), supply, FO4.
   Generated by script. Never edited by hand.
2. **Primitives** `flow/prim.py`, card in, number out: regeneration τ from f_T and load ratio,
   settling from R_on·C to N bits, kT/C, comparator noise from g_m/I_D, offset from A_VT / √(WL),
   capacitor size from matching, wire RC, area from W·L plus pitches. One assert-based self-check.
3. **Intents** `blocks/<block>/intents.toml`: g_m/I_D, I_D or I_D/W, L rule, ratios, capacitor sizes
   as kT/C or matching multiples. Widths are solved at build time, per kit, per corner. Never stored.

Check that it holds: the same `derive.py` scripts run on a second card (ASAP7, devices only).
Build that card in phase 0 if `gmidw.characterize(sprack.PDK("asap7"))` runs first try. Else defer to G7.

## Harness

`flow/flow.py` stands in for Schemify's verbs until the editor is ready. One file, stdlib plus the
`builtin/` libraries. Delete it when Schemify provides the verbs.

| Verb | Filled by |
|---|---|
| `status`, `log` | `flow/log.jsonl`, `flow/frozen.sha256` |
| `caps` | tool versions, kit, corners, tables present |
| `lut` | `gmidw.Lut` on the card's table for the named corner |
| `view` | bench includes `blocks/<block>/view.<beh|sch|ext>.spice` |
| `run` | sprack jobs, corners and seeds in parallel, into `runs/<id>/` |
| `gate` | checks frozen hashes, recomputes each spec row from raw data, prints slack per corner |
| `render` | cktimg (netlist), klayout (layout) |
| `ask` | AskUserQuestion |

Layout per block: `blocks/<block>/{spec.toml, decision.md, intents.toml, model.va, bench.py, gen.py, checks.py}`.
Tile level stays in `arch/`, `tb/`, `sim/`.

## Benches

- **Tile, architecture level.** `tb/tb_aimc_tile.va` and `tb/tb_ml_layer.va` on VerA. Frozen at G0a.
  A child's measured value enters as a parameter override; each tile parameter already names one effect.
- **Block level.** One sprack bench per block on ngspice. The device under test is `beh` (Verilog-A
  through VerA OSDI), `sch` or `ext`. Each bench measures the tile parameters that block owns.
- **Tile, transistor level.** A reduced tile (small NR), every block at `sch` or `ext`, codes compared
  with the golden from the format macros. Used for G1f and G5.

Resolved in phase 0: ngspice with VerA OSDI runs the VA testbench around transistors if the bench's
DUT pins become ports (4 edits) and the checks move to Python on saved nodes. Both, plus the VerA timer
fix, are G0b questions for the human. Without them: a SPICE deck with the same Python checks. Either way
it must be shown equal to the bench on the behavioral tile first, with non-ideal tiles too.

## Phases

One orchestrator (the main session). Subagents do not spawn subagents. The orchestrator launches
each wave, runs every `gate`, and parks at every DECIDE.
Caps per wave: 5 research, 4 simulation, 3 layout.

### 0. Bring-up. RUN. 4 agents in parallel

| Agent | Work | Done when |
|---|---|---|
| harness | Write `flow/flow.py`. (The flake was done by the orchestrator first.) | `flow.py caps` inside `nix develop`; its self-check passes |
| kit | `gmidw.characterize` at every corner for the 1.8 V devices (standard and lvt). Switch, mismatch, passives, wire RC, pitches, FO4. Write the card and `flow/prim.py`. | Card regenerates from one command; self-check passes; gm/ID 15 at L 0.5 µm, 10 µA reproduces 3.8814 µm at tt |
| models | `./run_all.sh` on VerA. Compare every metric with `sim/results/`. | Table of views: compiles, ideal bit-true, metric delta. No fixes |
| cosim | Smallest example of a Verilog-A bench around a transistor netlist, on ESPice and on ngspice with OSDI. | One page: what runs, what does not, exact error text |

A view that fails on VerA or disagrees with the mirror is an `ask`, not a patch.

### 1. Tile spec. Stage 1 at tile level. RUN, then DECIDE (G0a). 1 agent

Draft `spec.toml`: the definitions above as rows with condition, target, margin, unit and measurement.
Sensitivity sweep with `sim/budget.py`'s method on all 22 views: move each parameter by its margin,
record which spec moves. Orchestrator presents it; the human signs; hashes freeze.

### 2. Architecture. Stage 2 at tile level. RUN, then DECIDE. 5 + 1 + 2 agents

Five family agents in parallel, each writing `study/<family>/{derive.py, params.json, record.md}`:

| Family | Views |
|---|---|
| charge, static | a05, n07, c01, c04 |
| charge, pipelined and hybrid | n01, n04, n08 |
| time domain | a08, n03, c03 |
| current domain | a01, a02, a03, a04, a06, a07, a09, n02, n05, n06 |
| digital baseline | d01, a10 on sky130_fd_sc_hd, from the liberty files |

Each agent, in this order:
1. Kit feasibility: does `sky130_fd_pr` have the device? If not, the view is out, with the reason.
2. `derive.py`: every kit-dependent tile parameter and area from the card through `flow/prim.py`.
3. Two or three measured silicon anchors from the literature, as a sanity check on the derivation.
4. The binding parameter for throughput and the three largest risks.

Agents produce parameters, not calculators. The orchestrator runs the existing `sim/scale*.py`,
`run_mirror.py` and `run_codesign.py` with those overrides, so all 22 views land on one table.

Then one verifier agent with a fresh context, given the cards and records but not the ranking:
rerun every `derive.py`, reject any typed number, recompute the table.

Then a cell spike for the top two: a `klayout.db` generator for the replicated cell, DRC clean, extracted.
Measured cell area, pitch and per-cell line R and C replace the derived ones, and the table is recomputed.
Density and line settling both hang on this cell, so it is laid out before the architecture is chosen.

Decision record: table on sky130, same table on the second card if it exists, sources, runner-up.
The human picks.

**Agent budget from here on** (user, 2026-12-01: later phases should be specific, fewer agents, less usage). At most two agents at a time and one per phase by default;
the orchestrator does what is a few tool calls itself. Loops run in scripts (an optimizer, `flow/center.py`), and an agent only writes and reads them. A verifier runs only where a
decision is made (phases 2, 4, 7 and G7). Evidence and gates are unchanged: fewer agents, same checks.

### 3. Block spec. Stage 1 at block level. RUN, then DECIDE (G0b). 1 agent

Split the chosen tile into fundamental blocks. Per block: `spec.toml` with rows flowed down from the
tile's parameters with margin, plus a pitch row from the cell spike; `model.va` with one parameter per
effect; `bench.py`. The same agent composes the block models into the tile and shows it matches
the tile model on the tile bench before any transistor exists. Human signs; hashes freeze.

### 4. Block topology. Stage 2 at block level. RUN, then DECIDE. 1 agent, only the blocks `study/topology` left open, + 1 verifier

Three literature candidates per block, arithmetic at 1.8 V on the card: headroom, gain, speed as a
fraction of f_T, noise, power, area. Verifier recomputes. One batched question, one block per item.

### 5. Sizing. Stage 3. LOOP per block, leaf first. G1, G1f

One agent for the leaves in turn (a second only for a leaf that is independent and slow), at most two at once. Declared before the first iteration: goal G1 on that block,
budget 20 iterations or 2 simulator hours, stop on pass, no gain in 3, or budget.
Size on the binding corner's table. Hold I_D/W for current-biased devices and read the other corners.
Leaves, then parents, then the transistor-level tile with G1f.
Unreachable spec: back to phase 4's runner-up, which is a DECIDE.

### 6. Centering. Stage 4. LOOP. G2

One script `flow/center.py`: an optimizer over the intents that maximizes the smallest normalized
slack over corners × fixed seeds. Agents set variables and bounds only. G2 is full Monte Carlo at every
corner. The replicated cell signs off at the sigma its count needs, Y_block = Y_chip^(1/N).

### 7. Layout. Stage 5. LOOP to clean, then DECIDE. G3, G4

One `klayout.db` generator per cell. Secular's sky130 examples are reference only. At most two at
once. Magic DRC and the kit's KLayout deck, Netgen LVS with an open-net report, GDS re-read, check scripts on the extracted
netlist. Order: cell, array, periphery matched to the array pitch, tile.
The human sees the first layout at full scale with the list "passes DRC and LVS, could still fail".

### 8. Post-layout. Stage 6. RUN, then DECIDE on the first gap. G5, G6

Extract R, C and coupling. Same benches, every corner, Monte Carlo. First gap: stop and ask, with the
largest contributor and a predicted fix. G6 from simulated currents.

### 9. Minimum. Stage 7. Optional LOOP

Only if G5 leaves slack. Shrink area, then power, with throughput held at spec and a yield floor.

### 10. Sign-off. Stage 8. RUN, then DECIDE. G7

Evidence for the four factors. Export intents and re-solve widths on the second card.
Replace the projected numbers in `docs/density.md` with the extracted tile's.

## Rules in every agent brief

- Read `skills/analog-design-flow/SKILL.md`, this file's phase, and the block's `spec.toml`.
- Run inside `nix develop` from the repo root. Library docs are the READMEs under Schemify `builtin/`.
- A number is a spec row, a `flow.py lut` output (table, corner, index), a kit rule (file and line),
  or a paper (DOI or URL, figure or table). Anything else is marked `ASSUMED` and the verifier rejects it.
- Write only inside your own directory. Never edit a frozen file.
- Report run ids, not verdicts. The orchestrator runs `gate`.
- A missing tool, model or table, or the same tool error twice: stop and report. No workaround.
- Reply in 30 lines or fewer: what changed, run ids, open questions.

## Decisions (signed 2026-11-30)

1. Throughput definition and 10 % band as above: yes. Definition changed by the user 2026-12-01: "When we compare TOPS, we compare them at the same area usage".
2. Activation precision (delegated): **6-bit sign-magnitude, design target**. Measured on the trained
   model: loss +0.287 at 6 bit against +0.262 at 8 bit, +0.391 at 5, +0.766 at 4 (`sim/results/ml_accuracy.txt`).
   6 bit keeps nearly all of the accuracy with a row DAC of 1/4 the levels. One trained model, one seed, so
   phase 1 repeats it over seeds, and every phase 2 `derive.py` also reports 4 and 8 bit.
3. Deliverable: a bare tile macro. No pads, no shuttle pin budget.
4. Commit under `aimc/` at each gate, on branch `aimc-flow`: yes.

## Unattended mode (user, 2026-11-30 night: "go until the end by yourself")

The human is away and has delegated the picks. The orchestrator continues past each DECIDE under these rules.

- Every DECIDE is made by the orchestrator from the written record, marked `PROVISIONAL (delegated)` in the
  decision record with the evidence, the runner-up and what would reverse it. It is never called signed.
- A freeze is committed with "provisional" in the message. The human re-signs or reverses it on return.
- Not delegated, and left as `ask`: any waiver, any relaxed limit, any edit to a frozen spec or bench to
  pass, final sign-off (G7). An unmet spec goes back a stage or stops that branch. It is not lowered.
- Not done without the human: pushes, deleting anything outside this project's own scratch, changes to the
  Schemify or VerA checkouts, `nix-collect-garbage`, changing `flake.nix` beyond tools this flow needs.
  The one exception already asked for: filing the VerA timer bug upstream.
- A stage whose evidence is not there does not start. "The end" may be a clean stop with the reason.
- Stop all simulation if free disk is under 15 GB. Kill only by verified PID.
- Open items for the human, newest last, in `aimc/ASK.md`, one block each: question, evidence, options, pick.
