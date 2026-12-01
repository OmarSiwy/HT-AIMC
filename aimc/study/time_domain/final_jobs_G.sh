# variant G (results/params_G.json), 192 sequences, 4 draws, 5 corners, split; one 48-sequence `off` at tt; at most 3 at a time
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
(printf '%s\n' tt/27/1.8 ss/-40/1.62 sf/-40/1.8 tt/-40/1.62 ff/125/1.98 | sed 's#.*#python3 finalcheck_n03.py results/params_G.json & split final_G_&.json#' | sed 's#final_G_\([a-z]*\)/\([-0-9]*\)/#final_G_\1_\2_#'
 echo 'python3 run_floor.py results/params_G.json tt/27/1.8 off 6 1,2 48 floor_G_tt_27_1.8_off.json') | xargs -P 3 -I{} sh -c '{}'
