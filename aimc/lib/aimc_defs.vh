// aimc_defs.vh: socket geometry, data formats, test-vector hashes and the ideal switch.
// Shared by every tile and by the testbench, so both compute the same weights
// and inputs without passing arrays through pins or parameters.
//
// Data formats (the software side of the contract)
//   A  default      x unsigned 4 bit (0..15), w signed 4 bit (-7..7), 16 rows, y / 4 on 8 bits
//   Q  -D FMT_Q     x sign-magnitude (code - 8), w = 4-bit mantissa * 2^(block exponent),
//                   NR rows (default 64), outputs on a +-4 sigma range: YLSB grows as sqrt(NR)
//   Q5 -D FMT_Q5    format Q with 6-bit pins: x sign-magnitude (code - 32), 5-bit magnitude, one pass per 6-bit word
//   L  -D FMT_L     x and w logarithmic: sign + 3-bit exponent, value 0 or 2^((q - 7) / 2)
//   Q + LoRA        w = resident base mantissa + rank-2 delta U V  (view c04 only)
//   ML -D FMT_ML    format Q with codes taken from a trained layer (tb/ml_data.vh, -D ML_ROT for the rotated basis)
// Views written for a format select it themselves, below.

`ifndef AIMC_DEFS_VH
`define AIMC_DEFS_VH

