> **Note (2026-12-01).** The projections below use typed, unmeasured constants (16 nm and 3 nm-class guesses). They are kept for their method. For measured or simulated numbers see `docs/architecture`.

# 1:1 comparison against H100 and A100, with HBM traffic measured in Verilog-A

## Question

Moving weights from stacked memory (HBM) is the main cost of an inference accelerator. If the
weights stay in the compute array, how much energy and time does that save, compared one to one
with a GPU?

## Method

One accelerator block and one memory block model every machine. Only their parameters differ,
so a comparison changes exactly what the parameters say and nothing else.

| File | What it is |
|---|---|
| `lib/hbm_mem.va` | HBM at the accelerator's port. Holds a weight image and the key/value cache. A request (toggle on `rq`) reads a fraction of the weight image (code on `fw`), appends tokens to the cache (code on `na`) and reads the whole cache. It counts bits read and written, charges `e_rd` / `e_wr` joules per bit to its supply, and adds the transfer's time at bandwidth `bw` to a busy-time meter. |
| `lib/llm_accel.va` | An LLM accelerator at transaction level. Runs one batch: a prefill step, then one decode step per generated token. Each step: one memory request, then the multiplies. Step time = max(memory busy time, multiplies / peak rate). Energy = e_mac x linear MACs + e_att x attention MACs + e_wcell x weight bits written into the array. |
| `lib/llm_views.vh` | Parameter sets. GPUs from NVIDIA datasheets (dense): H100 SXM FP8 989.5e12 MAC/s, 3.35 TB/s, 700 W; A100 SXM INT8 312e12 MAC/s, 2.039 TB/s, 400 W. GPU energy per MAC = (board power - HBM power at full bandwidth) / peak rate. Designs from this study's 4096 x 4096 layer projection. |
| `lib/llm_defs.vh` | The workload: Llama 2 70B shapes, 64 sequences, 512-token prompt, 294 generated tokens, 8-bit cache. |
| `tb/tb_llm_1to1.va` | The testbench. Instantiates the reference GPU and the design under test, each on its own `hbm_mem` with the **reference's** bandwidth and 3 pJ per bit, both at the **reference's** peak multiply rate, on the same schedule. |

What the testbench checks (13 checks per run):

1. Both machines finish the batch (295 steps).
2. Bits read and written, from each memory's meters, equal the testbench's own step-by-step count
   of the schedule. The testbench never asks the models for this count.
3. Memory energy measured at each memory's supply pin equals bits x 3 pJ.
4. Compute energy measured at each accelerator's supply pin equals operations x energy per operation.
5. Each accelerator's batch time equals the testbench's sum of max(memory time, compute time).
6. Energy per output token, reference / design, is at least `gain_min` (default 1).

Time is transaction-level. VerA's fixed-grid runner only steps through listed time points,
and a batch spans about 9 simulated seconds. So simulation time carries only the handshake
(4 grid points per step, 1,401 points per run). Each step's real duration accumulates on
meter pins. Energy is drawn as charge, `I(vdd) <+ ddt(transition(q))`, so the supply integral
equals the energy exactly at any grid.

## Results (batch 64, chat mix, per output token)

Against H100, both machines on H100-class memory (3.35 TB/s, 3 pJ per bit) and the H100's multiply rate:

| Machine | HBM, mJ | Compute, mJ | Total, mJ | Gbit moved | Tokens/s | Energy vs H100 |
|---|---|---|---|---|---|---|
| H100 SXM, FP8 (reference) | 28.47 | 118.86 | 147.33 | 9.49 | 2,108 | 1x |
| H100 fetching 4-bit weights (control) | 15.54 | 118.86 | 134.40 | 5.18 | 3,184 | 1.1x less |
| Digital 4-bit ASIC, streamed | 15.54 | 4.18 | 19.72 | 5.18 | 3,184 | 7.5x less |
| Analog c01, weights streamed | 15.54 | 0.26 | 15.80 | 5.18 | 3,184 | 9.3x less |
| Analog c04, base resident | 3.01 | 0.27 | 3.29 | 1.00 | 5,213 | 44.8x less |
| Analog c01, all resident | 2.61 | 0.25 | 2.86 | 0.87 | 5,213 | 51.5x less |

Against A100, on A100-class memory and the A100's multiply rate:

