#!/bin/sh
# Row 6: VerA --run with --spice. R/C subcircuit works; a MOS card or a sky130 subcircuit is refused. Run in nix develop.
T=$(mktemp -d); cd $T
printf 'rc\n.subckt rcnet a b\nR1 a b 1k\nC1 b 0 1p\n.ends\n' > rc.sp
printf 'mos\n.model nch nmos level=1\n.subckt rcnet a b\nM1 a b 0 0 nch w=1u l=1u\n.ends\n' > mos.sp
{ awk 'BEGIN{printf "//! time 0"; for(i=1;i<=200;i++) printf ", %dp", 10*i; printf "\n//! wave V(a) = 0"; for(i=1;i<=200;i++) printf ", 1"; print "\n//! solve"}'
cat <<'V'
`include "disciplines.vams"
module tb(a, vss); inout a, vss; electrical a, vss, b;
  rcnet u(a, b);
  analog begin I(b, vss) <+ 0; @(final_step) $strobe("vb=%g, 10 ps backward Euler of 1-exp(-t/1n): expected 0.863314", V(b, vss)); end
endmodule
V
} > tb.va
vera --run --display=emit --spice rc.sp tb.va 2>&1 | grep -a vb=
vera --lint --spice mos.sp tb.va 2>&1 | grep -A2 '^error'
printf '`include "disciplines.vams"\nmodule t(d,g,s); inout d,g,s; electrical d,g,s; sky130_fd_pr__nfet_01v8 u(d,g,s,s); endmodule\n' > sky.va
vera --lint --spice $PDK_ROOT/sky130A/libs.ref/sky130_fd_pr/spice/sky130_fd_pr__nfet_01v8__tt.pm3.spice sky.va 2>&1 | grep '^error' | head -1
