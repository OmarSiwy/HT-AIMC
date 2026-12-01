#!/bin/sh
# train the extra seeds, 5 at a time, one BLAS thread each
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for s in "$@"; do python3 net.py $s > weights/train_$s.log 2>&1 & done; wait
