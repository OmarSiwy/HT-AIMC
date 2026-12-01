export OMP_NUM_THREADS=1
P=/home/omare/Documents/Projects/Research/HT-AIMC/aimc/study/phase1
cd $P
for v in n01_ascpa n04_hybrid_msb n08_casp; do
 python3 floor.py eval $v --bits 6 --params sigma_adc=0.05,sigma_os=0.05,vdd_nom=1.8 --seeds 1 --json $1/ex_${v}_lownoise.json &
done
wait
