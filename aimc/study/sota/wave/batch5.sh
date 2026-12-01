#!/bin/sh
# fifth list (14:12, after the kit-free screens): lines shorter than the block. q<seg>x<H>: H lines of seg rows on one converter, sampler kT/C counted (nodes), hn40, 192 x 4, both corners.
# q32x2 = c01's 64-row block as two 32-row lines of opposite sign; q32x4 = 128-row block, four 32-row lines, two cores; q16x4 = 64-row block, four 16-row lines, two cores; q32x2 on today's model for reference.
k=$1; i=0
r() { i=$((i+1)); if [ $((i % 3)) -eq $k ]; then t=$1; shift; for c in sf/125/1.62 fs/125/1.62; do python3 wfloor.py $t $c "$@"; done; fi; }
r q32x2_hn40_s cmp=hn40 seg=32 H=2 dummy=0 nodes=2
r q32x4_hn40_s cmp=hn40 seg=32 H=4 dummy=0 nodes=4 kcmp=1.4142 sg=0.01
r q16x4_hn40_s cmp=hn40 seg=16 H=4 dummy=0 nodes=4 kcmp=1.4142 sg=0.01
r q32x2_hn40_a cmp=hn40 seg=32 H=2 dummy=0
r q32x2_huge_s cmp=huge seg=32 H=2 dummy=0 nodes=2
r q32x4_hn40_s_gate cmp=hn40 seg=32 H=4 dummy=0 nodes=4 kcmp=1.4142 sg=0.01 gate=1
