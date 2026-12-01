#!/bin/bash
# mkjobs.sh: prints the job list for a set of views (bash on purpose: zsh does not word-split, which produced one malformed run)
# usage: mkjobs.sh OUTDIR EXTRA_ARGS... ; views = every arch view except c03 (floor.md)
out=$1; shift
for f in "$(dirname "$0")"/../../arch/[acdn]*/*.va; do v=$(basename "$f" .va); [ "$v" = c03_log_ramp ] && continue
  echo "python3 floor.py eval $v $* --json results/$out/$v.json > results/logs/${out}_$v.log 2>&1"; done
