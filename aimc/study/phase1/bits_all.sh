#!/bin/sh
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for s in 1 2 3 4 5 6; do python3 bits.py $s > results/bits_$s.log 2>&1 & done; wait
