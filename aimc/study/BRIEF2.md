# Phase 2 brief, shared by the five family agents

Read first: `../skills/analog-design-flow/SKILL.md`, `PLAN.md` (Definitions, Kit-independence contract, phase 2, Rules, Unattended mode),
`study/phase1/spec.toml`, `spec.md` and `floor.md` (all of it, with the amendments), `ASK.md` items 8 and 9, `flow/prim.py`, `lib/aimc_defs.vh`,
and the `arch/*.va` of your views. Priorities: (1) throughput, TOPS on 256 x 256, (2) TOPS/mm2, (3) TOPS/W. Accuracy is a floor.

## Deliver, in `study/<family>/` only
- `derive.py`: card in (`flow/kit/<kit>/`, kit directory is an argument), parameters out, through `flow/prim.py`. Each timing, noise, mismatch,
  capacitance, energy and area parameter of each view is computed from the card at: tt 27 C 1.8 V, and every spec corner's extreme that binds.
  Use one representative set of corners, {tt, ss, ff, sf, fs} x {-40, 27, 125} x {1.62, 1.8, 1.95, 1.98}; say which corner binds each parameter.
  No typed kit number. A non-kit number needs a paper (DOI or URL, figure or table), otherwise it is `ASSUMED` in a separate list.
- `params.json`: per view and per corner, only names the view declares, with values inside the view's `from` range, plus `area_um2` per tile instance
  and per cell with its breakdown, and the source of every entry (function and card entry).
- `results/`: raw output of `study/phase1/floor.py eval VIEW --bits 4,6,8 --params ... --temp K --json ...` at tt and at the binding corners (6 bit at least 2 tile seeds;
  within 0.01 of the bar, or if it decides anything, use the 192-sequence, 4-draw procedure of `finalcheck.py`, copied into your directory).
  Supply is the view's `vdd_nom` where it exists. Do not edit anything under `study/phase1/`.
- `record.md`, at most 150 lines: kit feasibility per view (device absent from `sky130_fd_pr`: view is out, one line why), a back-of-the-envelope
  calculation (a few lines of arithmetic, numbers first) for t_iss of each view, the table (view, corner, D, worst-layer SNR, t_iss, passes, TOPS, area, TOPS/mm2, TOPS/W),
  two or three measured-silicon anchors with citation, the binding parameter for throughput, the three largest risks, what you are least sure of.
- A self-check in `derive.py` (asserts) that runs without arguments.

## Rules that matter here
- The models charge no accuracy for several timing parameters (t_bit, n_il, t_hop, tau_bl, t_conv, t_dac, n06's nbit: see `results/sens_table.md`).
  Bound each from the card: comparator regeneration plus noise and metastability to the code's needs, DAC settling to 1/2 LSB at the binding corner, track time of
  each interleaved channel, line settling with extracted or rule-based line R and C. n_il is bounded by area, clock skew and input loading. A value typed or inherited
  from the model is rejected by the verifier.
- The cold slow low-VDD corner binds latches (tau 123 ps lvt, 365 ps svt at ss/-40/1.62). `settle_time` is valid for small steps only; a large step needs simulation.
  Card FO4 is 3 to 7 % fast. `flow/prim.py` latch prediction is +78 % off at ss/-40/1.62: use the measured values in ASK 8 or your own deck, cite it.
- Units, pin format (A unsigned 4-bit, Q sign-magnitude 3-bit), passes per word and the digital recombination are fixed by `floor.py`. 6-bit words: A needs 2 (off) or 4 (split) passes, Q 2.
- Simulation: `nix develop` at the repo root. ngspice, with the single-section include (`flow.py`: `section_text(lib, section)`), not the whole library. Small decks only. Verilog-A in ngspice is VerA only.
- Do not choose the winner and do not read other families' directories. The orchestrator makes the table.
- Everything you report is in the files; put sha256 of every file you deliver, and the exact command that made each number, in `record.md`.
- **After you report, stop editing.** If you find a mistake later, say so and wait.
- Scratch: `$SCRATCH/p2_<family>/` only, where SCRATCH=/tmp/claude-1000/-home-omare-Documents-Projects-Research-HT-AIMC/0a750a55-d20a-474a-8388-47784607e323/scratchpad . It is shared:
  no `rm -rf` outside your own subdirectory, no `pkill`, `killall` or kill by name, kill only a PID you started and have just checked. No commits, no pushes.
  Nothing outside your directory changes, except your own scratch. Web searches are allowed and must not contain anything about this project or its owner.
- At most 3 simulator processes of yours at a time (five families share 16 cores), one thread each. Stop if free disk < 15 GB.
- Report at the end: 30 lines at most. Give failures, skipped items and choices you made after seeing results.
- A missing tool, or the same tool error twice: stop and report. No workaround.
