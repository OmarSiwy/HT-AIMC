#!/bin/sh
# floor runs, 192 sequences x 4 draws. Cases fixed before the first run (2026-12-01). The first list (results/batch_first.log, 4 runs done) was cut after its speed was seen (55 s per run): sf/125/1.62 for
# every case, fs/125/1.62 for the finalists (batch_fs.sh), three processes. a = as c01 is modelled today (no kT/C of the sampled converter nodes); s = with it (nodes=...).
# usage: batch.sh CORNER K   runs every third case starting at K
c=$1; k=$2; i=0
r() { i=$((i+1)); if [ $((i % 3)) -eq $k ]; then t=$1; shift; python3 wfloor.py $t $c "$@"; fi; }
r c01_hn40_s_ch500 cmp=hn40 nodes=2 ch=500e-15
r c01_hn40_s_ch1000 cmp=hn40 nodes=2 ch=1000e-15
r avg4_hn40_a cmp=hn40 H=4 mode=avg
r p2_huge_a cmp=huge H=2 dummy=0
r p2_hn40_s cmp=hn40 H=2 dummy=0 nodes=2
r p2_hn40_s_ch200 cmp=hn40 H=2 dummy=0 nodes=2 ch=200e-15
r p4_hn40_a cmp=hn40 H=4 dummy=0 att=0.5
r p4_hn40_s cmp=hn40 H=4 dummy=0 att=0.5 nodes=2
r p4_hn40_s_ch500 cmp=hn40 H=4 dummy=0 att=0.5 nodes=2 ch=500e-15
r p4x_huge_a cmp=huge H=4 dummy=0 kcmp=1.4142 sg=0.01
r p4x_hn40_s cmp=hn40 H=4 dummy=0 kcmp=1.4142 sg=0.01 nodes=4
r p4x_hn40_s_ch200 cmp=hn40 H=4 dummy=0 kcmp=1.4142 sg=0.01 nodes=4 ch=200e-15
r ch4_unity1p_a cmp=hn40 H=4 sn=9.08e-5
r ch4_doc20f_a cmp=hn40 H=4 sn=6.42e-4
r ch4_buf_fixedref_a cmp=hn40 H=4 sn=9.27e-5 gsys=0.843,0.892,0.945,1
r ch4_buf_replica_a cmp=hn40 H=4 sn=9.27e-5 sg=0.005
r ch2_buf_fixedref_a cmp=hn40 H=2 sn=7.57e-5 gsys=0.945,1
r p2_huge_s_ch200 cmp=huge H=2 dummy=0 nodes=2 ch=200e-15
r ch4_gerr3_a cmp=hn40 H=4 sn=9.08e-5 sg=0.03
r ch4_docnoise_a cmp=hn40 H=4 sn=9.5e-4 sg=0.0045
r avg2_hn40_a cmp=hn40 H=2 mode=avg
