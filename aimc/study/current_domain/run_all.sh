#!/bin/sh
# everything, serially, at most 3 processes: views, design variants, 192-sequence verdicts
S=/tmp/claude-1000/-home-omare-Documents-Projects-Research-HT-AIMC/0a750a55-d20a-474a-8388-47784607e323/scratchpad/p2_current_domain
cd /home/omare/Documents/Projects/Research/HT-AIMC/aimc/study/current_domain || exit 1
export PYTHONDONTWRITEBYTECODE=1
nice -n 5 python3 run_floor.py $S a09_gain_cell,a01_xbar_tia,a06_vmode_rram,a04_flash_subvt,n02_pingpong,n05_os_accum,n06_abft,a02_xbar_isaac
nice -n 5 python3 run_floor.py $S a03_xbar_cco
nice -n 5 python3 run_variants.py $S
nice -n 5 python3 run_final.py $S
echo ALL DONE
