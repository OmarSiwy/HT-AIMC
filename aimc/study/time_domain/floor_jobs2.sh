# the `off` rows missing from floor_jobs.sh, plus 4 and 8 bit `off` at the two corners that have 4 and 8 bit `split`; at most 3 at a time
cd "$(dirname "$0")"
run() { python3 run_floor.py params.json "$1" off "$2" 1,2 48 "floor_C_$(echo $1 | tr / _)_off.json"; }
export -f run
printf '%s\n' 'run tt/27/1.8 4,6,8' 'run ss/-40/1.62 4,6,8' 'run sf/-40/1.8 6' 'run tt/-40/1.62 6' 'run ff/125/1.98 6' | xargs -P 3 -I{} bash -c '{}'
