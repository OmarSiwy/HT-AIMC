`ifndef LLM_VIEWS_VH
`define LLM_VIEWS_VH
// llm_views.vh: parameter sets of llm_accel for the reference GPUs and this study's designs.
// The reference is picked with -D REF_A100 (default H100); the design under test with -D DUT_<NAME>.
//
// Reference GPUs, NVIDIA datasheets (dense, no sparsity):
//   H100 SXM   FP8 1,979 TFLOPS = 989.5e12 MAC/s, HBM3 3.35 TB/s, 80 GB, 700 W
//   A100 SXM   INT8 624 TOPS    = 312e12 MAC/s,   HBM2e 2,039 GB/s, 80 GB, 400 W
// Energy per MAC of a GPU = (board power - memory power at full bandwidth) / peak MAC rate.
// That is the chip at peak: static power spread over full-rate work. In memory-bound
// decode a real GPU keeps burning static power while it waits; this model does not
// charge for that, so it understates GPU energy and favours the GPU.
//
// Memory: every run of tb_llm_1to1 gives the reference and the design under test the SAME
// memory model, with the reference GPU's bandwidth and E_HBM joules per bit.

`ifndef E_HBM
`define E_HBM  3e-12             // J per bit read or written at the HBM port (assumed; sweep 1 to 6 pJ)
`endif

`ifdef REF_A100
`define REF_NAME  "A100-SXM-INT8"
`define REF_WB    8
`define REF_RATE  312e12
`define REF_BW    (2.039e12 * 8)
`define REF_P     400.0
`else
`define REF_NAME  "H100-SXM-FP8"
`define REF_WB    8
`define REF_RATE  989.5e12
`define REF_BW    (3.35e12 * 8)
`define REF_P     700.0
`endif
`define REF_EMAC  ((`REF_P - `REF_BW * `E_HBM) / `REF_RATE)
`define REF_WF    1.0
`define REF_EATT  `REF_EMAC
`define REF_EWC   0.0

// Designs under test. Energy per MAC is this study's 4096 x 4096 layer projection
// (sim/scale_codesign.py): analog c01 at 4,096 rows per conversion, c04 with its border,
// a digital INT4 x 8 b tree. Attention products run on a digital INT8 x 8 b tree.
// Analog arrays pay e_wcell for every fetched weight bit they write into a cell.
`ifdef DUT_REF_W4
`define DUT_NAME  "reference-GPU-4b-weights"   // the control: the same GPU fetching 4-bit weights
`define DUT_WB    4
`define DUT_WF    1.0
`define DUT_EMAC  `REF_EMAC
`define DUT_EATT  `REF_EMAC
`define DUT_EWC   0.0
`elsif DUT_DIG4
`define DUT_NAME  "digital-INT4-ASIC"
`define DUT_WB    4
`define DUT_WF    1.0
`define DUT_EMAC  21.86e-15
`define DUT_EATT  41.07e-15
`define DUT_EWC   0.0
`elsif DUT_C01S
`define DUT_NAME  "analog-c01-weights-streamed"
`define DUT_WB    4
`define DUT_WF    1.0
`define DUT_EMAC  1.025e-15
`define DUT_EATT  41.07e-15
`define DUT_EWC   1.5e-15
`elsif DUT_C04
`define DUT_NAME  "analog-c04-base-resident"
`define DUT_WB    4
`define DUT_WF    0.03125                      // rank-64 border of a 4096 x 4096 matrix
`define DUT_EMAC  1.125e-15
`define DUT_EATT  41.07e-15
`define DUT_EWC   1.5e-15
`else
`define DUT_C01R
`define DUT_NAME  "analog-c01-all-resident"
`define DUT_WB    4
`define DUT_WF    0.0
`define DUT_EMAC  1.025e-15
`define DUT_EATT  41.07e-15
`define DUT_EWC   1.5e-15
`endif

`endif
