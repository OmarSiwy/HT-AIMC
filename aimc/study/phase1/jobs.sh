#!/bin/sh
# jobs.sh NPROC < lines: run each stdin line as a command, NPROC at a time, one BLAS thread; stop if free disk < 15 GB
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
xargs -P "$1" -I{} sh -c '[ $(df --output=avail -BG . | tail -1 | tr -dc 0-9) -ge 15 ] || { echo "DISK <15G, skipped: {}"; exit 0; }; {} || echo "FAILED: {}"'
