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
