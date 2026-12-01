# Analog IMC vs systolic arrays: Verilog-A architectures, one testbench

Every architecture is a view of the same cell, `aimc_tile`, with the same pins:
`x[0:NR-1], start, rdy, y[0:3], done, ibias, en, vdd, vss`. One self-checking
testbench (`tb/tb_aimc_tile.va`) runs any view; `tb/views.vh` is the only file
that picks it (`-D ARCH_<NAME>`). `-D AIMC_IDEAL` sets every non-ideality to its
neutral value, and every view must then be bit-true against the golden of its
data format.

Round one (data format A: 16 x 4, 4-bit x 4-bit)
    a01..a09  existing architectures     a10  digital systolic baseline
    n01..n08  proposed architectures (n08_casp = Calibrated Analog Systolic Pipeline)

Round two (co-designed data formats, lib/aimc_defs.vh)
    c01_tall_seg     format Q: sign-magnitude activations, INT4 mantissa + block exponent,
                     tall segmented charge array, averaging knob, reuse accounting
    c03_log_ramp     format L: logarithmic codes; multiply = add of times on an RC ramp
    c04_lora_border  resident base matrix + rewritable rank-r border (weight reuse)
    d01_dig_tree     digital adder tree on format Q (the fair baseline)
    Options: -D NR=<rows> -D BLK=<rows per segment> -D EMAX=<max block exponent> -D ESCL=<range factor>

ML benchmark (round three)
    tb/tb_ml_layer.va   drives a format-Q view (-D FMT_ML) with a slice of a trained layer,
                        tb/ml_data.vh (as trained) or tb/ml_data_rot.vh (-D ML_ROT, rotated basis).
                        Checks output SNR >= 26 dB and clipping <= 2 %, prints an "ml" line:
                        SNR, effective bits, issue interval, fJ per MAC, mJ per 70e9-MAC token.
    sim/ml_model.py     trains a small character transformer in numpy (backprop checked against
                        finite differences), evaluates it with every linear layer on a hardware
                        model, fine-tunes with the hardware in the loop, writes tb/ml_data*.vh
    sim/run_ml.py       executes c01 and d01 on that layer data; replicates the testbench metrics
    sim/ml_bench.py     Llama-70B shapes: energy per token and tokens per second with weight and
                        key/value-cache traffic, next to MLPerf, datasheet and vendor figures
    sim/prove_resident.py   the saving from keeping weights in the array (5.5x energy, 5.9x tokens/s
                        at batch 64), checked by a closed form, a step-by-step schedule count, the
                        executed tile (-D REUSE=<vectors per load> -D EFETCH=<J per fetched bit>),
                        and a sweep of every assumed constant

1:1 against GPUs, HBM traffic measured (docs/llm_1to1.md)
    lib/hbm_mem.va      HBM: weight image + key/value cache; counts bits, charges energy per bit
    lib/llm_accel.va    LLM accelerator at transaction level (prefill + decode schedule)
    lib/llm_views.vh    parameter sets: H100, A100 (datasheets); our designs (projection)
    tb/tb_llm_1to1.va   reference GPU and design on identical memory models; 13 checks
    sim/run_llm.py      runs the testbench's event code on its grid: 10 pairs, batch and pJ/bit sweeps

Docs
    report/index.html   the full study: block diagrams, results, ML benchmark, 1:1 comparison
    docs/llm_1to1.md    method and results of the 1:1 GPU comparison
    docs/density.md     TOPS/mm² against digital macros and GPU chips, with sources

Run with VerA (needs VerA v0.23+ and Zig master):
    ./run_all.sh               # every view, the ML testbench, then the 1:1 GPU testbench
    ./run_all.sh C01_TALL_SEG

Without VerA (what was run to produce the report):
    python3 sim/lint_all.py        # parse + lint every view and the testbench
    python3 sim/run_mirror.py      # round one: execute each tile's event code, replay the testbench grid
    python3 sim/budget.py          # round one: error budget, one effect neutralised per run
    python3 sim/run_codesign.py    # round two: K sweep and options, golden from the format macros
    python3 sim/formats.py         # number-format SNR experiment on synthetic data (numpy)
    python3 sim/scale.py; python3 sim/scale_codesign.py   # projections (assumptions inside)
    python3 sim/ml_model.py        # ML accuracy (about 9 minutes; trained weights are cached)
    python3 sim/run_ml.py; python3 sim/ml_bench.py        # tile on the trained layer; token benchmark
    python3 sim/prove_resident.py  # the resident-weight saving and its checks
    python3 sim/run_llm.py         # 1:1 against H100 and A100 (tb_llm_1to1.va)
    python3 sim/report.py          # report/index.html

Style: OmarSiwy writing-verilog-a skill (swap contract, bias as a signal, one
parameter per effect with a neutral value, cross/transition, checks in the testbench).

Status: VerA could not be built in the authoring environment (no Zig download).
The sources follow VerA's documented rules and the VAMS conformance suite, and
were linted and executed by sim/vamini.py. Run ./run_all.sh to confirm with VerA.
Projections are first-order and array-level; their assumptions are in sim/scale*.py.
The token benchmark adds memory traffic, attention and assumed overhead factors (ASSUME in
sim/ml_bench.py). The trained model is small (113,664 parameters); no LLM has been run.
