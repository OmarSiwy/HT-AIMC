# Open questions for the human

Each has evidence, options and a pick. Provisional picks are reversible; waivers and sign-off are not taken.

## 1. VerA OSDI timer bug
"Timestep too small" when a timer lands a rounding residue short (`lib/osdi_dyn/eval.zig:256`). Options: patch in
this project's flake only; fix in VerA. Provisional pick: none needed yet (block-level work does not depend on it).
The one-line workaround was seen to move an event from 1.253 ns to 1.260 ns at a 10 ps step (due 1.250 ns), so any
use of it carries a timer-accuracy check. Upstream issue: pending.

## 2. Bench pins as ports, checks in Python (G0b)
Needed to run the Verilog-A bench around transistors. Pick: yes, with the original bench kept and the two shown
equal on behavioral tiles, non-ideal included.

## 3. Disk
`/tmp/schemify-verify` was reported at 93 GB by an agent and not confirmed. Not touched. About 29 GB free at 23:00.

## 4. An agent killed by name
p0-models ran `pkill -x xargs` at 22:16:23 and `pkill -f "log/try_"` at 22:14:14 (its own transcript). Any `xargs` of
this user alive then may have lost items. Both open Schemify sessions were notified.
