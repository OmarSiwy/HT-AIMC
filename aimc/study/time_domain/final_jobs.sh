# 192-sequence, 4-draw procedure, design C, 5 corners; at most 3 at a time, one thread each
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
printf '%s\n' tt/27/1.8 ss/-40/1.62 sf/-40/1.8 tt/-40/1.62 ff/125/1.98 | xargs -P 3 -I{} sh -c 'python3 finalcheck_n03.py params.json {} split final_C_$(echo {} | tr / _).json'
