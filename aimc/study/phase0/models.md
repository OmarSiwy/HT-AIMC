# Phase 0, models: the 22 views on VerA 0.23.0

Measured 2026-11-30 in `nix develop`. Logs: session scratchpad `models/log`. Table: `models.json`.
**Builds.** Every number names one of these.
- `D+`: NOT the stock tool. VerA's default Debug testbench with generated code edited in the scratch work directory by a wrapper passed
  as `--zig`, just before the compile. Two edits to `tb_*.tb.zig`: `(8 << 20) + big_stack_bytes` becomes `(2 << 30) + big_stack_bytes`,
  and `const big_stack` becomes `true`. No linker flag, no ulimit, no change to VerA or to any model. On a10 the first edit alone
  fixes the crash and the second alone does not.
- `RF`: stock VerA with `--optimize=ReleaseFast`. `D`: stock VerA, default Debug.

The view table and all ML and LLM numbers are `D+`, as is the 4 ps grid experiment (F4). Lint is stock; the instrumented and gated LLM scratch copies (F3) are `D`. `D+` against stock, all result lines compared:

| Run | Build | lines | against D+ | s |
|---|---|---|---|---|
| A05_CAP_SRAM.ideal | RF | 48 | identical | 545 |
| A05_CAP_SRAM.typ | RF | 48 | identical | 459 |
| A07_MRAM_RSUM.typ | RF | 48 | identical | about 330 |
| C01_TALL_SEG.ideal | RF | 48 | identical | 533 |
| C01_TALL_SEG.typ | RF | 48 | identical | 666 |
| D01_DIG_TREE.ml | RF | 5 | identical | 62 |
| N08_CASP.typ | RF | 48 | identical | 645 |
| h.C01_TALL_SEG.ml | RF | 5 | identical | 30 |
| llm.DUT_C01R | D | 14 | identical | - |
| llm.DUT_REF_W4 | D | 14 | identical | - |
| D01_DIG_TREE.ml | D | 5 | identical | - |

Typical runs of the other 18 views and ideal runs of the other 20 are D+ only. `h.` is the F2 scratch variant.
a05 ideal takes 545 s in RF and crashes in D, so a 300 s limit gives no result: a timeout, not a different behaviour.
The original c01 ideal RF log was deleted by mistake and rerun.

## Result

| Question | Answer |
|---|---|
| Lint (`vera --sim=verilogA`) | 22 of 22, rc 0, about 0.03 s each |
| Tile bench by the stock command (`vera --run`) | 0 of 22 run: every executable segfaults (F1). Tested on the ideal build |
| Tile bench, D+ | 22 of 22, ideal and typical, rc 0 |
| Ideal bit-true | 22 of 22: 36 ok=1, 0 ok=0. "Bit-true" is within 0.5 LSB of the unrounded golden |
| Codes against the mirror, typical | 22 of 22 identical, 36 of 36 codes each |
| Codes against the mirror, ideal | 16 views identical. a01, a03, a08, n02, n05, n06 differ in 2 to 5 codes, all exact half-LSB ties (golden x.5) |
| Metrics within 2 % of the mirror | 20 of 22. n03 energy +4.1 %, n08 energy +2.8 % (F4) |
| ML bench d01 | as trained runs on D and RF, rotated on D+ only; SNR equals the mirror |
| ML bench c01 | 4 of 4 runs TIMED OUT at 600 s inside VerA, before any zig compile (F2) |
| LLM bench | 10 of 10 pairs run; 12 of 13 checks fail in each (F3) |
| Mirror rerun | lint clean; `mirror.json`, `mirror.txt`, `codesign.json` byte-identical to committed |

Time: D+ 17 to 25 s per run at NR 16, about 70 s at NR 64. RF 5.4 to 11 min per run, so a 10 minute limit can report a false timeout.

## Findings

