# Open questions for the human

Each has evidence, options and a pick. Provisional picks are reversible; waivers and sign-off are not taken.

## 1. VerA OSDI timer bug
"Timestep too small" when a timer lands a rounding residue short (`lib/osdi_dyn/eval.zig:256`). Options: patch in
this project's flake only; fix in VerA. Provisional pick: none needed yet (block-level work does not depend on it).
The one-line workaround was seen to move an event from 1.253 ns to 1.260 ns at a 10 ps step (due 1.250 ns), so any
use of it carries a timer-accuracy check. Filed upstream: https://github.com/Scouren/VerA/issues/136

## 2. Bench pins as ports, checks in Python (G0b)
Needed to run the Verilog-A bench around transistors. Pick: yes, with the original bench kept and the two shown
equal on behavioral tiles, non-ideal included.

## 3. Disk
`/tmp/schemify-verify` was reported at 93 GB by an agent and not confirmed. Not touched. About 29 GB free at 23:00.

## 4. An agent killed by name
p0-models ran `pkill -x xargs` at 22:16:23 and `pkill -f "log/try_"` at 22:14:14 (its own transcript). Any `xargs` of
this user alive then may have lost items. Both open Schemify sessions were notified.

Closed for this session's agents (orchestrator, from their transcripts): the commands harness, cosim and kit had running at
22:16:23 contain no `xargs` in their text, and every other mention found is a search for the word or a message about it. Scripts those commands
call were not all reread. Effect on other processes of this user: still unknown.
More from the kit agent's own transcript (found by the orchestrator, 2026-12-01; not in its report): `pkill -f full2.sh` and
`pkill -P 636808` at 01:05 local, aimed at its own jobs. `rm -rf flow/kit/sky130A` at about 02:57 without checking for others'
files, `rm -rf flow/__pycache__`, and `rm -rf` and overwrites of generic names (old, A, B, t1..t5, run.sh) in the shared
scratchpad. No loss is known: the harness agent checked its files, and the orchestrator's `probe`, `verabug` and
`flake.nix.orig` are present. The agents' briefs did not say the scratchpad is shared; they do now.

## 5. Findings from phase 0 models (accepted; details in study/phase0/models.md)
All 22 views are ideal bit-true. The "raised-stack" build ran all 22; 11 result sets were compared with stock
ReleaseFast or Debug and are identical line for line (recompared by the orchestrator). The other runs are on the
raised-stack build only. Agent conduct: it deleted one log that was evidence and reran it.
- The tile bench segfaults on stock VerA in Debug (stack sized without the time-point count); ReleaseFast runs.
- `tb_llm_1to1` fails 12 of 13 checks on VerA: `cross(.., 0)` fires as vdd ramps off exactly 0, and
  `lib/llm_accel.va:77` is not gated by `en`. Model or tool is undecided (LRM 5.10.3.1). The LLM bench is not in
  the tile flow, so this blocks nothing here. Pick: leave the source alone until the human decides.
- `tb_ml_layer` on c01 does not finish: nested `?:` with integer `/` or `%` doubles VerA's code size per level.
- The bench measures the issue interval on a 50 ps grid, up to 11 % above the tile's own `t_iss` (n08 +11.4 %).

## 6. Two source questions from phase 0 models
- Hoist the weight index in `c01_tall_seg.va:67` and `c04_lora_border.va:66`, so the ML bench finishes on VerA?
  The scratch variant ran in 13 s. The committed source is unchanged. Pick: hoist, but only after the same codes
  are shown before and after. It is a source edit to a bench input, so it waits for phase 1's common floor.
- `run_all.sh` uses Debug, which crashes all 22 tile benches. Pick: `--optimize=ReleaseFast` (4 to 8 h for all
  44 tile runs serially). No edit made.
Decided without asking: rank on each tile's own `t_iss` (PLAN.md), not the bench's 50 ps grid.

## 7. Harness limits (accepted, for the human to know)
- `bench.py` is trusted: it can run any program. Every deciding gate is rerun by the orchestrator from a fresh `run`.
- An agent able to edit raw data and its manifest together can forge a run. Same answer: the orchestrator reruns.
- `scan()` does not check the sign of kit parts' own parameters, and a kit subcircuit named `short` is accepted.
- Parent blocks may instantiate only their own directory's subcircuits. Rule to decide when the first parent exists.
- Transient, one-section against full library (orchestrator, 2026-12-01): identical on all 66 vectors and 2032 time points for
  tt, ff, sf and tt_mm at 27 C and ss at -40 C (inverter chain, cross-coupled pair, MIM, VPP; one seed). Other cases not compared.
- `run` compares sections only for the 8 in compared.json (tt ss ff sf fs and tt_mm ss_mm ff_mm); varactors, rf, esd, other
  sections, 27 C and other seeds were not compared. Author's comparison, 62,393 values at zero difference; not rerun.
- Orchestrator's own probe (28 attacks on a toy block, 2026-12-01): 24 caught or failed. The 4 that passed all used an
  element named in spec `allow_ideal`, which is then not checked at all (negative, expression, parameter, tempco). One of
  them, the tempco, is a legitimate different design. Rule: `allow_ideal` in a deciding spec is a waiver, so it is never
  granted unattended.

