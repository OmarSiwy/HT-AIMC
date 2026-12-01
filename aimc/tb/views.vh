// views.vh: the view list, the only file that decides which aimc_tile runs.
// Select one view with -D ARCH_<NAME>, e.g. -D ARCH_C01_TALL_SEG. Default: a01_xbar_tia.
// Views c01, c03, c04 and d01 also select their data format in aimc_defs.vh.

`ifdef ARCH_A01_XBAR_TIA
`define ARCH_NAME "a01_xbar_tia"
`include "a01_xbar_tia/a01_xbar_tia.va"
`elsif ARCH_A02_XBAR_ISAAC
`define ARCH_NAME "a02_xbar_isaac"
`include "a02_xbar_isaac/a02_xbar_isaac.va"
`elsif ARCH_A03_XBAR_CCO
`define ARCH_NAME "a03_xbar_cco"
`include "a03_xbar_cco/a03_xbar_cco.va"
`elsif ARCH_A04_FLASH_SUBVT
`define ARCH_NAME "a04_flash_subvt"
`include "a04_flash_subvt/a04_flash_subvt.va"
`elsif ARCH_A05_CAP_SRAM
`define ARCH_NAME "a05_cap_sram"
`include "a05_cap_sram/a05_cap_sram.va"
`elsif ARCH_A06_VMODE_RRAM
`define ARCH_NAME "a06_vmode_rram"
`include "a06_vmode_rram/a06_vmode_rram.va"
`elsif ARCH_A07_MRAM_RSUM
`define ARCH_NAME "a07_mram_rsum"
`include "a07_mram_rsum/a07_mram_rsum.va"
`elsif ARCH_A08_PWM_TIME
`define ARCH_NAME "a08_pwm_time"
`include "a08_pwm_time/a08_pwm_time.va"
`elsif ARCH_A09_GAIN_CELL
`define ARCH_NAME "a09_gain_cell"
`include "a09_gain_cell/a09_gain_cell.va"
`elsif ARCH_A10_SA_REF
`define ARCH_NAME "a10_sa_ref"
`include "a10_sa_ref/a10_sa_ref.va"
`elsif ARCH_C01_TALL_SEG
`define ARCH_NAME "c01_tall_seg"
`include "c01_tall_seg/c01_tall_seg.va"
`elsif ARCH_C06_PAIR64
`define ARCH_NAME "c06_pair64"
`include "c06_pair64/c06_pair64.va"
`elsif ARCH_C05_PAIR32
`define ARCH_NAME "c05_pair32"
`include "c05_pair32/c05_pair32.va"
`elsif ARCH_C01P_ONEPASS
`define ARCH_NAME "c01p_onepass"
`include "c01p_onepass/c01p_onepass.va"
`elsif ARCH_C03_LOG_RAMP
`define ARCH_NAME "c03_log_ramp"
`include "c03_log_ramp/c03_log_ramp.va"
`elsif ARCH_C04_LORA_BORDER
`define ARCH_NAME "c04_lora_border"
`include "c04_lora_border/c04_lora_border.va"
`elsif ARCH_D01_DIG_TREE
`define ARCH_NAME "d01_dig_tree"
`include "d01_dig_tree/d01_dig_tree.va"
`elsif ARCH_N01_ASCPA
`define ARCH_NAME "n01_ascpa"
`include "n01_ascpa/n01_ascpa.va"
`elsif ARCH_N02_PINGPONG
`define ARCH_NAME "n02_pingpong"
`include "n02_pingpong/n02_pingpong.va"
`elsif ARCH_N03_TDAC
`define ARCH_NAME "n03_tdac"
`include "n03_tdac/n03_tdac.va"
`elsif ARCH_N04_HYBRID_MSB
`define ARCH_NAME "n04_hybrid_msb"
`include "n04_hybrid_msb/n04_hybrid_msb.va"
`elsif ARCH_N05_OS_ACCUM
`define ARCH_NAME "n05_os_accum"
`include "n05_os_accum/n05_os_accum.va"
`elsif ARCH_N06_ABFT
`define ARCH_NAME "n06_abft"
`include "n06_abft/n06_abft.va"
`elsif ARCH_N07_CAP_BP_PIPE
`define ARCH_NAME "n07_cap_bp_pipe"
`include "n07_cap_bp_pipe/n07_cap_bp_pipe.va"
`elsif ARCH_N08_CASP
`define ARCH_NAME "n08_casp"
`include "n08_casp/n08_casp.va"
`else
`define ARCH_NAME "a01_xbar_tia"
`include "a01_xbar_tia/a01_xbar_tia.va"
`endif
