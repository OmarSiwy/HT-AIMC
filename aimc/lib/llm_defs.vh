`ifndef LLM_DEFS_VH
`define LLM_DEFS_VH
// llm_defs.vh: the workload of the system-level testbench (tb_llm_1to1.va).
// Shapes are Llama 2 70B: 80 layers, width 8192, grouped-query attention with
// 8 key/value heads of 128 (key/value width 1024), gated FFN of 28672, 32000 tokens.
// Every value can be overridden with -D, for example -D LLM_B=256.

`ifndef LLM_L
`define LLM_L     80
`endif
`ifndef LLM_D
`define LLM_D     8192
`endif
`ifndef LLM_DKV
`define LLM_DKV   1024
`endif
`ifndef LLM_DFF
`define LLM_DFF   28672
`endif
`ifndef LLM_VOC
`define LLM_VOC   32000
`endif

// linear-layer weights = multiply-accumulates per token (q, k, v, o, gate, up, down, head)
`define LLM_LIN  (`LLM_L * (2.0 * `LLM_D * `LLM_D + 2.0 * `LLM_D * `LLM_DKV + 3.0 * `LLM_D * `LLM_DFF) + 1.0 * `LLM_D * `LLM_VOC)

// one batch: LLM_B sequences, a prompt of LLM_NIN tokens, LLM_NOUT generated tokens
`ifndef LLM_B
`define LLM_B     64
`endif
`ifndef LLM_NIN
`define LLM_NIN   512
`endif
`ifndef LLM_NOUT
`define LLM_NOUT  294
`endif
`ifndef LLM_KVB
`define LLM_KVB   8              // bits per cached key or value element
`endif
`define LLM_KVT  (2.0 * `LLM_DKV * `LLM_L * `LLM_KVB)   // cache bits per token per sequence

// request codes on the memory port, each a fraction of vdd
`define NA_FS  4095              // tokens appended per sequence, full scale
`define FW_FS  1024              // fraction of the weight image fetched, in 1/1024

`endif