| Design | A100, mJ | Design, mJ | Energy gain | HBM-energy gain | Tokens/s gain |
|---|---|---|---|---|---|
| A100 fetching 4-bit weights (control) | 242.06 | 229.13 | 1.1x | 1.83x | 1.38x |
| Digital 4-bit ASIC, streamed | 242.06 | 19.72 | 12.3x | 1.83x | 1.38x |
| Analog c01, weights streamed | 242.06 | 15.80 | 15.3x | 1.83x | 1.38x |
| Analog c04, base resident | 242.06 | 3.29 | 73.7x | 9.44x | 1.59x |
| Analog c01, all resident | 242.06 | 2.86 | 84.5x | 10.90x | 1.59x |

H100 against analog c01 all resident, by batch:

| Batch | H100, mJ | Control gain (H100, 4-bit weights) | c01 resident, mJ | Energy gain | HBM-energy gain | Tokens/s gain |
|---|---|---|---|---|---|---|
| 1 | 1776.2 | 1.87x | 2.86 | 620.3x | 634.8x | 107.72x |
| 8 | 328.3 | 1.46x | 2.86 | 114.7x | 80.2x | 14.17x |
| 64 | 147.3 | 1.10x | 2.86 | 51.5x | 10.9x | 2.47x |
| 256 | 127.9 | 1.03x | 2.86 | 44.7x | 3.5x | 1.22x |
| 1024 | 123.1 | 1.01x | 2.86 | 43.0x | 1.6x | 1.00x |

## What it shows

- **On the GPU, HBM traffic is 19 % of the token energy at batch 64.**
  The control run (the same H100 fetching 4-bit weights) moves 1.83x less data and saves only
  1.10x. The rest of the GPU's energy is inside the chip.
  The GPU's energy per multiply, 626 fJ at peak, includes its on-chip data movement (register files, SRAM, the network on chip).
- **Residency removes the HBM weight traffic.** From analog c01 streamed to all resident, energy falls
  5.5x and HBM energy 6.0x. This is the earlier closed-form claim (5.5x),
  now measured at supply pins. What is left in HBM is the key/value cache.
- **Against the GPU, the total gain is 51x (H100) and 85x (A100) at batch 64.**
  HBM energy falls 10.9x; the rest of the gain is the array's energy per multiply against the GPU's.
- **Throughput rises 2.47x at batch 64, not 5.9x.** In this 1:1 setup the design is held at the H100's multiply rate,
  so the prefill (2.3 s of compute) bounds the batch. At batch 1 it rises 108x.
  At batch 1,024 it rises 1.0x, because the GPU is compute-bound.

## Checks of the checks

- The designs' energy per token in the testbench matches the step-by-step schedule count in
  `sim/prove_resident.py` within 0.001 %, and `sim/ml_bench.py`'s closed form within 0.14 %.
  The closed form counts a prefill as reading the whole sequence's cache.
- The view constants (1.025, 1.125, 21.86 and 41.07 fJ) match the projection they come from within 0.03 %.
- The H100 model gives 2,108 tokens/s per GPU at batch 64. MLPerf Inference v4.1 measured 3,066 per GPU, at larger batches.

## Limits

- Not compiled by VerA: VerA could not be built where this was written. The testbench and blocks
  are linted, and their event code is executed on the testbench's own grid by `sim/run_llm.py`
  (all 29 runs pass 13/13). Run `./run_all.sh` to confirm with VerA.
- The GPU's static power while it waits on memory is not charged. That favours the GPU.
- 3 pJ per HBM bit is assumed. At 1 pJ the gain over H100 is 123x; at 6 pJ it is 29x.
- The analog energy per multiply (1.03 fJ) is a projection, not silicon.
- Holding a 70B model resident takes about 35,000 mm2 of array (about 62 dies).
- Each machine is idealised as one accelerator holding the whole model.

## Run

    vera --run -I lib -I tb -D DUT_C01R tb/tb_llm_1to1.va                 # H100 vs all resident
    vera --run -I lib -I tb -D DUT_REF_W4 tb/tb_llm_1to1.va               # the control
    vera --run -I lib -I tb -D REF_A100 -D DUT_C04 tb/tb_llm_1to1.va      # A100 vs base resident
    vera --run -I lib -I tb -D DUT_C01R -D LLM_B=8 -D E_HBM=6e-12 tb/tb_llm_1to1.va
    python3 sim/run_llm.py                                                # all pairs and sweeps, without VerA
