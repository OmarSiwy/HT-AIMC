#!/bin/sh
# Sensitivity screens for the architecture answer (scope change 14:00: architecture only, kit-free numbers). 96 sequences x 2 draws (a screen, not the deciding 192 x 4), parameter base = c01 hn40 at sf/125/1.62,
# white noise of one conversion given in product units (n=), line kT/C off, offset 0 unless swept. B = rows per conversion = 64 H. List fixed before the first run. usage: sweep.sh K
k=$1; i=0; c=sf/125/1.62
r() { i=$((i+1)); if [ $((i % 3)) -eq $k ]; then t=$1; shift; python3 wfloor.py $t $c 96 2 "$@"; fi; }
for n in 1.0 1.5 2.0 3.0; do r sw_b64_n$n H=1 dummy=0 n=$n; r sw_b128_n$n H=2 dummy=0 n=$n; done
for n in 1.5 2.0 3.0 4.0; do r sw_b128rep_n$n H=2 dummy=0 rep=1 n=$n; r sw_b256_n$n H=4 dummy=0 n=$n; done
for n in 2.0 3.0 4.0 6.0; do r sw_b256rep_n$n H=4 dummy=0 rep=1 n=$n; done
for g in 0.01 0.03 0.05; do r sw_b128_n1.5_sg$g H=2 dummy=0 n=1.5 sg=$g; r sw_b256_n2.0_sg$g H=4 dummy=0 n=2.0 sg=$g; done
for o in 0.5 1.0 2.0; do r sw_b64_n1.0_os$o H=1 dummy=0 n=1.0 osu=$o; r sw_b128_n1.5_os$o H=2 dummy=0 n=1.5 osu=$o; done
for l in 0.23 1.0 3.0; do r sw_b64_n1.0_nl$l H=1 dummy=0 n=1.0 nl=$l; r sw_b128_n1.5_nl$l H=2 dummy=0 n=1.5 nl=$l; done
for u in 0.01 0.05; do r sw_b128_n1.5_cu$u H=2 dummy=0 n=1.5 sigma_cu=$u; done
