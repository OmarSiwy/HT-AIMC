# design C floor runs; at most 3 at a time, one thread each
cd "$(dirname "$0")"
run() { python3 run_floor.py params.json "$1" "$2" "$3" 1,2 48 "floor_C_$(echo $1 | tr / _)_$2.json"; }
export -f run
printf '%s\n' 'run tt/27/1.8 split 4,6,8' 'run ss/-40/1.62 split 4,6,8' 'run sf/-40/1.8 split 6' 'run tt/-40/1.62 split 6' 'run ff/125/1.98 split 6' 'run tt/27/1.8 off 6' 'run ss/-40/1.62 off 6' | xargs -P 3 -I{} bash -c '{}'
