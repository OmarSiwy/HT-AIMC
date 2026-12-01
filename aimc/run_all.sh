#!/bin/sh
# run_all.sh: lint every aimc_tile view and run the one testbench on it, ideal and typical.
# Needs VerA (github.com/OpenFAT/VerA, v0.23+) and Zig master on PATH.
#   ./run_all.sh                 every view
#   ./run_all.sh N08_CASP        one view
set -u
cd "$(dirname "$0")"
INC="-I lib -I arch -I tb"
VIEWS=${*:-"A01_XBAR_TIA A02_XBAR_ISAAC A03_XBAR_CCO A04_FLASH_SUBVT A05_CAP_SRAM A06_VMODE_RRAM
A07_MRAM_RSUM A08_PWM_TIME A09_GAIN_CELL A10_SA_REF N01_ASCPA N02_PINGPONG N03_TDAC N04_HYBRID_MSB
N05_OS_ACCUM N06_ABFT N07_CAP_BP_PIPE N08_CASP C01_TALL_SEG C03_LOG_RAMP C04_LORA_BORDER D01_DIG_TREE"}
# The co-designed views (C01, C03, C04, D01) select their data format in lib/aimc_defs.vh.
# Taller or segmented runs of them take extra defines, for example:
#   vera --run $INC -D ARCH_C01_TALL_SEG -D NR=256 -D BLK=64 -D EMAX=2 -D ESCL=2.6 tb/tb_aimc_tile.va
mkdir -p results
fail=0
vera --sim=verilogA $INC lib/aimc_bias.va || fail=1
for v in $VIEWS; do
  echo "== $v"
  vera --sim=verilogA $INC -D ARCH_$v tb/tb_aimc_tile.va || { fail=1; continue; }
  vera --run $INC -D ARCH_$v -D AIMC_IDEAL tb/tb_aimc_tile.va > results/$v.ideal.log 2>&1 || fail=1
  vera --run $INC -D ARCH_$v              tb/tb_aimc_tile.va > results/$v.typ.log   2>&1 || fail=1
  printf "   ideal: %s ok=1, %s ok=0   typical: %s ok=1, %s ok=0\n" \
    "$(grep -c 'ok=1' results/$v.ideal.log)" "$(grep -c 'ok=0' results/$v.ideal.log)" \
    "$(grep -c 'ok=1' results/$v.typ.log)"   "$(grep -c 'ok=0' results/$v.typ.log)"
  # an ideal run must be bit-true: any ok=0 there is a model bug
  grep -q 'ok=0' results/$v.ideal.log && fail=1
done
echo; echo "metrics (typical corner):"
grep -h '^metric' results/*.typ.log

# ML testbench: a slice of a trained layer (tb/ml_data.vh) through the format-Q views.
# It checks output SNR and clipping and prints fJ per MAC and mJ per 70-billion-MAC token.
if [ $# -eq 0 ]; then
  echo; echo "ML layer testbench:"
  for v in C01_TALL_SEG D01_DIG_TREE; do
    vera --run $INC -D FMT_ML            -D ARCH_$v tb/tb_ml_layer.va > results/$v.ml.log     2>&1 || fail=1
    vera --run $INC -D FMT_ML -D ML_ROT  -D ARCH_$v tb/tb_ml_layer.va > results/$v.ml_rot.log 2>&1 || fail=1
    grep -q 'ok=0' results/$v.ml.log results/$v.ml_rot.log && fail=1
    grep -h '^ml ' results/$v.ml.log results/$v.ml_rot.log
  done
  # the resident-weight saving: weights fetched at 3 pJ per bit and reused for 175 vectors
  # (batch 64 on the chat mix), then resident; the difference in fj_per_mac is the fetch
  vera --run $INC -D FMT_ML -D REUSE=175 -D EFETCH=3e-12 -D ARCH_C01_TALL_SEG tb/tb_ml_layer.va > results/C01_TALL_SEG.ml_fetched.log  2>&1 || fail=1
  vera --run $INC -D FMT_ML -D REUSE=1000000000          -D ARCH_C01_TALL_SEG tb/tb_ml_layer.va > results/C01_TALL_SEG.ml_resident.log 2>&1 || fail=1
  grep -h '^ml ' results/C01_TALL_SEG.ml_fetched.log results/C01_TALL_SEG.ml_resident.log
fi

# 1:1 against GPUs: the reference and the design on identical HBM models, traffic and energy measured
if [ $# -eq 0 ]; then
  echo; echo "LLM 1:1 testbench:"
  for ref in "" "-D REF_A100"; do
    for d in DUT_REF_W4 DUT_DIG4 DUT_C01S DUT_C04 DUT_C01R; do
      log=results/llm$(echo "$ref" | tr -d ' -D' | tr 'A-Z' 'a-z' | sed 's/^./_&/').$d.log
      vera --run -I lib -I tb $ref -D $d tb/tb_llm_1to1.va > $log 2>&1 || fail=1
      grep -q 'ok=0' $log && fail=1
      grep -h '^llm ' $log
    done
  done
fi
exit $fail