**F1. Debug testbench stack overflow. VerA limitation.** `run_all.sh`'s flags are all accepted; `--optimize` is what it lacks.
Exact text, c01 ideal, build D (a01 reports the same in `solve`, called from `run`):
```
Segmentation fault at address 0x7ffff7077db0
.../.zig-cache/vera-tb/tb_aimc_tile.tb.zig:1342:45: 0x128507d in run (tb_aimc_tile.tb.zig)
fn run(init: std.process.Init.Minimal) void {
                                            ^
.../lib/std/Thread.zig:422:13: 0x1284eee in callFn__func_792 (std.zig)
```
Cause, measured on a10 ideal by varying only the thread stack: 4901 points x 3 sweep values fail at 8 MB and pass at 16; 4901 x 1 fail
at 2, pass at 4; 1000 x 3 fail at 2, pass at 4. The need grows with points x sweep, and VerA's formula (`@sizeOf(Row)`, `n_u`,
instance size) has neither. Smallest failing input found, build D:
`vera --run -I lib -I arch -I tb -D ARCH_A10_SA_REF -D AIMC_IDEAL tb/tb_aimc_tile.va` (rc 1). The same file with `psweep vseed = 1`
passes, and so does one cut to 1000 points with all 3 values. **No smaller standalone module found**: one- to 80-node toys, with and
without `cross`, `timer`, `transition` and arrays, up to 100,000 points x sweep, all pass, so the per-point cost depends on the device.
Because `run_all.sh` redirects to a log, its printed `0 ok=1, 0 ok=0` looks like a result but is the crash; its exit code is 1.

**F2. Exponential code generation. VerA limitation.** Integer `/` or `%` in the conditions of a nested `?:`
doubles the output per level. `vera --emit-zig` on N nested `((m / 4) == k) ? c :`, inside a loop:
10 levels 181 kB, 12 568 kB, 14 2.1 MB, 16 7.9 MB, 18 33 MB, 20 132 MB; 32 and 64 exceed 60 s.
`m % 64` at 64 levels also exceeds 60 s. `m * 4`, plain `m`, or `k = m / 4` first: 3 s. These are ordinary integer operators,
so I call it a tool limit and not a model error; the LRM text was not available to cite. Trigger: `c01_tall_seg.va:67`, `c04_lora_border.va:66` pass `m / NC, m % NC` to
`WMANT`, which with `FMT_ML` is a 64-deep chain (`ML_WROW`). c01 runs: 600 s timeouts. c04: `--emit-zig` exceeded 60 s; not run longer.
Minimal case, abridged (levels elided; the files measured also shift and mask the result, `repro/div*.va` in the scratchpad):
```
`include "disciplines.vams"
module t(a, b); inout a, b; electrical a, b; integer m; real s;
analog begin
  @(initial_step) begin
    s = 0;
    for (m = 0; m < 256; m = m + 1)
      s = s + (((m / 4) == 0) ? 3 : ((m / 4) == 1) ? 10 : /* ... 32 levels ... */ 5);
  end
  I(a, b) <+ V(a, b) / 1k + 0 * s;
