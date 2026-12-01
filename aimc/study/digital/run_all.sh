#!/usr/bin/env bash
# run from the repo root inside `nix develop`: regenerates every number of this directory (about 40 minutes, 3 processes)
set -e
D=aimc/study/digital
python3 $D/sweep.py 5 64 $D/results/sweep_native_K64.json 3 > $D/results/sweep_native_K64.txt
python3 $D/sweep.py 3 64 $D/results/sweep_d01_K64.json 3 > $D/results/sweep_d01_K64.txt
python3 $D/sweep.py 4 16 $D/results/sweep_a10_K16.json 3 > $D/results/sweep_a10_K16.txt
python3 $D/derive.py --full > $D/results/derived.txt
python3 $D/final.py small > $D/results/small.txt
