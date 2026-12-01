# Charge static: a05_cap_sram, n07_cap_bp_pipe, c01_tall_seg, c04_lora_border

Design A = best TOPS at 256 x 256 within the accuracy rows; design B = best TOPS in 100 mm2 of inclusive area (study/AREA.md). c01 and c04 have both; for a05, n07 A = B.
Numbers: params.json (60 corners), results/*.json (raw `floor.py eval`), results/variants.json, results/hot_corners.json. Hashes: results/SHA256SUMS.

## Kit feasibility
- All four views stay: 1.8 V FETs (lvt, svt, hvt), MIM and drawn metal are all in sky130_fd_pr. No device is missing.
- c01, c04 use the MIM (minimum 1.0 x 1.0 um = 2.64 fF, 0.84 um between units of a shared bottom plate, card). Matching: card k_c 2.96 %*um (measured at 4 um2 and up; used at 1 um2, extrapolated). Column plates need 1.2 um (KLayout sky130A_mr.drc
  capm.2b, :810-822; the frozen card carries only capm.2a, which is wrong for this use). My cell is transistor-limited (43 um2), so the rule raises line C by 0.8 fF per row and costs no cell area.
- a05, n07 use drawn metal fringe: NO matching data in the kit. sigma_cu = 0.85 % x sqrt(1 fF/c_u) from Tripathi & Murmann (CICC 2013, doi 10.1109/CICC.2013.6658431, abstract quoted by a search result only, 32 nm SOI): ASSUMED.
- VPP cells (13 fF smallest) and the foundry SRAM cell are not used (VPP too big; the SRAM cell is not in this kit's libs).

## Back of envelope (binding corner ss/-40/1.62; ps unless noted)
- c01, c04: t_bit = decision 1153 (simulated; overdrive 8.7 nV = 3.3e-5 LSB of 266 uV) + 4 FO4 (card svt x 1.07) 521 + max(CDAC settle 198, 3 FO4 390) = 2064; t_iss = max(t_dac + t_sh = 2064, 8 t_bit / n_il 8 = 2064) = 2.06 ns (the width search ends with the row/line side and the converter side equal; at tt the row/line side binds: 1.05 vs 0.93). 2 passes at 6 bit: 131.072/(2 x 2.064 ns) = 31.7 TOPS.
  Late comparator tau 111 ps (card's lvt latch: 123 ps); one decade of dv costs 0.26 ns on t_bit. Metastability bound: unresolved decision at trial k costs at most W_k, error power dv x 255 LSB^2 = 10 % of LSB^2/12 (meta_frac, CHOICE), so dv = 3.3e-5 LSB.
- n07: max(t_cmp + t_sh = 2.6 ns, 8 x 1.98 ns) = 15.8 ns; 4 passes ('split' mapping), 2.07 TOPS. a05: 4 (0.56 + 0.34 + 8 x 1.96) ns = 66.4 ns, 4 passes, 0.49 TOPS.
- Row DAC step (0 to 0.65 V) is a large step: simulated, not settle_time; verify_switch.py at the widths used: predictions -3 % to +41 % against the simulation.
- SAR comparator: lvt NMOS-input StrongARM at 0.9 VDD (line at 0.9 VDD, hvt PMOS line switches; 0.4 VDD max pass level for NMOS cell switches). Probe of tail widths: tail 8 um (240 fF, 40 um pair) is both fastest at the cold corner and quieter.

## Table (6 bit, floor.py, 48 sequences, 2 tile seeds; A: TOPS at 256x256; B: TOPS in 100 mm2 inclusive; TOPS/W excludes the reference buffers, see risk 4)
| design | corner | D 6b | worst SNR dB | t_iss ns | passes | A: TOPS at 256x256 | bare mm2 | TOPS/bare mm2 | incl. mm2 | TOPS/incl mm2 | B: TOPS in 100 mm2 | TOPS/W (no ref power) | D/passes 4 b | 8 b |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a05 A | tt/27/1.8 | 0.0233 | 28.0 | 30.81 | 4 | 1.06 | 6.2 | 0.17 | 30.2 | 0.04 | 4 | 0.7 | 0.036/2 | 0.029/4 |
| a05 A | ss/-40/1.62 | 0.0276 | 28.0 | 66.42 | 4 | 0.49 | 6.2 | 0.08 | 30.2 | 0.02 | 2 | 0.9 | 0.035/2 | 0.028/4 |
| a05 A | sf/125/1.62 | 0.0241 | 27.9 | 40.89 | 4 | 0.80 | 6.2 | 0.13 | 30.2 | 0.03 | 3 | 0.9 | 0.030/2 | 0.028/4 |
| n07 A | tt/27/1.8 | 0.0243 | 28.4 | 7.54 | 4 | 4.35 | 7.2 | 0.60 | 27.5 | 0.16 | 16 | 2.8 | 0.026/2 | 0.030/4 |
| n07 A | ss/-40/1.62 | 0.0233 | 28.5 | 15.84 | 4 | 2.07 | 7.2 | 0.29 | 27.5 | 0.08 | 8 | 3.4 | 0.033/2 | 0.029/4 |
| n07 A | sf/125/1.62 | 0.0243 | 28.2 | 9.94 | 4 | 3.30 | 7.2 | 0.46 | 27.5 | 0.12 | 12 | 3.4 | 0.043/2 | 0.035/4 |
| c01 A | tt/27/1.8 | 0.0173 | 29.8 | 1.05 | 2 | 62.31 | 16.2 | 3.85 | 29.2 | 2.13 | 213 | 6.5 | 0.014/1 | 0.012/3 |
| c01 A | ss/-40/1.62 | 0.0168 | 30.2 | 2.06 | 2 | 31.74 | 16.2 | 1.96 | 29.2 | 1.09 | 109 | 8.1 | -0.002/1 | 0.012/3 |
| c01 A | sf/125/1.62 | 0.0223 | 28.5 | 1.63 | 2 | 40.16 | 16.2 | 2.48 | 29.2 | 1.38 | 138 | 8.1 | 0.009/1 | 0.014/3 |
| c04 A | tt/27/1.8 | 0.0166 | 29.7 | 1.03 | 2 | 63.37 | 23.1 | 2.74 | 41.5 | 1.53 | 153 | 4.5 | 0.047/1 | 0.017/3 |
| c04 A | ss/-40/1.62 | 0.0194 | 30.0 | 2.06 | 2 | 31.74 | 23.1 | 1.37 | 41.5 | 0.76 | 76 | 5.5 | 0.030/1 | 0.017/3 |
| c04 A | sf/125/1.62 | 0.0240 | 28.5 | 1.51 | 2 | 43.54 | 23.1 | 1.89 | 41.5 | 1.05 | 105 | 5.5 | 0.032/1 | 0.019/3 |
| c01 B | tt/27/1.8 | 0.0258 | 28.6 | 1.02 | 2 | 64.11 | 13.6 | 4.73 | 25.8 | 2.49 | 249 | 6.8 | 0.037/1 | 0.016/3 |
| c01 B | ss/-40/1.62 | 0.0225 | 29.1 | 2.16 | 2 | 30.39 | 13.6 | 2.24 | 25.8 | 1.18 | 118 | 8.4 | 0.014/1 | 0.015/3 |
| c01 B | sf/125/1.62 | 0.0261 | 27.0 | 1.50 | 2 | 43.64 | 13.6 | 3.22 | 25.8 | 1.69 | 169 | 8.4 | 0.039/1 | 0.019/3 |
| c04 B | tt/27/1.8 | 0.0226 | 28.6 | 1.03 | 2 | 63.67 | 19.9 | 3.21 | 37.5 | 1.70 | 170 | 4.5 | 0.045/1 | 0.019/3 |
| c04 B | ss/-40/1.62 | 0.0233 | 29.0 | 2.16 | 2 | 30.40 | 19.9 | 1.53 | 37.5 | 0.81 | 81 | 5.5 | 0.035/1 | 0.018/3 |
| c04 B | sf/125/1.62 | 0.0340 | 27.0 | 1.50 | 2 | 43.81 | 19.9 | 2.21 | 37.5 | 1.17 | 117 | 5.5 | 0.031/1 | 0.022/3 |

## 192 sequences x 4 draws (finalcheck procedure) at the noise corner sf/125/1.62
- c01 A: D +0.0275 +- 0.0044 (bar 0.05 PASS, gate 0.04 PASS), lowest worst-layer SNR 28.5 dB
- c04 A: D +0.0303 +- 0.0015 (bar 0.05 PASS, gate 0.04 PASS), lowest worst-layer SNR 28.4 dB
- n07 A: D +0.0266 +- 0.0041 (bar 0.05 PASS, gate 0.04 PASS), lowest worst-layer SNR 27.6 dB
- a05 A: D +0.0292 +- 0.0026 (bar 0.05 PASS, gate 0.04 PASS), lowest worst-layer SNR 27.9 dB
- c01 B: D +0.0342 +- 0.0043 (bar 0.05 PASS, gate 0.04 UNRESOLVED), lowest worst-layer SNR 26.9 dB
- c04 B: D +0.0342 +- 0.0011 (bar 0.05 PASS, gate 0.04 PASS), lowest worst-layer SNR 26.9 dB
- c01 nr128 (MIM, huge comparator): D +0.0393 +- 0.0038, bar 0.05 PASS, gate 0.04 UNRESOLVED, lowest worst-layer SNR 27.0 dB
Not run elsewhere. Hot corners (every process at 125 C/1.62, 2 seeds): D 0.021 to 0.028, worst SNR 27.9 dB, all pass.

## Accuracy: what fixes the 26 dB row and at what cost (48 sequences, 2 seeds)
| variant (sf/125/1.62 and tt; 48 sequences, 2 tile seeds; t_iss at the worst corner; bare mm2 without inclusive overhead) | D sf125 | worst SNR dB | D tt | SNR tt | t_iss ns | bare mm2 |
|---|---|---|---|---|---|---|
| c01_final | 0.0223 | 28.5 | 0.0173 | 29.8 | 2.06 | 16.2 |
| c01_nr16 | 0.0320 | 28.0 | 0.0270 | 28.6 | 1.94 | 50.0 |
| c01_nr32 | 0.0317 | 28.9 | 0.0280 | 29.8 | 2.00 | 27.2 |
| c01_nr128 | 0.0297 | 27.0 | 0.0200 | 28.5 | 2.14 | 10.3 |
| c01_cmpbig | 0.0261 | 27.0 | 0.0258 | 28.6 | 2.16 | 13.6 |
| c01_fringe1f | 0.0256 | 27.1 | 0.0186 | 28.8 | 2.08 | 14.9 |
| c01_fringe1f_cu3pct | 0.0312 | 26.6 | 0.0223 | 28.0 | 2.08 | 14.9 |
| c01_fringe1f_cmpbig | 0.0289 | 25.8 | 0.0219 | 27.7 | 2.17 | 12.6 |
| c01_fringe015f_shipped_cu | 0.2253 | 16.9 | 0.1449 | 18.9 | 2.20 | 14.3 |
| c01_navg2 | 0.0181 | 28.8 | 0.0167 | 29.5 | 4.13 | 16.2 |
| n07_final | 0.0243 | 28.2 | 0.0243 | 28.4 | 15.84 | 7.2 |
| n07_small_05f | 0.0469 | 25.7 | 0.0432 | 26.3 | 17.66 | 6.5 |
| n07_cp0p5pct | 0.0121 | 31.5 | 0.0102 | 31.8 | 15.84 | 7.2 |
| n07_cu3pct | 0.0281 | 27.6 | 0.0268 | 27.8 | 15.84 | 7.2 |
| a05_final | 0.0241 | 27.9 | 0.0233 | 28.0 | 66.42 | 6.2 |
| a05_cp0p5pct | 0.0056 | 32.3 | 0.0056 | 32.3 | 66.42 | 6.2 |
| a05_cu3pct | 0.0303 | 27.3 | 0.0267 | 27.4 | 66.42 | 6.2 |
- Shipped-value failure (c01, c04, 24.3 dB): comparator noise against the 1.66-unit LSB (floor.md finding 6). The fix is comparator noise and unit capacitance, not t_iss.
- c01 with the 0.15 fF shipped capacitor is hopeless with the real line: D 0.145 at tt, 18.9 dB (row 'c01_fringe015f_shipped_cu'): the line wire alone (1.45 fF per row, card met4 dense x 6.6 um) exceeds c_u. With real capacitors c_u = 2.64 fF (MIM) or 1 fF fringe is fine.
- MIM units (kit-backed matching) vs fringe 1 fF: same t_iss; with sigma_cu 3 % the fringe still passes 26 dB (26.6 dB at sf125), MIM is at 28.5.
- c01 with the 'big' comparator (120 fF, 20 um): 27.0 dB at sf125, D 0.026, area 13.6 mm2 bare vs 16.2; design B for c01. The 'huge' (240 fF, 40 um): 28.5 dB, +19 % bare area, design A.
- a05: passes (28.0 dB). n07: 0.5 fF + small comparator 25.7 dB FAIL; 1 fF + 'big' 28.2 dB (design A, +16 % area, t_iss shorter).
- Segments (rows per segment of c01): 64 is the only one that is clean at both corners with the best TOPS/mm2 inside the rules: nr16 D 0.032 at sf125 but 50 mm2 bare; nr32 D 0.032; nr128 D 0.030/27.0 dB but D 0.039 +- 0.004 at the 192-sequence check, gate UNRESOLVED.
- a05/n07 use 'split' (4 passes): 'off' (2 passes) fails at D ~0.9 because the line parasitic (view's sigma_cp 5 % on c_par, more than half of a05's C_line) is a per-line gain error. 0.5 % gain error (a calibration I cannot derive) would allow 'off'.

## Throughput, area and design B
- c01/c04 n_il: B (TOPS/mm2 inclusive) still rises at n_il 8 (model maximum). n_il 1/2/4/8 at c01 A (huge, worst corner, inclusive): t_iss 16.5/8.2/4.1/2.06 ns, 0.34/0.57/0.82/1.09 TOPS/mm2. ADC area dominates (c01 A inclusive 29.2 mm2).
- Design B for c01 (TOPS/incl mm2, worst corner ss/-40/1.62): best 'big' comparator, nr 64, n_il 8: 1.18 (B 118 TOPS in 100 mm2), gate 0.04 UNRESOLVED (D 0.0342 +- 0.0043); nr128 + 'huge' gives 1.70 (170 TOPS/100 mm2) but gate UNRESOLVED (D 0.0393 +- 0.0038).
  Design A (huge, nr 64, gate PASS): 1.09 (109 TOPS/100 mm2). The nr 128 point is the best equal-area candidate; whether the unresolved gate counts is for whoever decides (the statement here is the rule's verdict). c04 B (big): 0.81 (81), gate PASS.
- Inclusive area, one tile instance (study/AREA.md items), um2; c01 A 114,000 (63,300 bare); a05 29,500 (6,100 bare); n07 26,800 (7,000 bare); c04 A 162,000 (90,200 bare). Items in params.json `inclusive_area`:
  range multiplier 8.7-13k (item 5), recombination and block adders 7.0-10.6k (c01/c04), converters incl. logic at 0.70 and trim (58k c01 A, 4.7k a05), references 0.03k (a05) to 4.6k (c04 A), row decode/registers 0.2k (a05) to 11.5k (c01). Items not included: wells, taps, wiring
  beyond utilisation factors, level-bus distribution metal; TOPS/W excludes 7 to 10 W of reference-buffer static power at c01/c04 A (1.6 W n07).

## Binding parameter for throughput
c01, c04: t_bit (decision at ss/-40/1.62: comparator + logic) with n_il at the model's maximum 8; at tt it is t_dac + t_sh. a05, n07: t_bit x conversions and 4 passes.

## Three largest risks
1. Comparator noise (prim.comparator_noise with slope and drop measured from my decks, card gamma tt only) and the StrongARM topology itself (my choice, not simulated with noise). It sets every SNR above; the late-regeneration tau is a kit-model latch.
2. Reference buffers: row-level buses of 7.7 pF per tile (c01 A) need 15 mA at gm/Id 8, CDAC references 1.2 mA: 7.5 W over the 256 tiles, not in the floor energy. The table TOPS/W therefore ignores 7.5 W next to 3.9 W (ss) / 9.5 W (tt): about 2 to 3 times lower. The level bus and reference settling is also not in t_iss.
3. MIM matching at 1 um2 (extrapolated), fringe matching ASSUMED; a05/n07 'sigma_cp' choice; the cell is 48 transistors at standalone footprint (layout not done); wells, taps, routing and decoupling are outside every area.

## What I am least sure of
Comparator and its tail size (chosen from a 24-point probe), the metastability fraction (10 % of quantisation, CHOICE), droop of the line switches (hvt leakage, worst-case |VDS| estimate 0.9 mV vs LSB 266 uV at fs/125/1.62; not charged to accuracy), logic transistor counts.

## Anchors (measured silicon)
- Jia et al. 2018 (arXiv 1811.04047, 65 nm charge-domain, MOM 1.2 fF per cell, 152/297 1b-TOPS/W, 4.7/1.9 1b-TOPS): text read. CAP-RAM JSSC 2021 (arXiv 2107.02388, 65 nm, 573.4 GOPS at 70 MHz, 3.4 TOPS/mm2, 49.4 TOPS/W; 4b inputs, binary/ternary weights): text read. Neither is a comparable
  precision or node to this design; the closest direct comparison is their 1.2-fF caps (here 2.64 fF MIM). A 130 nm 8-bit SAR at 150 MS/s (6.7 ns) appears only in a search summary (doi 10.1184/R1/6721385; not read); my 8 x 2.06 = 16.5 ns per conversion is the same order.

## Choices and history
- About 16 accuracy probes at guessed values preceded the derivation; then a first design with three faults I found by re-auditing: comparator biased at VDD/2 while the line switches conduct only at 0.3 VDD (its t_iss was 1.60 ns, 1.3x optimistic), an invented metastability fraction (1 %), and a missing
  sampler settling term; redone with consistent circuits. The first c01 area missed the wider cell switch area (fixed). The level-bus load and the KLayout MIM spacing were added after the equal-area spec arrived (user instruction 08:57, study/AREA.md 08:57; ASK 11).
- All results of the two earlier versions are archived in scratch (results/superseded*, not delivered). params_v3.json archived before the buffer-load fix; no evaluated parameter changed with it.
- Re-optimised after seeing results: comparator size (n07), cap type (c01, fringe to MIM), nr and n_il. All points listed in results/variants.json (17 rows) and B_scan in params.json; the nr-128 4-draw check was run once.
- Mistakes disclosed: first sweep ran multi-threaded (OMP unset; single-thread after); early deletion of my own superseded ngspice traces; one empty dummy file created in study/ and removed; arXiv PDFs fetched with a browser-like User-Agent into scratch only; running floor.py outside nix develop (6 identical numpy errors, my misuse);
  the working directory was moved by the harness into other families' directories, where I ran only absolute-path commands and read nothing.

## Commands (nix develop, OMP_NUM_THREADS=1, SCRATCH_CMP=scratch dir)
python3 cmp_sweep.py; python3 derive.py (asserts; params.json); python3 verify_switch.py; python3 eval_run.py tt/27/1.8 ss/-40/1.62 sf/125/1.62; python3 eval_run.py B <same corners>; python3 hot_corners.py; python3 variants.py; python3 finalcheck_cs.py VIEW sf/125/1.62 [B | c01_nr128]; python3 mkrecord.py. CLI lines of every floor.py call are in results/logs/*.log (CMD).
