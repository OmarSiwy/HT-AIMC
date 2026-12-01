# Brief: combinations with the winner (c06_pair64)

Read first: `docs/architecture/README.md`, `02-winner.md`, `05-combine.md`, `06-lessons.md`, `experiments/README.md`. Code: `experiments/asap7/compare7.py` (one sizing rule for every tile), `experiments/charge_cell/pair.py` (accuracy with the network in the loop), `comparator7.py` (transistor-level comparator speed), `digital/` (cell energy, synthesis).
Baseline, full-budget (192 sequences x 4 draws), D <= 0.033 and worst layer >= 26.6 dB: c06 = pair of 64-row lines, one pass, n = 2.0: 38,600 TOPS in 100 mm2 (slow 24,800, fast 42,300), 822 TOPS at 256 x 256, 63 TOPS/W, 2.13 mm2. Digital bar: 25,500 (slow 20,700, fast 28,500), 12 to 18 TOPS/W, 880 TOPS.
Ranking: TOPS in 100 mm2 first (10 % band), then TOPS at 256 x 256, then TOPS/W.

Rules
- Write only in `experiments/combos/<your name>/`. Copy compare7.py and pair.py there if you must change them; never edit the originals, `experiments/accuracy_floor`, `arch/`, `lib/`, `tb/` or `docs/`. Scratch: `$SCRATCH/combo_<your name>` (SCRATCH=/tmp/claude-1000/-home-omare-Documents-Projects-Research-HT-AIMC/0a750a55-d20a-474a-8388-47784607e323/scratchpad). No commits, no pushes, no other agents, no kill by name, no deletion outside your own files. Stop below 15 GB free disk. At most 5 processes, one thread each.
- **Do not rank on a small run.** Calibrate at NSEQ=192 DRAWS=4 with D <= 0.033 and worst layer >= 26.6 dB, the same margin as the baseline, or the comparison means nothing. A 96 x 2 calibration over-estimated the winner by 18 %.
- Count every sampled node (one per line), every comparator core, every switch that has to settle, every capacitor, in area and noise. Use the simulated comparator decision time at YOUR capacitance and fins (`comparator7.py`; 20 uV, all corners), not a formula.
- Report at typical, slow (SS/-40/0.63) and fast (FF/125/0.77), with the sensitivity sweep of compare7 (`SWEEP`), against c06 and the digital bar at the same corner. Give A, B, TOPS/W, area split. A gain smaller than 10 % of B is inside the band: say so.
- Marks: [sim], [model], [derived], [assumed]. Say what you could not test, and every choice made after seeing results. Verify your own model against pair.py on c06 first (it must give D 0.031 and 28.4 dB at 192 x 4).
- Write `record.md` (at most 120 lines) with the block diagram in words, the numbers and the verdict: adopt, keep as an option, or drop. Stop editing when you report. Reply in at most 25 lines.