`ifdef ARCH_C01_TALL_SEG
`define FMT_Q
`endif
`ifdef ARCH_C05_PAIR32
`define FMT_Q
`define FMT_Q5
`endif
`ifdef ARCH_C06_PAIR64
`define FMT_Q
`define FMT_Q5
`ifndef NR
`define NR 128
`endif
`ifndef BLK
`define BLK 128
`endif
`endif
`ifdef ARCH_C01P_ONEPASS
`define FMT_Q
`define FMT_Q5
`endif
`ifdef ARCH_D01_DIG_TREE
`define FMT_Q
`endif
`ifdef ARCH_C04_LORA_BORDER
`define FMT_Q
`define FMT_LORA
`endif
`ifdef ARCH_C03_LOG_RAMP
`define FMT_L
`endif
// Format Q with table-driven data: a slice of a real trained layer (tb_ml_layer.va)
`ifdef FMT_ML
`define FMT_Q
`ifdef ML_ROT
`include "ml_data_rot.vh"
`else
`include "ml_data.vh"
`endif
`define NR    `ML_NR
`endif
`ifdef FMT_Q
`define FMT_TALL
`endif
`ifdef FMT_L
`define FMT_TALL
`endif

// One start pulse = one signed MVM: y[j] = sum_i x[i] * w[i][j]
`define NC    4           // output columns
`ifdef FMT_Q5
`define XMAX  63          // activation pin code: 0..63
`else
`define XMAX  15          // activation pin code: 0..15
`endif
`define WMAX  7           // weight mantissa: sign + 3-bit magnitude
`define CMIN  -128        // output code range: 8-bit two's complement
`define CMAX  127
`define QD    8           // depth of the result queue in every tile

`ifdef FMT_TALL
// ---------------------------------------------------------------- tall formats Q and L
`ifndef NR
`define NR    64          // rows = reduction length K; override with -D NR=256
`endif
`ifndef BLK
`define BLK   `NR         // rows per weight block = rows per conversion segment
`endif
`ifndef EMAX
`define EMAX  0           // block exponents 0..EMAX; 0 = one scale per column
`endif
`ifdef FMT_LORA
`ifndef ESCL
`define ESCL  1.15        // the rank-2 delta widens the output range
`endif
`endif
`ifndef ESCL
`define ESCL  1.0         // output range factor: use 2.6 with EMAX = 2
`endif
`define NW    (`NR * `NC)
// Weight traffic: activation vectors computed per weight load, and the energy to fetch one
// weight bit from memory outside the tile (0 = weights resident, or the fetch not counted).
`ifndef REUSE
`define REUSE   1024
`endif
`ifndef EFETCH
`define EFETCH  0.0
`endif

// Integer hash without overflow: every intermediate stays below 2^31.
`define HA(i, j, s)  (((i) * 131 + (j) * 313 + (s) * 517 + 7) % 32749)
`define HB(i, j, s)  ((`HA(i, j, s) * `HA(i, j, s) + 5) % 32749)
`define HC(i, j, s)  ((`HB(i, j, s) * `HB(i, j, s) + `HA(i, j, s)) % 32749)
`ifndef FMT_ML
`define XCODE(i, k, s) (`HC((i) + 2000, (k) + 100, (s) + 9) % (`XMAX + 1))
`endif

`ifdef FMT_Q
`ifdef FMT_Q5
`define XOFF  32
`define XFS   32.0        // |x| at the row DAC full scale v_ref
`else
`define XOFF  8
`define XFS   8.0
`endif
`ifdef FMT_ML
// codes unpacked from ml_data.vh: 4 bits per value, offset by 8; 7 activation vectors per word
`define YLSB  (`ML_YLSB)
`define WMANT(i, j, s) (((`ML_WROW(i) >> (4 * (j))) % 16) - 8)
`define WEXP(b, j, s)  (0)
`define XCODE(i, k, s) (((((k) < 7) ? `ML_XR0(i) : ((k) < 14) ? `ML_XR1(i) : `ML_XR2(i)) >> (4 * ((k) % 7))) % 16)
`else
`define YLSB  (0.625 * sqrt(`NR) * `ESCL)
`define WMANT(i, j, s) ((`HC(i, j, s) % 15) - 7)
`define WEXP(b, j, s)  (`HC((b) + 1000, (j) + 50, (s) + 3) % (`EMAX + 1))
`endif
`define WCODE(i, j, s) (`WMANT(i, j, s) * (1 << `WEXP((i) / `BLK, j, s)))
`define XV(i, k, s)    (`XCODE(i, k, s) - `XOFF)
`ifdef FMT_LORA
// rank-2 delta: V[r][i] in -3..3 on RK border columns, U[j][r] in -1..1 in a digital table
`define RK    2
`define VC(r, i, s)    ((`HC((i) + 3000, (r) + 70, (s) + 5) % 7) - 3)
`define UC(j, r, s)    ((`HC((j) + 4000, (r) + 90, (s) + 11) % 3) - 1)
`define WV(i, j, s)    (`WCODE(i, j, s) + `UC(j, 0, s) * `VC(0, i, s) + `UC(j, 1, s) * `VC(1, i, s))
`else
`define WV(i, j, s)    (`WCODE(i, j, s))
`endif
`else
// format L: code c = sign (bit 3) + q (bits 2..0); value 0 for q = 0, else +-2^((q - 7) / 2)
`define XOFF  0
`define YLSB  (0.0078125 * sqrt(`NR) * `ESCL)
`define WCODE(i, j, s) (`HC(i, j, s) % 16)
`define LV(c)          ((((c) % 8) == 0) ? 0.0 : (1 - 2 * ((c) / 8)) * pow(2.0, (((c) % 8) - 7) / 2.0))
`define XV(i, k, s)    (`LV(`XCODE(i, k, s)))
`define WV(i, j, s)    (`LV(`WCODE(i, j, s)))
`endif

`else
// ---------------------------------------------------------------- format A (the 18 baseline views)
`define NR    16          // rows, the reduction length K
`define NW    64          // NR * NC weights
`define BLK   16
`define EMAX  0
`define XOFF  0
`define YLSB  4.0         // y units per output code
// Weight image s and activation vector k of stream s. Integer hashes: the tile
// programs WCODE at initial_step, the testbench recomputes both for the golden.
`define WCODE(i, j, s) ((((i) * 7 + (j) * 13 + (s) * 29 + (i) * (j) * 3) % 15) - 7)
`define XCODE(i, k, s) (((i) * 5 + (k) * 11 + (s) * 17 + (i) * (k) * 3) % 16)
`define XV(i, k, s)    (`XCODE(i, k, s))
`define WV(i, j, s)    (`WCODE(i, j, s))
`endif

// Non-ideality switch (Lesson 4). Every effect parameter defaults to
// `NI(typical, neutral). With -D AIMC_IDEAL every effect takes its neutral
// value and each tile must be bit-true against the golden.
`ifdef AIMC_IDEAL
`define NI(typ, neutral) (neutral)
`else
`define NI(typ, neutral) (typ)
`endif

// ADC energy per conversion, J: (k1 * B + k2 * 4^B) * V^2, k1 = 100 fJ, k2 = 1 aJ
// (SRAM AIMC/DIMC benchmarking model). Used by every tile that converts.
`define E_ADC(bits, v) ((100e-15 * (bits) + 1e-18 * pow(4.0, (bits))) * (v) * (v))

`endif