end
endmodule
```
Scratch variant only, to get numbers (`i = m / NC; j = m % NC; mant[m] = WMANT(i, j, wseed)`): c01 and c04 then run in 13 s.

**F3. LLM bench deadlocks on a power-up event. Cause proven; model or tool is undecided.** In every pair all the checks except the
one-sided energy ratio fail (done 0, bits 0). With strobes added in a scratch copy:
`ACKFIRE t=1e-09 vdd=0.2 ack=0 k=0`, `RQFIRE t=1e-09 vdd=0.2 rq=0 en=0`, `RQFIRE t=3e-09 ... rq=0.598802 en=0`.
`cross(V(ack) - 0.5 V(vdd), 0)` starts at exactly 0 and goes to -0.1 as vdd ramps. VerA counts 0 to nonzero as a crossing
(a 12-line test fires for dir 0 and dir -1). The accelerator then books the prefill step and raises rq at 3 ns, before en (5 ns),
so `hbm_mem` ignores it and nothing moves again. The mirror requires `p < 0 <= v or p > 0 >= v`, so it never sees it.
Counterfactual (scratch): gate the ack event in `lib/llm_accel.va:77` with en: 13/13 in all 10 pairs, and all metrics equal
the mirror's (worst difference 0 %). VerA's docs (VD-066) do not settle an expression that starts at exactly zero, and the LRM text of 5.10.3.1
was not available here to read. The model is fragile either way: `hbm_mem` gates its event with en, the accelerator does not.

**F4. The bench's 50 ps grid biases time and energy (W0750), as VerA documents.** `timer` and `cross` fire at the next grid
point, so an issue interval that is not a multiple of 50 ps is rounded up and the current flows for longer.
n03: 1.104 ns reads 1.2; n08: 0.5833 ns reads 0.65. Energy error: n03 +4.13 %, n08 +2.82 %, c01 +1.65 %.
On a 4 ps, 12 ns grid (scratch) they are -0.03 %, +0.08 %, -0.03 %. So the energy differences are grid, not model.
The mirror rounds the issue interval the same way but books energy analytically.
**This matters for ranking.** The bench's issue interval exceeds the tile's own `t_iss` by: n08 +11.4 %, d01 +10.0 %, n03 +8.7 %,
a10, n01, c01, c03, c04 +6.7 %, n04 +3.8 %, n07 +3.3 %, a01 and the rest below 2 %, n06 +10.6 % (inferred: part is retry-dependent `t_iss`).
The G0 throughput band is 10 %, so rank on intrinsic `t_iss` or a finer grid. Not a discrepancy with the mirror for a01..n08 (it copies the grid).

**F5. c and d views against the committed `codesign.json`: over 2 %, by definition of the metric, not by model.**
It stores the intrinsic `t_lat`, `t_iss` and Monte Carlo energies with `quiet_cmp` comparator settings for c01, c04; the bench measures the handshake at the defaults.
| View | lat % | iss % | E % | TOPS % | TOPS/W % | typ ok VerA/recorded |
|---|---|---|---|---|---|---|
| c01 | +4.3 | +6.7 | -3.9 | -6.3 | +4.1 | 36/36 |
| c03 | +5.0 | +6.7 | +1.6 | -6.3 | -1.6 | 35/36 |
| c04 | +5.4 | +6.7 | -4.5 | -6.3 | +4.7 | 35/36 |
| d01 | +2.9 | +10.0 | -0.0 | -9.1 | +0.0 | 36/36 |

Inferred, not tested: c03 and c04 show 35 against a recorded 36 because run_codesign keeps one Exec (one random stream) across the three activation
streams and the bench restarts it. The replay at bench settings gives 35, as VerA does, with all 36 codes equal.

**F6. ML bench.** `mj_per_token` follows `fj_per_mac`. Build D+; d01 as trained is identical on D and RF. c01 and c04 are the F2 scratch variant (D+; c01 as trained identical on RF).
Mirror column: `run_ml.run` with bench parameters and seed 11 only (the recorded file pools 8 seeds).

| Run | VerA SNR dB | mirror SNR | VerA fJ/MAC | mirror | diff | against recorded `ml_layer.json` |
|---|---|---|---|---|---|---|
| d01 | 42.645 | 42.645 | 13.568 | 13.318 | +1.87 % | iss +11.9 %, lat +2.7 % (recorded is intrinsic) |
| d01 rotated | 42.288 | 42.288 | 13.568 | 13.318 | +1.87 % | not recorded |
| c01 | 31.135 | 31.135 | 11.912 | 11.887 | +0.21 % | 300 uV row: SNR 31.27 pooled, iss +5.2 %, lat +4.1 % |
| c01 rotated | 32.847 | 32.847 | 12.118 | 12.093 | +0.21 % | recorded row uses quiet_cmp: SNR -3.7 %, E -5.6 %; not comparable |
| c01 fetched / resident | 31.135 | 31.135 | 80.65 / 11.906 | 80.49 / 11.882 | +0.2 % | not recorded |
| c04 | 29.838 | 29.838 | 16.339 | 16.305 | +0.21 % | not recorded |

c01 and c04 typical SNR is above 26 dB in VerA; clipping 0 in all. The bench prints SNR, not per-output ok, so "bit-true on the layer" is
supported only by the ideal c01 SNR (42.645) equalling the digital one, not by a per-code check on VerA.

## Accuracy today (item 6)

- **a01..n08**: `tb_aimc_tile` only. 36 outputs (3 streams, 3 vectors, 4 columns) from integer-hash data in format A
  (unsigned 4-bit x, 16 rows, `lib/aimc_defs.vh:137`). Pass per code within 1.5 LSB; rms over the run at most 1.0 LSB (`TB_RMS`).
  `run_mirror.py` adds a Monte Carlo (8 instances, 30 vectors, 960 outputs) of the same hash data. Nothing measures SNR on a layer.
- **c03** has no ML run either: `ml_accuracy.txt` "Analog c03" is a closed-form noise model with log codes, not the tile.
- **Ranked by one criterion now**: the 26 dB SNR floor on the trained layer: **c01 and d01 only**. c04 also clears it in the
  scratch variant, but `FMT_LORA` adds a synthetic rank-2 delta to the weights, so its matrix differs.
  The 18 a and n views can be ranked among themselves on format-A rms LSB and ok counts. The two criteria cannot be put on one list:
  c, d and a, n use different formats, row counts and YLSB. That is the phase 1 gap.
- The ML bench accepts any view silently: with `FMT_ML`, a01 -4.1 dB, n08 -3.0 dB, a07 -9.3 dB, c03 +0.03 dB, all meaningless. Those views read `xc` unsigned (or
  as a log code) while the golden uses `xc - 8`, so a low SNR there is not a result about the architecture.
- The layer slice is 21 vectors by 4 columns = 84 outputs from one layer, 4-bit codes, whereas `ml_accuracy.txt` uses closed-form noise at network scale.

## Four-bit activation paths (design target is 6-bit sign-magnitude)

| File:line | Hard-coded |
|---|---|
| `lib/aimc_defs.vh:49` | `XMAX 15`, every view (pins, codes) |
| `lib/aimc_defs.vh:93,106`; used at `c01:89`, `c04:99`, `d01:36` | `XOFF 8`, format Q zero code |
| `lib/aimc_defs.vh:89,97,99,137` | `% 16` code hashes; ML codes packed 4 bits, offset 8 (`>> (4 * ...)`, `WMANT ... - 8`) |
| `lib/aimc_defs.vh:101` | `YLSB 0.625 sqrt(NR)`: an output range fitted to 4-bit x (format Q) |
| `lib/aimc_socket_decl.vh:6`, `aimc_socket_sample.vh:2,5,7` | pin voltage is x/15; the row register requantises to it |
| `arch/c01_tall_seg.va:80,90` | `8.0 * c_line`, `abs(xs) / 8.0`: full scale |x| = 8 |
| `arch/c04_lora_border.va:87,88,100` | the same (`8.0 * c_lb`, `8.0 * c_lh`, `/ 8.0`) |
| `arch/c01_tall_seg.va:48`, `c04`, `a`/`n` `e_dac` | 15 fJ per row DAC drive, labelled 4-bit in n01:40, n07:30, n08:50, n04:39 |
| `arch/a02:55,75`, `a04:74,101,103`, `a05:58,82,84`, `a06:60,91,93`, `a09:69,95,97`, `a07:51,70` | 4 input bit planes: loop `b < 4`, factor 4 in latency and energy |
| `arch/a03:40,51`, `a08:57,77,79` | unary time slots: `XMAX` slots, so slots, latency and energy grow as 2^bits |
| `arch/n03_tdac.va:67,71,82` | product range `XMAX * WMAX` sets delay nonlinearity and `t_iss` |
| `arch/c03_log_ramp.va:58,59,81,82` and `lib/aimc_defs.vh:117-121` | log code is sign plus 3-bit exponent, `% 8` and `/ 8` |
| `tb/tb_ml_layer.va:65`, `sim/run_codesign.py:55`, `sim/run_ml.py:50` | bench reset to code 8, drive scaled by 15 |
Amplitude-input views (a01, n01, n02, n04, n05, n06, n07, n08, n03) scale by `XMAX` and were not checked at any other value.

## openvaf-r

Two views do not finish compiling in VerA with `FMT_ML` (c01, c04, F2); openvaf-r rejects both for `$rdist_normal`. It accepts a10, d01 and `aimc_bias.va` and rejects the other 20, each with
`function 'rdist_normal' is currently not supported by OpenVAF` (or `rdist_uniform`); no other error appears. So the plan's "openvaf-r first" fails for 20 of 22 views
because of one function, before simulation is even considered. Acceptance of a10 and d01 is compile only; they were not simulated.

## Views: VerA / mirror (difference %)

Values are typical-corner means of three activation streams. `ok` is ok=1/ok=0 in VerA. Mirror source: `mirror.json` for a and n; a replay of the
bench in the mirror at bench defaults for c and d, because `codesign.json` holds intrinsic values at other settings (F5).

| View | ideal ok | typ ok | mirror typ ok | codes = mirror (ideal, typ) | latency ns | issue interval ns | energy pJ | TOPS | TOPS/W |
|---|---|---|---|---|---|---|---|---|---|
| a01_xbar_tia | 36/0 | 36/0 | 36 | 31/36, 36/36 | 3.617/3.6 (+0.46) | 3.567/3.55 (+0.47) | 2.616/2.604 (+0.44) | 0.03589/0.03606 (-0.47) | 48.94/49.15 (-0.44) |
| a02_xbar_isaac | 36/0 | 27/9 | 27 | 36/36, 36/36 | 14/14 (-0.00) | 13.95/13.95 (-0.00) | 9.347/9.336 (+0.11) | 0.009176/0.009176 (+0.00) | 13.69/13.71 (-0.11) |
| a03_xbar_cco | 36/0 | 36/0 | 36 | 32/36, 36/36 | 77.4/77.4 (+0.00) | 77.35/77.35 (-0.00) | 15.99/15.99 (-0.03) | 0.001655/0.001655 (+0.00) | 8.007/8.005 (+0.03) |
| a04_flash_subvt | 36/0 | 7/29 | 7 | 36/36, 36/36 | 60.5/60.5 (+0.00) | 60.45/60.45 (-0.00) | 9.007/9.01 (-0.03) | 0.002117/0.002117 (-0.00) | 14.21/14.21 (+0.03) |
| a05_cap_sram | 36/0 | 32/4 | 32 | 36/36, 36/36 | 10.12/10.1 (+0.17) | 10.07/10.05 (+0.17) | 9.265/9.253 (+0.13) | 0.01272/0.01274 (-0.17) | 13.82/13.83 (-0.13) |
| a06_vmode_rram | 36/0 | 17/19 | 17 | 36/36, 36/36 | 32.77/32.75 (+0.05) | 32.72/32.7 (+0.05) | 3.563/3.563 (+0.02) | 0.003912/0.003914 (-0.05) | 35.92/35.93 (-0.01) |
| a07_mram_rsum | 36/0 | 36/0 | 36 | 36/36, 36/36 | 12.8/12.8 (+0.00) | 12.75/12.75 (+0.00) | 4.591/4.589 (+0.04) | 0.01004/0.01004 (-0.00) | 27.88/27.89 (-0.04) |
| a08_pwm_time | 36/0 | 35/1 | 35 | 32/36, 36/36 | 8.45/8.45 (-0.00) | 8.4/8.4 (-0.00) | 1.474/1.469 (+0.33) | 0.01524/0.01524 (+0.00) | 86.86/87.14 (-0.33) |
| a09_gain_cell | 36/0 | 28/8 | 28 | 36/36, 36/36 | 16.32/16.3 (+0.10) | 16.27/16.25 (+0.10) | 9.215/9.209 (+0.07) | 0.007869/0.007877 (-0.10) | 13.89/13.9 (-0.07) |
| a10_sa_ref | 36/0 | 36/0 | 36 | 36/36, 36/36 | 20.1/20.1 (+0.00) | 1.067/1.05 (+1.59) | 1.829/1.8 (+1.63) | 0.12/0.1219 (-1.56) | 69.97/71.11 (-1.61) |
| c01_tall_seg | 36/0 | 36/0 | 36 | 36/36, 36/36 | 2.817/2.8 (+0.59) | 1.067/1.05 (+1.59) | 3.235/3.183 (+1.65) | 0.48/0.4876 (-1.56) | 158.3/160.9 (-1.61) |
| c03_log_ramp | 36/0 | 35/1 | 35 | 36/36, 36/36 | 2.75/2.75 (+0.00) | 1.067/1.05 (+1.59) | 2.307/2.27 (+1.63) | 0.48/0.4876 (-1.56) | 222/225.6 (-1.61) |
| c04_lora_border | 36/0 | 35/1 | 35 | 36/36, 36/36 | 2.95/2.9 (+1.72) | 1.067/1.05 (+1.59) | 4.391/4.32 (+1.64) | 0.48/0.4876 (-1.56) | 116.6/118.5 (-1.61) |
| d01_dig_tree | 36/0 | 36/0 | 36 | 36/36, 36/36 | 4.117/4.1 (+0.41) | 0.55/0.55 (+0.00) | 3.408/3.41 (-0.03) | 0.9309/0.9309 (-0.00) | 150.2/150.2 (+0.03) |
| n01_ascpa | 36/0 | 35/1 | 35 | 36/36, 36/36 | 4.117/4.1 (+0.41) | 1.067/1.05 (+1.59) | 2.894/2.848 (+1.63) | 0.12/0.1219 (-1.56) | 44.23/44.95 (-1.60) |
| n02_pingpong | 36/0 | 33/3 | 33 | 31/36, 36/36 | 5.6/5.6 (-0.00) | 4.05/4.05 (-0.00) | 3.791/3.792 (-0.03) | 0.0316/0.0316 (-0.00) | 33.77/33.76 (+0.03) |
| n03_tdac | 36/0 | 31/5 | 31 | 36/36, 36/36 | 1.889/1.889 (+0.00) | 1.2/1.2 (+0.00) | 0.3814/0.3663 (+4.13) | 0.1067/0.1067 (+0.00) | 335.6/349.4 (-3.97) |
| n04_hybrid_msb | 36/0 | 36/0 | 36 | 36/36, 36/36 | 2.65/2.65 (+0.00) | 1.817/1.8 (+0.93) | 2.309/2.29 (+0.83) | 0.07046/0.07111 (-0.92) | 55.49/55.9 (-0.73) |
| n05_os_accum | 36/0 | 35/1 | 35 | 34/36, 36/36 | 5.517/5.5 (+0.30) | 5.467/5.45 (+0.31) | 2.989/2.98 (+0.28) | 0.02341/0.02349 (-0.30) | 42.83/42.95 (-0.27) |
| n06_abft | 36/0 | 33/3 | 33 | 31/36, 36/36 | 3.478/3.478 (-0.00) | 3.428/3.428 (-0.00) | 4.266/4.268 (-0.03) | 0.0378/0.03734 (+1.23) | 30.19/29.99 (+0.67) |
| n07_cap_bp_pipe | 36/0 | 36/0 | 36 | 36/36, 36/36 | 2.6/2.6 (+0.00) | 2.067/2.05 (+0.81) | 2.548/2.528 (+0.80) | 0.06194/0.06244 (-0.81) | 50.24/50.64 (-0.79) |
| n08_casp | 36/0 | 36/0 | 36 | 36/36, 36/36 | 3.483/3.45 (+0.97) | 0.65/0.65 (+0.00) | 2.901/2.821 (+2.82) | 0.1969/0.1969 (-0.00) | 44.12/45.37 (-2.75) |

Over 2 % in this table: n03 (energy +4.1, TOPS/W -4.0) and n08 (energy +2.8, TOPS/W -2.7), both F4.
Not run: c01 and c04 ML on unmodified sources to completion. LLM bench unmodified fails (F3).