## 8. Kit card (phase 0)
**Correction to commit 4e46ba4.** Its message and the checks below were made on the card produced by script 01894aad. The kit
agent edited `build.py` at 03:01, after it had reported, and the orchestrator committed the edited script (73f84ad2) beside the
old card without re-hashing it. So in that commit the card is not the output of the script. The edits were read and kept: they add sample counts,
turn silent skips into errors, and read resistor samples from raw data. Resolved: the orchestrator rebuilt from `git archive`
of the committed files (same script, exit 0): 75 tables byte-identical, 91 of 91 counts as expected, 10 of 20,637 card
values differ from the old card, all resistor mismatch, at most 9.1e-6. That card is the one committed and frozen (provisional). The values checked below are unaffected by the edits as read (agent's comparison: resistor mismatch moves by about 3e-6).
Checked by the orchestrator with its own decks: R_on within 0.4 % (6 points), MIM exact, gm/ID widths (5 corners),
latch tau within 2.2 % once drain junctions are included (12 points; 365.0 vs 365.0 ps at svt ss/-40/1.62). MIM and tau
use the same kit models, so they check the arithmetic, not the silicon. Pair mismatch, 3 cases of 200 pairs at one current:
2 inside the card's range over gm/Id 5 to 15, the third 4 % below it (gm/Id at that current not computed; sampling error about 5 %).
- **Card FO4 is 3 to 7 % fast** against a longer chain with the same junctions (6 points). Likely cause, not isolated: the
  card reads an early stage with a sharp input edge. Use it with that margin.
- `sf` in this kit is fast NMOS and slow PMOS; `fs` is the reverse (saturation current: n 0.584/0.419, p 0.135/0.266 mA).
- tau is 365 ps (svt) and 1365 ps (hd) at ss, -40 C, 1.62 V, against 17 ps typical: the binding corner is cold, not hot.
  How to keep latches fast there is a phase 2 question, not settled here.
- VDD +10 % (1.98 V) is outside the kit's 1.95 V model range. Proposal pending in phase 1's spec, `ask` at G0a.
- Not checked by anyone: thermal gamma, A_beta (up to 2x with fit window), published A_VT.
- A rebuild gives the same data but not always the same bytes: threads write `card.counts` in finishing order. Decided: compare
  parsed data, fix the ordering at the next re-freeze. The kit agent's own from-empty build of the frozen script was compared with the frozen card that way.
- About 1.4 GB in `/tmp/nix-shell.*/kit_*`, probably the kit agent's. It asked to delete what it can show is its own. Not approved:
  it says one could be another build's, and 1.4 GB does not change the disk position. Delete by hand if wanted.
- Further from the kit agent: before the added assertions, sample count 200 was a typed constant, simulator return codes were not
  read and a Magic or noise failure became an empty entry; it killed one build at about 01:20 without checking its simulators
  died. No name-based kill or delete of its own was authorized.
- Kit agent's own list (its report, partly from memory, not all rechecked). Repo: `flow/kit/sky130A` moved 23:32 and 00:05, `rm -rf` 02:57;
  `flow/kit/__pycache__` 00:04, 00:55, 02:57; `flow/__pycache__` 00:55, 02:57; its own `decks/dbg_cov.sp` 23:02. Shared
  scratchpad removed: `old` (23:32, 00:05), `kt2` 01:05, `A`, `B`, `second` 01:11, `A`, `B` 02:08. Overwritten 22:07 to 02:57, none checked first:
  env.sh, nix.env, run.sh, run2.sh, g.log, lm.log, full*.sh/log, patch*.py, cmp*.py, t_*.py, go_*.sh/log, script.sha, pids, web/, t1..t5, kt, tmp.
  `kill 636808` at 01:05 without checking the process. Three statements in its first report were withdrawn by it: "frozen-ready", "byte-identical on rebuild", "200 samples" measured.

## 9. G0a, tile spec and floor (phase 1). PROVISIONAL (delegated), not signed
Correction: the freeze in 42a099b had an invalid margin ("0%", must be > 0) in snr_layer_min_6b: committed without reading the validator. Now 0.1 dB (slightly stricter). Nothing had used it.
Frozen: study/phase1/{spec.toml,floor.md,floor.py,engine.py,net.py}. Evidence: 21/21 verdicts byte-identical from a clean rebuild, controls pass,
independent d01 program agrees on all four draws, engine equals vamini on 22/22. Not rechecked by the orchestrator: VerA confirmation (5 cases, read not rerun), sens.py, the 4- and 8-bit table.
- **6 bit stands.** 8 bit is better by 0.025 to 0.031 nat in all 6 training seeds (about a tenth of the 6-bit loss over float). Corpus and noise model limits in floor.md.
- **D <= 0.05 nat, gate at 0.04** (PLAN's 20 % margin). Reverses if you want a different bar. 7 views clear 0.04 at shipped values at one-sided 95 %; c01 does not.
- **Per-layer SNR >= 26 dB kept as a row, read as every layer.** tb_ml_layer tests one layer; D <= 0.05 alone would have dropped the row. c01, c04 and n06 fail it at
  shipped values (24.2 to 24.3 dB). Your call: every layer (frozen), pooled (28 dB is what D = 0.05 implies), or drop it.
- **Digit mapping v2 accepted.** It was changed after v1 results. It scales each pass's digit to fill the pins, which any implementer would do, and a control matches
  prediction (5.78 vs 5.82 dB). Under v1 only d01, a10 and a07 pass.
- **Digital bar is 6-bit native, not 2-pass d01**: phase 2's digital family must design it. The shipped-values ranking (d01 131 TOPS, best analog 65) is against an easy bar.
- **+10 % VDD**: 1.95 V and 1.98 V both kept; 1.98 V is extrapolated and labelled so.
- **Timing parameters that no accuracy charge bounds** (t_bit, t_hop, tau_bl, n_il, t_dac; n06 nbit): each phase 2 derive.py must bound them from the card. Verifier rejects a typed one.
- n04 and n08 hard-code YLSB = 4; other ranges need that fixed first. `corpus/` (VerA docs text) and `work/` (349 MB of builds) are not committed.

## 10. Phase 2, notes as the families report (nothing decided here)
- **The per-layer 26 dB row (item 9) decides a factor of two.** Every 2-pass `off` run of n01, n04, n08 fails it (16 to 23 dB). Without it, at the 0.05 bar, n08 `off`
  (D 0.040 to 0.042, all five corners run) would count at 60 to 102 TOPS instead of 30 to 51 in 4-pass `split`. At the gate's 0.04 it is unresolved. n01 and n04 `off` do not gain that way at
  their slow corners (D 0.061, 0.094). If you relax the row, rerun the families' table: the ranking changes.
- `floor.py`'s `best` ignores that row. The orchestrator added the row after floor.py was written and did not notice. All families were told to pick the mapping from all rows.
- charge_pipe checked by the orchestrator in a copy: params.json byte-identical from derive.py; 2 of 28 verdict rows (n01, n08, ss/125/1.62, split) byte-identical. Decks not rerun. Its converter noise
  (0.14 to 0.24 LSB) is calculated, not simulated; at 0.5 LSB n01 and n08 fail the per-layer row, at 0.98 (a 28 nm measurement, other LSB size) all three fail.
- PLAN says subagents do not spawn subagents. charge_pipe, time and digital each started one web-fetch helper. Prompts read: paper URLs and questions only, nothing about this project or its owner.
- charge_pipe continued after two tool failures in a row where the brief says stop. Cause was its own decks (bad start, then failed operating points that exited 0); both kept, runner now refuses them.
- Disk went from 21 to 50 GB free between 07:51 and about 08:33 local. No logged phase 2 agent deletion explains it (theirs are their own scratch). Cause not known.
- **digital (reported 08:52): the bar is native_fast, 6-bit words in one pass: 97.9 TOPS tt, 44.5 ss/-40/1.60, 148.9 ff/-40; 246 mm2, 0.40 TOPS/mm2, 0.33 TOPS/W (tt).** Estimate, not laid out: synthesis plus
  an unrouted placement; own uncertainty 88 to 125 TOPS at tt. Checked by the orchestrator: self-check, files unchanged since report, and its accuracy with a separate program (D equal on 4 draws, 0.0066; worst layer 36.1 dB).
  Not checked: its timing (own STA, compared by its author with ABC on one cell chain, 6 % fast at ss), power (liberty against SPICE 1.15 to 2.65x), area.
- The typed clocks were 2.5x (d01) and 2.0x (a10) too fast at tt.
- 294 W at tt, 1.2 W/mm2: the spec has no power limit row. **Question: should the bar (and every tile) carry one?** Not added by me: a new row can only be yours. If you set one, the bar drops and analog may gain.
- a10 with the shift-only output that is in its area fails the floor (D 0.073). Its passing floor_a10 files assume an output multiplier that is not in the area. a10 is not the bar.
- Its author says the digital generator and placement were improved four times after seeing results, each time faster, and the fast/dense/cool rule was written after a preliminary sweep: the 97.9 carries selection.
- It used more than 3 processes at times.
- At this point every analog result in (charge_pipe, 24.8 to 51.0 TOPS) is below the bar in TOPS at its own corner; TOPS/W is above it, and TOPS/mm2 is above it for n01 only (tt). The first priority is not met by what has reported. Others are still running.
- digital, correction by its author after the mapping message (08:53): a10 as synthesised is 16.1 TOPS tt (4-pass `split`, worst layer 26.7 dB), not 32.2; its 2-pass rows need a bias constant that is not in the area.
  Native at 8 bit needs a per-column accumulator not in its area. The bar (native_fast, 6 bit) is unchanged. Files: only record.md and results/sha256.txt changed and select_map.py, results/selection.json added;
  params.json, derive.py and the sweeps are the ones checked before. Scratch: it deleted 142 of its own sweep netlists (list kept) and compressed 450 files. Nothing outside its scratch.

## 11. Throughput at equal area (user, 2026-12-01)
Applied: spec row `tops_mm2_vs_digital` replaces `tops_vs_digital`, PLAN definitions updated, `study/AREA.md` sets what area includes, all families told. The earlier TOPS table, including "digital leads", is not the ranking any more.
Not final: n01 as reported is 0.634 TOPS/mm2 at tt (digital 0.415) and 0.430 at ss/-40/1.62 (digital 0.185 at ss/-40/1.60). Its area leaves out recombination, block adders, the per-tile output scale and the reference. Digital includes
weights and block adders. The missing part was guessed by the orchestrator at about a quarter of n01's area (not computed), which would leave n01 ahead but narrower. Families asked to recount.

**Two values (user, later the same turn: "give two values then 256x256 and same area").** Every table carries A (TOPS at 256 x 256) and B (TOPS in 100 mm2). `study/AREA.md` and PLAN say so.
Question: when A and B disagree, which gates and ranks? The frozen gate row is B, from your first message. A was the gate before it. Nothing is picked until you say.
As reported, tt, not inclusive for analog: A: digital native_fast 97.9, n08 51.0, n01 42.1. B (TOPS in 100 mm2): n01 63.4, digital native_dense 41.5, native_fast 39.8, n08 22.8.

**Withdrawn 2026-12-01 (after the tables above and in item 10): digital clocks and analog MIM areas.**
- Digital: the path register -> forwarding buffer -> the next column's register was never a timing endpoint (verified in `study/digital/sta.py`: endpoints are register inputs only). Author's numbers: native_fast slower by 36 % tt,
  61 % ss, 34 % ff (97.9 -> about 72 TOPS tt, 44.5 -> about 28 ss); native_dense tt and ff ok, ss 5.8 % slower; d01 12 to 40 % slower; a10_fast ok; four designs not checked yet. Corrected rows to come, with resizing. ASK 10's 97.9 / 44.5 / 148.9 are withdrawn.
  The clocks "replaced the typed ones" statement stands for d01 and a10 only as a typed-was-too-fast direction.
- charge_pipe: cell areas used 0.84 um plate spacing (card rule capm.2a). Each plate has its own driven bottom plate, so the KLayout deck's capm.2b/2b_a (1.2 um, `sky130A_mr.drc:810-822`) applies. Read and confirmed. Cell n01 388 -> 537 um2, n04/n08 181 -> 267
  (author). Orchestrator's recompute of the tiles with those cells, rest unchanged: n01 75,855 um2 (+17 %), n04 57,288 (+12 %), n08 224,625 (+3 %). Before the missing items of study/AREA.md.
- The frozen kit card carries capm.2a only and calls the KLayout deck "agreeing". The orchestrator checked the card's MIM density and not this rule. **Card gap: add capm.2b, 2b_a and Magic capm.11 at the next re-freeze.** Any other family that uses MIM
  with its own driven bottom plate has the same error; charge_static and current_domain told.

**Digital, second correction (its author, 09:1x): re-sized with the missing endpoints, 5 seeds.** `study/digital/results/retime.json`. native_fast t_clk tt 1.28, ss 2.93, ff 0.84 ns (area +2.1 %); native_dense 1.59, 3.55, 1.02 (+0.2 %).
So the "36 to 61 % slower" above holds for the old sizes only. Corrected, both values (area: tile area times the column area ratio; own arithmetic): native_fast A 102.4 tt / 44.8 ss-40, B 40.7 / 17.8; native_dense A 82.5 / 36.9, B 41.6 / 18.6.
Files: gen.py, dflow.py and sta.py were changed for this, so the orchestrator's earlier checks of those three do not cover the new ones. d01_fast at ss/-40: retime.json says 2.67 for the reported design, params.json and the first record say 2.76; asked.

## 12. Topology (user, 2026-12-01: "the architecture high level is good"; a Fable agent on the weak spots of the topology)
Launched: `topo-fable`, scope n01's blocks only, high-level structure fixed, output in study/topology/. A high-level change it finds necessary is only reported.

## 13. charge_pipe recount, inclusive area (2026-12-01, ~09:50). Supersedes the n01 figures in items 10, 11
Best passing n01: NR 32, one fixed LSB of 4, n_il 6, M 3: 83.2 mm2, A 38.6 TOPS tt, B (TOPS in 100 mm2) 46.4 tt, 23.3 ss/-40, 26.3 ss/125, 62.6 ff/-40, 50.7 ff/125. Orchestrator reran: params_nr32_lsb4.json and area2_nr32_lsb4.json byte-identical;
2 of its accuracy rows (ss/125 and fs/125, NR 32, 192 x 4) reproduce. NR 16 as first used: B 36.6 tt, BELOW digital native_dense 41.6. NR 64 is fastest at slow corners (27.9 ss/-40) but fails the per-layer row (25.8 dB, needs 26.1).
- **At same area against digital native_dense: tt 1.12x, ss/-40 1.25x, ss/125 1.20x (digital is ss/100), ff/-40 0.97x, ff/125 0.78x. The frozen row says "same corner, every corner", needs 1.1x at every corner: n01 FAILS it at both ff corners.** Question for the user: judge each tile at its own slowest guaranteed clock (then
  n01 1.25x, digital 1.0x at ss) or at every corner? The row is frozen at the second; it is yours to change.
- Not safe: converter noise (calculated, +25 % fails), MIM over logic (31.0 tt if not allowed, then below digital), FO4 counts assumed. +12 % at tt is at the edge of the 10 % band.
- 'The missing part is about a quarter of n01's area' (orchestrator) was wrong as a basis for a lead: at NR 16 the inclusive B is 36.6, the orchestrator's estimate was 43.

**Current domain, scope cut (orchestrator, user wants less usage).** Its own early figure is about 12 TOPS per 100 mm2 at tt inclusive (a01, A 5.5), not checked, 3.4x below digital. Told to bound the other views instead of running them, and
to report within 40 minutes. Consequence: the views it drops are ruled out on arithmetic bounds, not on measured corners. Earlier status: one shared-scratchpad file at the top level for about a minute, and four processes at times.

**Current domain stopped by the user (2026-12-01, about 10:20 local)**, not just cut. Its files stay in study/current_domain as it left them: no report, figures unverified, its own last message said to use nothing from there. Decision on it: excluded from the ranking for lack of a report.
No process of it was found after the stop. Reopening it means resuming or relaunching.
p2-pipe is running again: the A/B message sent earlier reached it after its recount report. It is searching its best design for A and for B, so charge_pipe files have moved since the orchestrator verified them (snapshot kept). The recount figures in item 13 are from the verified snapshot.

## 14. charge_static reported (2026-12-01 ~10:33); c01 leads, not yet safe
Values (author; orchestrator reproduced params.json byte-identical and the c01 A 4-draw verdict at sf/125/1.62; other verdicts not rerun): c01 A, 2 passes, 64 rows, 29.2 mm2 inclusive, range hardware not counted yet (amendment in progress):
A 62.3 TOPS tt, 31.7 ss/-40; B 213 tt, 109 ss/-40 per 100 mm2. Digital B 41.6, 18.6. Ratio 5.1x and 5.9x; every inclusive change so far would have to cost c01 4x its area to bring it level. At 256 x 256 digital leads (102 tt, 44.8 ss).
TOPS/W 6.5 tt is WITHOUT 7.5 W of reference-buffer power (author's figure). 128-row version B 170 (D at gate unresolved). a05 and n07: too slow.
Orchestrator's own tests on c01 A (96 sequences, 2 draws): power-of-two scale passes (28.3 dB at sf/125, 29.6 tt), one fixed LSB of 4 passes (26.6, margin 0.5 dB), fixed 2 and 1.66 fail. Per-column offset of 0.2 mV fails the per-layer row at fs/125 (25.3 dB).
**Open risk: line droop. Author's estimate 0.69 mV raw at fs/125/1.62 (not differential), LSB 0.27 mV, not charged. Asked to simulate the differential droop.** Also not simulated: comparator noise; 57 of 60 corners of accuracy not run.
- The cell accounting (48 transistors at 0.8455 um2 each, 0.9 array utilisation, standard-cell-like density) was checked for consistency with n01, which uses latches of standard cells; the array's write access is in neither.
- A family's messages are read only when it goes idle or between tool calls, so instructions sent during a run reach it late (p2-charge read five of mine after its report). Amendments in study/charge_static/amend/ keep reported files unchanged.
- topo-fable redirected from n01 to c01 (the leader), per what the orchestrator had told the user it would do.
- p2-pipe stopped by the orchestrator (c01 dominates n01 in A and B; saving usage). Its last, unreported work is in study/charge_pipe as left; the verified figures are those of item 13 (snapshot p2chk/pipe2.sha).

## 15. charge_pipe final (2026-12-01, reported 10:34, read later). Supersedes item 13's "best" and the sentence in item 14 about dominance
Best A: n01 NR 16 sizes x2 53.5 tt / 32.5 ss-40 (B 35.9/21.9); n08 x2 60.7 tt / 37.4 ss-40 (B 17.7/10.9). Best B: n01 NR 32 46.4 / 23.3. n04 8.7. All 36 rows pass accuracy by its account (not rerun by the orchestrator except 2 earlier).
TOPS/W it gave earlier (n01 1.33, n08 1.04, n04 0.81) are withdrawn by its author (energy code missed flop clock pins and some vector nets); now n01 B 1.09, n01 A 0.63, n08 0.29, all still called upper bounds.
- "c01 dominates n01 in A and B" (items 14 and the orchestrator's message to the user) is false for A: at ss/-40/1.62 n08 x2 (37.4) and n01 x2 (32.5) are above c01 A (31.7); at tt c01 62.3 is just above n08 60.7. In B c01 is far ahead of every charge_pipe design (213 tt, 109 ss-40 against at most 46.4, 23.3).
- NR 32 x2 not evaluated (tool error twice, it stopped as told). NR 8 excluded by its own line-swing criterion.

## 16. digital, equal-area bar (2026-12-01, reported 11:01). Supersedes item 11's digital figures
Best digital TOPS/mm2 per corner, native 6 bit one pass, inclusive area, 5-seed median: tt 0.423, ss/-40/1.60 0.192, ss/100 0.216, ff/-40 0.692, ff/100 0.693 (B: 42.3, 19.2, 21.6, 69.2, 69.3). d01 best: 0.336, 0.146, 0.166, 0.523, 0.516. First two reports contained untimed paths and are invalid (author).
A bar unchanged: native_fast, 102 tt / 44.8 ss-40 (from retime.json, its values). Its own uncertainty on B: +11 to 18 % if wires are isolated. Orchestrator checked: self-check passes, hashes, arithmetic of the table. Not rerun: the synthesis and timing.

## 17. charge_static amendment (2026-12-01 ~11:03)
c01 A with a power-of-two range: 30.3 mm2, A 31.7 ss/-40 and 62.3 tt, B 105 and 205, D 0.0272 +- 0.0044 at sf/125 (clear). TOPS/W with reference buffers 2.3 to 2.7 (the 6.5 to 8.1 of the report was too high). c01 128 rows B 164 to 360, passes the gate by a fifth of its s.e.: not called passed. c01 A is the safe choice.
Orchestrator: hashes consistent, reported files unchanged, the pow2 rule agrees with its own earlier tests (item 14). Not rerun: amend.py. Droop message (item 14) was sent after the amendment and is not in it.

## 18. digital final (2026-12-01 ~11:12). Supersedes items 11 and 16
A (256x256): native_fast 98.3 tt, 45.2 ss/-40, 51.4 ss/100, 149.7 ff/-40, 154.6 ff/100 (the resized netlist). B: best 42.0 tt, 19.2 ss/-40, 21.5 ss/100, 69.1 ff/-40, 69.3 ff/100. TOPS/W 0.33 to 0.83 depending on point.
d01_fast 2.674 (column) vs 2.76 (tile): explained, two different quantities. ABC cannot check the forward path fully; its own ngspice path is 31 to 52 % faster than its STA (no layout parasitics). Orchestrator: hashes and arithmetic checked; synthesis and timing not rerun.

## 19. topology study of n01 (Fable agent, reported ~11:15, scope n01; no longer the leading tile)
No block topology beat the present ones. Two sizing changes (cell driver gate fanout 4, 64-unit CDAC) give, in its own re-run at equal benches, A +15..+38 %, B +28..+54 % over the baseline at the same corners (its inclusive area 139,320 um2 per tile for the baseline it copied; not compared with charge_pipe's newest).
2-pass mode cannot be fixed inside the blocks (needs offset, noise and drift it could not reach). Comparator noise simulated (LTV ISF on the transistor deck, not transient noise): 552 / 351 / 504 / 499 uV at tt / ss-40 / ss125 / fs125, 0.58 to 0.80 of the card formula. Not checked against silicon.
Its "for the user" item (signed pin digits, 2 passes, about 2x): **c01 already has that structure** (complementary row wires, sign and magnitude pins, 2 passes). So no pin-format change is needed for the leader. Orchestrator: hashes and frozen files consistent; nothing rerun.
It now has the c01 redirect (message item in ASK 14).

## 20. time domain: closed by the orchestrator from its files (2026-12-01 ~11:15), no report. Corrected at 11:17: the first version read three log lines and named one passing sizing; three pass
n03_tdac search (its own rule, 6 sizings, 8 corners, 48 sequences, 2 seeds, split 4 passes): 8/8 corners pass for wa2_l0.75, wa2_l1 and wa3_l1; 5/8, 4/8 and 1/8 for wa3_l0.75, wa2_l0.5, wa3_l0.5. Values in the next line. No 192-sequence run was done. Files unverified; the agent was idle without knowing its jobs had finished.
a08 and c03 have no record (a08's shipped typed value was 3.9 TOPS; c03 unranked).
A / B (TOPS / TOPS in 100 mm2): wa2_l0.75 tt/27/1.8: 19.9 / 16.9 (117.8 mm2); wa2_l0.75 ss/-40/1.62: 12.7 / 10.8 (117.8 mm2); wa2_l1 tt/27/1.8: 15.7 / 11.8 (132.8 mm2); wa2_l1 ss/-40/1.62: 10.1 / 7.6 (132.8 mm2); wa3_l1 tt/27/1.8: 21.9 / 18.0 (121.8 mm2); wa3_l1 ss/-40/1.62: 14.0 / 11.5 (121.8 mm2)
Digital B 42.0 tt, 19.2 ss/-40; c01 205, 105. n03 is below both at every one of these corners.

## 21. charge_static second amendment (2026-12-01 ~11:35): droop unmeasured and worse than thought; a05 and n07 withdrawn
c01 A, power-of-two range, 14 corners at each rule's smallest LSB, droop NOT included: ss/-40/1.62 A 30.9, B 102, TOPS/W 2.3. Fixed LSB 4 without range hardware passes c01 A and c04 A with about 0.5 dB. c01 B and 128 rows fail or are unresolved.
Droop: its deck failed twice and it stopped (right). The longest hold is the sampled CDAC, 17.2 ns: an upper bound of 4.9 mV at fs/125/1.62 and 1.4 mV at ff/125/1.62 against an LSB of 0.27 mV. The orchestrator's 0.2 mV test and the 0.69 mV line figure did not include it. **c01 is not passed at fs/125.**
Orchestrator declined to have it rerun (the Fable agent has the job); p2-charge told to stop. a05 and n07: lines rise above the rail at full input, rows in the earlier files unusable. Hashes of all three sums verify.

## 22. User decisions, 2026-12-01 ~11:40 ("1) Both, but TOPS in 100mm^2 is preferred more. Defaults look good")
Closed: item 11's question (B, same area, ranks and gates first; A reported, decides inside B's 10 % band, then TOPS/W). Adopted reading: "both" means both are shown and used in that order; A is not a gate of its own (c01 fails one at every corner, digital would be the only tile left). Say if you meant both as gates.
Closed as the user confirmed the table in the message: every corner (as frozen); 0.05 nat with 20 % margin; 26 dB in every layer; c01 with 64 rows; no power limit; 1.95 and 1.98 V both must pass, 1.98 labelled extrapolated.
Not signed by this: the provisional freezes (kit card, G0a spec), G0b, G7. No waiver given.

## 23. charge_static, remaining risks its author named after stopping (2026-12-01 ~11:36), for the verifier and the cell layout
1. met2 row wires couple into the column line plate above them (not modelled). 2. Line and row-wire lengths were not recomputed for the 9.5 um column pitch with met3 islands. 3. Line behaviour above the converter range untested: a sum beyond about +-0.12 V reaches 0.16 V of headroom
(0.12 V is about 750 product units at 0.16 mV each, the orchestrator's arithmetic, 14 times the rms at the shipped YLSB of 1.66; tiles with a larger YLSB use more of it). 4. Comparator noise is a formula fed by its decks, checked by nobody (the Fable agent's noise method, item 19, has not been compared with it yet).
5. amend/droop.py must not be reused. 6. The 48-transistor cell and its 43 um2 rest on the kit's minimum transistor footprint and 0.9 utilisation; no layout.

## 24. User, 2026-12-01 ~13:00: stop at architecture today; the selected architecture and its Verilog-A are made for ASAP7; no topologies
- topo-fable stopped; three Fable agents (sota-lit, sota-wave, sota-digit, BRIEF3) are judging the Gemini document at architecture level only, retargeted to ASAP7.
- ASAP7 r1p7 is on this machine (`~/pdks/asap7_pdk_r1p7`: TT, SS, FF models at 0.7 V, DRM; liberty NOT there but in `~/.sc/cache/lambdapdk-v0.2.12-*/lambdapdk/asap7/libs`) and ngspice + BSIM-CMG runs it. `study/asap7/card7.py` -> card7.json: FO4, R_on, leakage, latch tau at 27 corners.
- **Not in the kit, so the architecture cannot be checked for it on ASAP7 without assumptions:** SF/FS corners, mismatch (no Monte Carlo), MIM capacitors, noise data. Any mismatch or capacitor number on ASAP7 is an assumption from the literature and will be marked.
- sky130 stays as built; its results stand as a second-kit comparison. The frozen spec and floor do not change; the spec's corner set (sky130 sections, 1.62 to 1.98 V) does not apply to ASAP7, and a new corner set is needed when the tile is written.

## 25. 3D hybrid bonding (user, 2026-12-01): an application, not part of the design
Saved in `docs/application_3d.md` with the picture. No design decision, area or TOPS figure may use a second die. The agents were told.

## 26. Literature check of the Gemini document (sota-lit, reported ~13:30)
Verdict: no architecture in the document survives; c01 stays (the sky130 reading; ASAP7 section still to come, the redirect was sent after its reading started). The one idea with silicon behind it (28 nm, Lee VLSI 2021, full text read by the agent): a one-pass 5-bit row DAC; A x 2.0, B x 1.57 to 1.74 if 31 levels hold to 0.6 % of full scale; the same as the orchestrator's one-pass model and needs a one-pass pin format in floor.py (frozen).

## 27. Literature reading for ASAP7 (sota-lit, ~14:00)
Measured digital in-memory macros: 16.3 TOPS/mm2 (22 nm, 4b x 4b), 41.6 (12 nm, 4b/8b), 221 (5 nm, 4b x 4b), 55.0 (3 nm, INT12 x INT12). None at 7 nm found. No analog silicon at 16 nm or below found above a digital macro of its node. Operation counts differ; only the direction is usable.
c01's lead on sky130 (5x on B) is against a 0.42 TOPS/mm2 digital tile and says nothing about ASAP7. Capacitance needed at 0.7 V is about 6.6 times (agent's arithmetic, not checked). One pass per word survives the kit change (levels 22.6 mV apart, 4.2 mV accuracy).

## 28. Digital bar at ASAP7, first estimate by the orchestrator (2026-12-01 ~14:15)
Native 6-bit sign-magnitude column of 64 rows, adder tree registered at every level, synthesised with yosys+ABC against the ASAP7 RVT TT liberty (0.7 V, 25 C; `study/asap7/digital/`): 1,264 um2 of cells per 64 MACs (no wires, no weight storage, no clock), combinational path 278 ps (multiplier and sign in one stage).
With weight latches, 0.70 density and 5 % overhead (ASSUMED): about 31 um2 per MAC, 2.0 mm2 for 256 x 256. At a 0.34 ns clock (path plus setup and clk-to-q, not timed): A 385 TOPS, about 19,000 TOPS in 100 mm2. Not laid out, not pipelined for speed.
c01's capacitors at sky130: four 1.53 pF lines, one dummy line, 32 converters with two 240 fF integration capacitors, about 23 pF per 64x4 tile. Keeping the signal-to-noise at 0.7 V needs (1.8/0.7)^2 = 6.6 times that, 152 pF.
Per tile and 256x256: 127,000 um2 and 32.5 mm2 at 1.2 fF/um2, 76,000 and 19.5 at 2.0, 38,000 and 9.7 at 4.0 (ASAP7 has no capacitor layer, densities ASSUMED; capacitors may sit over logic). Against about 2 mm2 for digital.
So c01's capacitors alone are 5 to 16 times the digital tile's area. c01 is faster than digital per pass only if its issue interval stays under the 0.34 ns here. Direction: at 7 nm B is digital's by about a factor of 5 to 16 or more before c01's other parts. First version of this line said 300 pF and 25 to 85 mm2: a guess, wrong, replaced by the computed values.
Not evidence: wires, power, matching, comparator speed at 0.7 V, the digital path pipelining. The agents' results replace it.

## 29. MOS capacitors (user's idea, 2026-12-01 ~14:30: "have you tried considering moscaps instead of mim caps ... only the regions they are linear"). Not tried before; the ASAP7 estimate in item 28 is wrong without it
Measured by the orchestrator (`study/moscap/`, small-signal ac, gate swept, D = S = B tied, 27 C): **ASAP7** nmos_rvt 6.58 fF per 100 fins at 0.7 V = 45 fF/um2 of footprint (100 x 27 nm x 54 nm), flat enough only above about 0.45 V: lvt 6.22 to 6.68 fF over 0.5 to 0.7 V (7 %).
Gate leakage 25 to 95 pA per 100 fins (model's own): 8 to 29 uV droop in 2 ns. **sky130** nfet_01v8 7.6 to 7.9 fF/um2 over 1.0 to 1.8 V (4 %), pfet 8.1 to 8.4; against MIM 2.1 and fringe 1.2. Voltage nonlinearity of 23 %/V (the ASAP7 slope) on the line's signal leaves the worst layer unchanged (27.2 dB); 100 %/V 26.7; 300 %/V fails.
Not checked: mismatch of fin caps (no ASAP7 data), temperature, drain-junction bias, accumulation mode, real line swing, whether the row driver can keep every cap in the flat region, layout footprint (dummy gates, contacts).
**Correction of item 28:** c01's capacitors at ASAP7 are about 152 pF = 0.9 to 2.9 mm2 for 256 x 256 (0.86 at full swing use, about 2 to 3 if the flat region limits the swing), not 9.7 to 33 mm2. That is comparable with the digital tile's 2.0 mm2; the 5 to 16x statement to the user is withdrawn. Direction at ASAP7 is now open, not "digital wins".
On sky130 the comparator's integration capacitors (about 410 um2 per converter in fringe at 1.17 fF/um2) would be about 60 in MOS: about 14,000 of 118,000 um2 per tile, 12 %. The 43 um2 cell's MIM stays over the logic; nothing to gain there.

## 30. MOS capacitors, the unknowns of item 29 (orchestrator, 2026-12-01 ~15:10). study/moscap/cv7.py -> cv7.json
- **Temperature and corners: solved.** Across -40..125 C the capacitance falls 4 to 5 %; across SS to FF it moves by -15 to +23 % (lvt nmos 5.68 fF per 100 fins at SS, 6.68 TT, 8.20 FF, at 27 C). Both are common to every capacitor of one tile, so they cancel in the charge sharing
  (line and units are the same device); what is left is the metal part of the line (about 2 % of C_line on sky130). Check when the layout exists.
- **Flat window: solved (corrected, the first version of this line gave the typical corner as if it were the worst).** Within +-5 %, worst of nine corners: nmos_rvt from 0.55 V (0.15 V of swing to 0.70), nmos_lvt and nmos_slvt and pmos_lvt from 0.50 (0.20 V), pmos_slvt from 0.45 (0.25 V).
  Within +-10 %: nmos_lvt 0.40 (0.30 V), nmos_slvt and pmos_slvt 0.35 (0.35 V), pmos_lvt 0.40. c01 on sky130 uses 0.74 V, so the swing ratio is 0.20/0.74 to 0.25/0.74, and C must grow (0.74/swing)^2 = 13.7 (0.20 V) or 8.8 (0.25 V, pmos_slvt)
  instead of 6.6: c01's capacitors at 45 fF/um2 are 1.2 mm2 (pmos_slvt, +-5 %), 1.8 mm2 (0.20 V), 0.6 mm2 at +-10 % with 0.35 V swing (larger error; removable part is the level-dependent part, item 29).
- **Gate leakage: solved, prefer PMOS.** At 125 C nmos_lvt 190 pA per 100 fins, pmos_lvt 40: 2 ns hold costs 58 uV against 12 uV; c01's LSB at 0.7 V is about 0.10 mV (0.266 x 0.7/1.8). Differential hold against the dummy line removes the common part (not simulated).
- **Matching: no measured number found** for MOS capacitors or A_VT at 7 nm (5 searches, 1 slide deck read: it says "less RDF mismatch", "high density with metal pitch scaling" and gives no number). Bound by assumption instead: A_VT 1.2 to 2.0 mV um and gate-length sigma 0.5 to 1.5 nm of 20 give 0.3 to 0.8 % per 100-fin unit,
  if the fins average independently. Gate-length error is common to all fins on one gate: one long gate would not average, so a unit must be several short gates (for 10 fingers of 10 fins, 5 % per finger becomes 1.6 %).
  Accuracy limit measured with the model (one pass, hn40): unit mismatch 1, 2, 3, 5 % give worst layer 27.8, 27.6, 27.2, 26.2 dB (row 26.1), D 0.014, 0.015, 0.023, 0.031. sky130's MIM unit is 3.0 %. So a MOS capacitor up to about 3 % per unit is fine, and 5 % is the edge.
- **Not resolved:** local layout effects (the deck: metal-boundary and gate-density V_T shifts are not all modelled), the real layout footprint with contacts and dummy gates (45 fF/um2 is gate plus fin pitch only, no diffusion breaks), whether ASAP7's fin pitch grid leaves 100-fin units on a 0.25 um pitch,
  charge injection of a switched gate capacitor (the gate is on the line), and silicon. The literature found no measured MOS capacitor in a compute-in-memory macro (all MOM).

## 31. sota-digit: one pass per 6-bit word (reported ~15:10). Verified by the orchestrator in a scratch copy with its patch applied
Three of its accuracy verdicts reproduce exactly (one pass fs/125 27.57 dB and sf/125 27.18, c01 sf/125 26.96; 192 x 4). Its new view compiles in VerA and runs the ideal bench: 48 of 48 columns correct (many saturate at 127 or -128, so it is a weak test); the author had not compiled it.
- **One pass works on c01's own cell, line and converters: A x2.0 and B x1.67 at all five corners** (31-level row DAC on a level bus, 2 x 5-bit magnitude). Simulated row DAC settling is no slower than c01's own.
- **c01 itself fails with a realistic level bus.** Its 7 x 2.14 mA = 15 mA follower bus gives 18.5 / 26.9 / 19.0 / 14.6 / 24.4 dB at tt, ss/-40, ss/125, fs/125, sf/125 (needs 26.1). The bus c01 needs is 7 x 15 mA per tile, 48.9 W for 256 x 256. With it: A 62.3, B 172, TOPS/W 0.93 at tt.
- With the same kind of buffer, one pass: A 124.6 (tt), 50.1 (ss/-40); B 290 and 117; TOPS/W 1.65. A cheaper point (31 x 2 mA, reset 150 ps longer): A 109.1 / 50.1, B 275 / 127, TOPS/W 2.44 / 1.43, 29 W. This beats the sky130 digital bar on A at tt as well (98.3) and is near it at ss (45.2).
- The bus figure is for the simplest follower (ideal sink, ideal servo). Not layout. 265 uV comparator (the simulated c01 one) still fails at sf/125 (25.7) with one pass: hn40 is needed. Options (b), (c), (d) lose (its arithmetic, not simulated).
- It needs a format change in frozen files (onepass.patch, tested in a copy); the user's decision. Its patched floor reproduces the old one within 0.02 dB at 10 points.
- The orchestrator's commits 1743ea5 and 22e18e3 included study/sota/digit mid-work (git add study/sota). Fixed here by committing its final state.

## 32. c01 and the one-pass tile do NOT pass once the converter's own sampling noise is counted (sota-wave, ~15:30; confirmed by the orchestrator)
sota-wave: every converter samples the line onto its own small node (50 fF CDAC + 57 fF comparator gate); the opening switch leaves kT/C on it, 151 / 173 / 199 uV per node at -40 / 27 / 125 C (ngspice .noise; analytic 166 / 188 / 217), 281 uV differential at 125 C. It is not in c01's view (line kT/C only), floor.py, c01m.py or the topology agent's noise.
**Checked by the orchestrator with its own arithmetic (107 fF against the 1.53 pF line, 310 uV differential at 398 K before sharing detail) and in its own c01 model: hn40 plus 281 uV (344 uV total) gives worst layer 24.0 dB for c01 (D 0.045) and 24.1 dB for one pass (D 0.035); without it 27.1 and 27.2. The 26.1 dB row fails for both.**
The recommendation in item 31 ("approve the one-pass patch") is withdrawn: the patch is fine, the tile it describes does not pass with this noise in. Nothing frozen was changed.
Summing two segments per conversion (P2, two lines of opposite sign on one converter's two inputs, no extra stage) survives in the model with the sampler noise (26.3 dB, needs 26.1; D 0.044 in c01m with no replication of the 64-row layers, its own floor 26.3 with replication, 26.4, D 0.028).
LS4 (two level-shifted samples on 200 fF, one comparator) 27.1 dB in its floor, not simulated. Document's active-stage chain: cannot be built at this line level.
**The n01 tile is not affected by this one** (c_pk kT/C is in its view).
- Which tiles still pass on sky130 with every known noise: P2 with replication (0.2 dB margin), LS4 (not simulated), n01 NR 32 (27.3 dB, calculated converter noise), digital. Their same-area values with this: c01 is out until fixed; digital B 42.0 tt is the bar again only for tiles that pass.
- Retracted from item 31: "c01p_onepass passes". Ratios there (one pass against c01, same noise) remain valid, the absolute PASS does not.
- The three Fable agents are done and their reports recorded (items 26, 27, 31, 32).

## 33. Architecture pick, provisional (2026-12-01 ~14:30, user asked for architecture and its Verilog-A on ASAP7; not signed)
**c05_pair32**: c01's charge cell, one pass per 6-bit word (format Q5, 31-level row DAC), each 64-row block as two 32-row lines of opposite sign on the two inputs of one converter, no dummy line (sota-wave R1 + sota-digit one pass). Files: asap7/arch/c05_pair32.va, built by asap7/make_c05.py from onepass.patch's view; compiles in VerA 0.23.0; bench results pending.
Accuracy (study/sota/pair.py, all known noise, 192 x 4, hn40 noise 198 uV at 398 K): 27.4 dB worst layer, D 0.028 (row level scale corrected for the 10 % error sota-digit found in item 31 and in the orchestrator's own model; first said 28.1 dB). With the 'huge' 265 uV comparator 26.8 dB, D 0.030.
 R2 (four 32-row lines, two cores) 28.6, D 0.026 in this model, against 27.4 in sota-wave's floor (its gain-error term); not simulated.
Corrections received: sota-digit, second report (one pass at 0.4 VDD top level: hn40 passes at all five corners, 26.6 to 28.9 dB, 265 uV fails three; c01's bus figures about 0.55 dB optimistic); MOS cells need pre-distorted levels (equal steps fail).
 tile7.py sized the lines at 16 pF (r = 0.1 convention) where sota-digit finds cell units of only 8 to 9 fF when kT/C of the line alone is the limit: tile7's capacitor area (2.2 mm2) includes the sampler and is a convention, not an optimum. A re-optimisation of r is the first thing to do.
Not closed by this pick: 32-row excursion 0.22 V against 0.16 V headroom on sky130, droop combined with everything, row-driver power, comparator at 0.7 V, layout, ASAP7 matching and row-drive speed.
