#!/bin/sh
# third list, written 13:35 after the per-layer view (11 of the 13 layers have 64 rows: one segment; only dn0 and dn1 have 256): pair with hn40 on today's model, replication of narrow layers
# into the idle segments (rep=1), the two-pair converter gated to one core for narrow layers (gate=1). Both corners. usage: batch3.sh K
k=$1; i=0
r() { i=$((i+1)); if [ $((i % 3)) -eq $k ]; then t=$1; shift; for c in sf/125/1.62 fs/125/1.62; do python3 wfloor.py $t $c "$@"; done; fi; }
r p2_hn40_a cmp=hn40 H=2 dummy=0
r p2_hn40_s_rep cmp=hn40 H=2 dummy=0 nodes=2 rep=1
r p4x_hn40_s_rep cmp=hn40 H=4 dummy=0 kcmp=1.4142 sg=0.01 nodes=4 rep=1
r p4x_hn40_a_gate cmp=hn40 H=4 dummy=0 kcmp=1.4142 sg=0.01 gate=1
r p2_huge_s_rep cmp=huge H=2 dummy=0 nodes=2 rep=1
r p4x_huge_s_rep cmp=huge H=4 dummy=0 kcmp=1.4142 sg=0.01 nodes=4 rep=1
r p4x_hn40_s_gate cmp=hn40 H=4 dummy=0 kcmp=1.4142 sg=0.01 nodes=4 gate=1
r p2_hn40_a_rep cmp=hn40 H=2 dummy=0 rep=1
r ls4_hn40_s_ch200_rep cmp=hn40 H=4 dummy=0 att=0.78 nodes=2 ch=200e-15 sg=0.01 rep=1
