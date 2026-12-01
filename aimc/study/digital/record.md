# Digital baseline (phase 2): d01_dig_tree, a10_sa_ref, native 6-bit-word tile. Kit sky130A, sky130_fd_sc_hd.

## CORRECTION AND EQUAL-AREA RESULT (third report; supersedes every t_clk, TOPS and area below)
### Fourth report: values A and B (study/AREA.md). Full table of every row and corner: results/ab_table.md (ab_values.json). These are recomputed with the wires between blocks at their real length (next paragraph), so they differ from the third report by up to 1 %.
A = TOPS at 256 x 256, B = TOPS/mm2 x 100 mm2 (inclusive area), W = TOPS/W. Corner A / B / W:
| row | tt 25 | ss -40 | ss 100 | ff -40 | ff 100 | mm2 |
|---|---|---|---|---|---|---|
| native_fast, best for A | 98.3 / 39.5 / 0.33 | 45.2 / 17.8 / 0.43 | 51.4 / 20.7 / 0.42 | 149.7 / 60.2 / 0.28 | 154.6 / 61.6 / 0.26 | 248.8 |
| native density (cs2, every 2, T 1.35), best for B at tt and ff | 66.0 / 42.0 / 0.53 | 28.1 / 17.9 / 0.70 | 31.6 / 20.0 / 0.68 | 108.9 / 69.1 / 0.45 | 109.1 / 69.3 / 0.43 | 157.2 |
| native density (cpa, every 2, T 1.15), best for B at ss -40 | 61.2 / 41.7 / 0.62 | 28.2 / 19.2 / 0.82 | 30.3 / 20.6 / 0.80 | 95.1 / 63.5 / 0.53 | 92.0 / 61.4 / 0.50 | 147.0 |
| native density (cs2, every level, fastest), best for B at ss 100 (tied) | 83.3 / 41.2 / 0.42 | 37.4 / 18.5 / 0.55 | 42.9 / 21.5 / 0.54 | 128.4 / 63.5 / 0.36 | 124.6 / 62.5 / 0.34 | 202.1 |
| d01_fast | 51.6 / 28.4 / 0.23 | 23.7 / 13.1 / 0.30 | 27.7 / 15.2 / 0.29 | 78.8 / 43.4 / 0.19 | 80.5 / 44.3 / 0.18 | 181.5 |
| d01 density (cs2, every level, fa_1, T 1.15; best for B) | 48.4 / 33.5 / 0.28 | 21.0 / 14.5 / 0.37 | 23.6 / 16.3 / 0.37 | 75.3 / 52.2 / 0.24 | 73.8 / 51.2 / 0.23 | 144.5 |
| a10_fast split, 4 passes (valid as synthesised) | 16.1 / 8.8 / 0.14 | 7.4 / 4.1 / 0.18 | 8.3 / 4.5 / 0.18 | 24.6 / 13.4 / 0.12 | 23.8 / 13.0 / 0.11 | 182.8 |
native_fast is KEPT for A. A row of the same architecture at another abc target read 105.1 at tt (selection seeds 103.7), fresh seeds 99.8 (98.1..100.5): that is selection noise, so it is not the A design (results/ab_fastest.json, 405 of 405 outputs, its W 0.33).
A and B disagree on the architecture (heap every level for A, cs2 / cpa for B) and W also moves the other way; B's best has 1.3 to 1.9x higher W than native_fast at the same corner. d01 A is 2 passes, a10 split 4.
**A boundary I had under-wired (found while doing this):** the adders' and output units' wires used their own side (about 70 um) instead of the neighbouring block's (486 um). outq17 tt 1.12 -> 1.34 ns, outq13 1.18 -> 1.48: slower than native_fast's column. A boundary register (opt-in `inreg`, about 500 um2 placed per unit, charged in the area)
brings outq17 to 1.13 and outq13 to 1.11; the smallest version that keeps up is picked. Effect on B of the winners: at most 1 % (tt 0.423 -> 0.420, ss -40 0.192 unchanged, ss 100 0.216 -> 0.215, ff 0.692 -> 0.691 and 0.693 unchanged). No row is limited by a block after this (the * marks in ab_table.md are none).
**Endpoint audit (ab.py audit):** every flop D pin and every output bit of the 9 architectures has a timed arrival except 384 / 256 / 64 x-port pins (timed at the previous column's xo endpoint) and 16 pins in a10_fast, which I traced: all 16 are driven only by weight latches (static).
(1) **d01_fast at ss/-40, 2.674 vs 2.76:** same design and placement seed (4). 2.674 ns is the COLUMN clock (retime.json `reported`); 2.761 ns is the TILE clock, set by the old output unit outq13, and is what params.json and the first record used. The label was missing, the numbers are both right. retime.json now carries `scope` and `tile_clock_reported`; the tile clock is now 2.77 (median-B seed, resized column, 486 um wires, registered output unit).
(2) **Files changed after the first report** (gen.py, dflow.py, sta.py; none changed between the first and second report by my own history, which I cannot prove from a hash because that list was overwritten):
 gen.py: opt-in `shared` argument, shared_cols(), csacc() (3rd report) and `inreg` (4th). Default text identical on 153 calls over every style and width against the saved copy.
 sta.py: opt-in `ends` (output ports are register endpoints with wire load, RC and setup), period target `T` stop and longer area recovery in resize only when `ends`. Default path unchanged: old rows reproduce to 1e-9 s (retime.py assert).
 dflow.py: opt-in `ends` argument and method, and `port()` returns no start point when ends is on (the xo endpoint covers it). Not a change to any first-report number. syn.py, gsim.py, stim.py, dcheck*.py: unchanged.
 Rerun on the changed files: gate-level self-check passes; 405 of 405 outputs on all 9 rebuilt architectures and on 9 of the density rows; ABC stime check returns the identical 1948 / 4106 ps (mine 1946 / 3843, 6 % fast at ss).
 **Forward path in the ABC check:** ABC cannot time it as a whole (no flop clk-to-q, no wire R, no setup). What it can time is the forwarding buffer driving its wire load: 5 buffer sizes x 2 loads x tt and ss, mine is +1.0 to +6.8 % slower (never faster), results/xcheck2.json.
 The whole path was then simulated with transistors (register, buffer, 486 um of 10 RC sections, pin): the STA is +31 to +52 % slower than SPICE, as expected from netlists without layout parasitics (so neither check can show it optimistic, and neither can validate the parasitics).
Power of a10 'split' is now simulated with split codes (the third report doubled 'off' energy).

**The bar (tops_mm2_vs_digital), native tile, one pass, 8-bit power-of-two output (D 0.0066, worst layer 36.1 dB), inclusive area:**
| corner | TOPS/mm2, 5-seed median | seed range | fresh seeds 11..15 | config (bx 5, carry-save) | t_vec ns | inclusive mm2 | TOPS/W (blocks estimated) |
|---|---|---|---|---|---|---|---|
| tt 25 1.80 | **0.423** | 0.414..0.429 | 0.421 | cs2, registers every 2 levels, fa_1, fastest sizing | 1.88 | 164.6 | 0.52 |
| ss -40 1.60 | **0.192** | 0.183..0.199 | 0.194 | cpa, every 2, fa_1, T = 1.15 x fastest | 4.65 | 146.9 | 0.83 |
| ss 100 1.60 (nearest to 125) | **0.216** | 0.208..0.221 | 0.211 | cs2, every level, fa_1, fastest | 3.06 | 198.9 | 0.55 |
| ff -40 1.95 | **0.692** | 0.683..0.698 | 0.685 | cs2, every 2, fa_1, T = 1.35 x fastest | 1.20 | 157.4 | 0.46 |
| ff 100 1.95 | **0.693** | 0.689..0.698 | 0.695 | same | 1.20 | 157.5 | 0.43 |
One netlist for all corners (cs2, every 2, T = 1.35): 0.420 / 0.179 / 0.201 / 0.692 / 0.693. d01 best: 0.336 / 0.146 / 0.166 / 0.523 / 0.516, its fresh seeds 0.318 / 0.135 / 0.166 / 0.500 / 0.518 (selection optimism up to 7 %).
The best few, the AREA.md lines and the corrected first-report rows: results/opt_final.txt, opt_table.md. The optimum is FLAT: 4 to 5 architectures lie within 5 % at tt and 8 % at ss/-40, the size of the seed spread, so the config is not resolved, only the value.
Isolated-line wire C instead of dense met2 (upper end): native 0.479 tt, 0.219 ss/-40, 0.239 ss/100, 0.817 ff/-40, 0.811 ff/100 for the winners (+10 to +19 %; heap reaches 0.522 tt, 0.227 ss/-40). results/opt_iso.json.
**Bug in the first two reports:** the path from a column's x register through its forwarding buffer to the next column's register, and the path from the column output to the block adder, were never timing endpoints, and area recovery shrank the buffers.
As sized, the reported designs need more time (native_fast tt 1.87 not 1.34, ss 4.82 not 2.95; d01_dense ss 6.06 not 4.21). Resized with the paths timed, t_clk moves -5..+3 % and column area 0..+7 % (results/retime.json). Found by checking my own assumption, not by any earlier check; 'STA equals ABC' could not see it.
native_dense corrected reads 0.221 at ss/100, above the 0.216 'winner': same architecture, the seed picked by ss/-40 rather than by ss/100 (inside the 0.208..0.221 range).
Method: objective passes x t_clk x inclusive area fixed before stage 1; 160 netlist configurations x 4 period targets (stage 1, seed 1), 16 configurations with x registers shared by 2 or 4 columns x 4 targets (stage 2), 17 finalists x seeds 1..5.
Added levers: period-targeted sizing with area recovery, two abc targets, adders and output units chosen at the smallest pipeline depth that keeps up (they were oversized), d01 and native 5/3/2/1 bits per pass.
**Tried and lost (native, best TOPS/mm2 at tt / ss/-40 / ff/-40):** 5 bits per pass 0.431 / 0.188 / 0.687; 3 bits (2 passes) 0.341 / 0.150 / 0.539; 2 bits (3 passes) 0.319 / 0.140 / 0.510; bit-serial (5 passes) 0.259 / 0.114 / 0.415 (seed 1). x registers shared by 2 or 4 columns: no gain beyond noise.
**Not tried:** pulsed-latch or two-phase-latch pipelines (dlxtp 15 vs dfxtp 20 um2; flops are the largest cell class, so this is the largest untried idea, perhaps 10 to 15 %, needs hold and pulse verification); Booth recoding; non-uniform register cuts; 7:3 or 4:2 compressors; retiming;
custom or SRAM weight storage (none in this PDK; latches are 5.6 of 165 mm2); a size sweep at corners other than ss/-40; hd alternatives (hs, hdll not in this kit install); more than 5 seeds; layout. Time-multiplexed or shared multipliers: not simulated. They cannot help
TOPS/mm2 here: the multiplier and tree are fully used every clock, so sharing one over m weights divides TOPS by m and removes only the part of the area that is not weight storage and x registers.
Checks: 405 of 405 outputs exact on each of the 8 winning netlists (every column that was simulated, shared tiles were not winners); hold slack >= 0.15 ns at every corner, from max-edge tables so optimistic by the edge difference; csacc verified in RTL; a generator-text equality test and the old rows reproduce to 1e-9.
d01 activity uses unscaled digits (the view scales the high digit by 2). TOPS/W of blocks, input tree and deskew is estimated as flop count x clock energy x 1.35. Estimated area lines total 3.4 mm2 (2.1 %), clock generator 0.05 mm2 ASSUMED.
Choices made after seeing results: ends-timing added after the bug; small-block library after the first block area read 4.6 % of the tile; `finalists` deduplicates equal netlists (after stage 2). Objective, seeds and the pick rule did not move. First-report rows kept unchanged below and marked invalid.
Commands: ab.py small | rows ; ab_table.py ; ab_fastest.py ; xcheck2.py OUT.json ; xcheck.py ; retime.py ; opt.py small | stage1 | stage2 ; opt_final.py seeds | fresh | power ; opt_table.py ; opt_table.py iso.

## Read this first (first report; TOPS, t_clk and area superseded above, D and SNR still valid)
- **Bar for `tops_vs_digital`: native_fast, 97.9 TOPS at tt/25/1.80, 44.5 at ss/-40/1.60, 148.9 at ff/-40/1.95** (one pass per word, t_vec = t_clk). Same design as TOPS at isolated-wire C: 125.2 / 53.9 / 199.1 (optimistic end);
  with 0.25 ns clock uncertainty instead of the derived skew: 88.4 / 43.9 / 124.0. An analog tile inside 88..125 TOPS at tt is not separated from this bar by my uncertainty. Use the corner's own value, not the tt one.
- Not laid out: area, wires and t_clk come from synthesis plus a placement ESTIMATE (my annealer, not legalised, not routed). Post-layout usually loses speed; no number here is sign-off.
- The typed clocks (0.5 ns d01, 1 ns a10) are replaced: d01 1.23 ns tt / 2.76 ns ss; a10 2.04 / 4.41 ns. They were 2.5x and 2.0x too fast at tt.

## Kit feasibility
d01, a10, native: feasible (hd cells only, no special device). Liberty present: tt 25 and 100 C 1.80; ss -40 and 100 C 1.60; ff -40 and 100 C 1.95 (also ff 1.56/1.65/1.76, ss 1.28..1.76, unused).
**Missing: sf, fs (all), 125 C (all), 1.62 V (1.60 used, pessimistic), 1.98 V (1.95 used), 27 C (25 used).** sf/fs bounded with the card's hd FO4 at -40/1.62: ss 161 ps, sf 142, fs 90, tt 96, so ss binds; not a timing run.

## Back of the envelope, t_iss
hd FO4 (card logic.hd.fo): tt/27/1.8 80 ps, ss/-40/1.62 161 ps. One full adder between registers: clk-to-q ~0.40 + xnor 0.15 + xnor 0.35 + setup 0.10 = 1.00 ns; x 1.05 derate + 0.10 skew = 1.15 ns, plus wire spread: 1.34 ns (17 FO4).
ss: 1.34 x 161/80 = 2.7 ns (measured 2.95). native 1 pass: 131072 ops / 1.34 ns = 98 TOPS. d01: 2 passes x 1.23 = 2.47 ns = 53. a10: 2 x 2.04 = 4.07 ns = 32 (4b x 3b multiplier in one stage binds).
Area: 4838 flops / 64 rows = 76 flops/MAC x 20 um2 = 1513 of 2494 um2 cell area (clock buffers come on top) per MAC; / 0.7 density = 3614 um2; x 65536 = 237 mm2 + outputs = 246 mm2.

## Designs (rule written before the final runs but AFTER a preliminary K = 64 native sweep had been read: fast = smallest t_clk at ss in the K = 64 sweep, dense = smallest area x t_clk, cool = fewest flops within 2x of fastest)
All: sign-magnitude, weights in one dlxtp_1 per bit (15.0 um2 cell; 86 um2/MAC placed, included), x registered per column and forwarded by buf_4, sign of x one clock early, continuous streaming, one vector per clock.
native: 64-row blocks, four exact block sums added in pipelined adders, ONE rounding unit per column (shift 0..7, round, saturate to 8 bit); NC = 4 per tile.
Sweep: 68 configurations each for native and d01 (carry-save tree or binary tree of carry-propagate adders; multiplier resolved / one carry-save level / partial products straight into the tree; registers every 1,2,3,4 levels or none; fa_1 or xnor2+maj3; two abc targets), 6 for a10. Tables: results/sweep_*.txt.
Trend (native, K = 64, one seed, fastest of each group, t_clk ss ns / um2 cell area per MAC): registers every level 2.9 / 2507; every 2 3.9 / 1881; every 3 4.6 / 2076; every 4 5.3 / 1629; none 19.1 / 1331.
Binary CPA tree: every level 5.8 / 1522, every 2 7.4 / 1384, every 3 8.3 / 1432, none 11.5 / 1539. Best area x t_clk per depth relative to the best (lower is denser): 1: 1.00, 2: 1.08, 3: 1.10, 4: 1.24, none: 3.78; binary tree 1.32.

| design (picked config) | corner | t_vec ns | TOPS | mm2 | TOPS/mm2 | TOPS/W liberty | TOPS/W spice-scaled | leak W |
|---|---|---|---|---|---|---|---|---|
| native_fast (csa, heap, every level, xnor+maj) | tt 25 1.80 | 1.34 | 97.9 | 246 | 0.398 | 0.33 | 0.50 | 0.000 |
| | ss -40 1.60 | 2.95 | 44.5 | 246 | 0.181 | 0.44 | 0.66 | 0.000 |
| | ff -40 1.95 | 0.88 | 148.9 | 246 | 0.605 | 0.28 | 0.43 | 0.000 |
| | ff 100 1.95 | 0.86 | 151.9 | 246 | 0.617 | 0.27 | 0.41 | 0.20 (125 C: 0.63) |
| native_dense (csa, cs2, every level, fa_1) | tt / ss | 1.60 / 3.57 | 82.1 / 36.7 | 198 | 0.415 / 0.185 | 0.42 / 0.56 | 0.63 / 0.83 | ff125 0.53 |
| native_cool (csa, cpa, every 4 levels) | tt / ss | 2.38 / 5.34 | 55.1 / 24.5 | 163 | 0.339 / 0.151 | 0.59 / 0.77 | 0.77 / 1.01 | ff125 0.40 |
| d01_fast (2 passes) | tt / ss | 2.47 / 5.52 | 53.1 / 23.7 | 180 | 0.296 / 0.132 | 0.23 / 0.30 | 0.35 / 0.46 | ff125 0.47 |
| d01_dense (2 passes) | tt / ss | 3.60 / 8.43 | 36.4 / 15.6 | 111 | 0.328 / 0.140 | 0.40 / 0.53 | 0.58 / 0.76 | ff125 0.29 |
| a10_fast, **split, 4 passes: the only mapping valid for the hardware in the area** | tt / ss | 8.14 / 17.63 | 16.1 / 7.4 | 205 | 0.079 / 0.036 | 0.11 / 0.14 | 0.16 / 0.20 | ff125 0.53 |
| a10_fast, off, 2 passes: NEEDS the unsynthesised bias constant | tt / ss | 4.07 / 8.81 | 32.2 / 14.9 | 205 | 0.157 / 0.073 | 0.22 / 0.28 | 0.31 / 0.41 | ff125 0.53 |
| a10_mac (as drawn), off, 2 passes: same condition | tt / ss | 5.82 / 12.10 | 22.5 / 10.8 | 220 | 0.102 / 0.049 | 0.23 / 0.31 | 0.30 / 0.39 | ff125 0.51 |
Full table: results/table.md. Placement-seed spread of t_clk (5 seeds, median reported), native_fast: tt 1.32..1.40, ss 2.91..3.12; d01_fast: tt 1.16..1.35, ss 2.61..2.97.
Bits: native 4 bit 1 pass (same t_vec), 6 bit 1, 8 bit 2 passes (97.9 -> 49 TOPS; correction: the 8-bit D was computed as ONE exact product, so it holds only if the passes are added before rounding, which needs an accumulator per column not in the native area).
The `clip` field of the 9-, 10- and 17-bit native rows in native_D.json is an artefact (floor.py counts codes beyond +-128) and is not used. d01: 1 / 2 / 3 passes. a10 ('off'): 1 / 2 / 2.
Energy per MAC, native_fast tt (fJ): clock pins 3125, clock tree 1082, switching 919, internal 505, D pins 76. Clock power is 73 %; no clock gating is modelled. Throughput-first pipelining is what costs TOPS/W.

## Accuracy (floor.py's own evaluate, network seed 1; 4 draws x 192 sequences unless said)
| tile | output | D | min-layer SNR dB |
|---|---|---|---|
| native, K = 256, x 6 bit | exact 17 bit | 0 (by construction) | inf |
| | 8 bit, YLSB real | 0.0053 +- 0.0009 | 36.8 |
| | **8 bit, YLSB power of two (the shifter that is in the area)** | **0.0066 +- 0.0020** | **36.1** |
| | 7 bit / 9 bit pow2 / 10 bit pow2 | 0.0128 / 0.0026 / -0.0003 | 33.3 / 41.9 / 46.2 |
| native x 4 bit / 8 bit, out 8 bit pow2 | | 0.0020 / 0.0063 | 35.5 / 36.1 |
| d01, YLSB real (floor.py) / pow2 (hardware) | 8 bit | 0.0034 / 0.0012 | 37.7 / 36.4 |
| a10 'off', YLSB real (floor.py) | 8 bit | 0.0116 +- 0.0012 | 29.5 |
| **a10 'off', pow2 as synthesised** | 8 bit | **0.0726: FAILS** | **18.8** |
| **a10 'split' (4 passes), pow2 as synthesised** | 8 bit | **0.0130 +- 0.0011, passes** | **26.7** |
| a10 'split', pow2, bias constant removed / YLSB real | 8 bit | 0.0064 / 0.0076 | 37.1 / 32.2 |
| a10 'off', pow2, bias constant removed | 8 bit | 0.0229 +- 0.0024 | 26.5 (bar 26.1) |
Output width the 8-bit code comparison needs: internal 17 bits (|y| <= 31*7*256 = 55552), output 8 bits suffices (7 bits also passes). YLSB shift needed at 6 bit: 3..5 (native), 0..3 (d01), 0..4 (a10).
D control: my d01 real-LSB D = 0.0034334 equals the independent value in floor.md amendment 5.
a10 finding: round-half-up with a power-of-two LSB has mean error +0.5 unit per block and pass. Predicted before the run +12.25, measured +12.28; removing it recovers 26.5 dB (results/bias_test.json). For d01 the same formula predicts +3.18,
measured +2.26, and removing it does not help, so it is not a general law. Consequence: **floor_a10_*.json (D 0.0102) are for a real-valued LSB whose multiplier is NOT in my a10 area or energy; the a10 rows are valid only with the bias constant in the accumulator (not synthesised).**
floor.py eval raw output for params.json: results/floor_{d01,a10}_{tt27,ssm40,ffm40}.json (4, 6, 8 bit, 2 tile seeds; timing cannot change D on an exact tile). FAIL of any row: none except a10 'off' pow2 above.

## Mapping selection (correction, after the first report; lead's instruction)
floor.py's `best` is not used: it ignores the frozen snr_layer_min_6b row. select_map.py takes the fastest of `mappings` with D <= 0.04, clip <= 0.016 and worst layer >= 26.1 dB at every corner (tt, ss/-40, ff/-40, ff/100); both a10 rows are kept: results/selection.json.
d01: one mapping, valid everywhere (no change). a10 with a real LSB: 'off' (as before). **a10 as synthesised: 'off' fails at every corner, 'split' is selected, so a10 is 16.1 TOPS tt / 7.4 ss, not the 32.2 / 14.9 of my first report.** The first report's a10 row described hardware I had not synthesised.
Margins are thin: 'split' 26.7 and debiased 'off' 26.5 against 26.1 dB (one network, 4 draws). The a10 energies were measured with 'off' pin codes; the 4-pass rows double them and were not resimulated with 'split' codes. 4- and 8-bit a10 hardware (pow2) was not run.
The bar (native_fast) is unchanged: it has one mapping, worst layer 36.1 dB.

## Checks made
- Gate-level simulation with liberty delays, real network weights and codes: 405 of 405 outputs per design equal the exact integer sum (native, d01, a10).
- STA vs ABC `stime` on one 5x3 multiply-add, same liberty: tt 1946 vs 1948 ps, ss 3843 vs 4106 ps (mine 6 % fast at ss; input driver handled by its mean) (xcheck.py). Not checked against a commercial or open STA: none in the shell.
- Liberty vs transistors (SPICE netlists have no layout parasitics): liberty is 0 to 70 % slower on delay (5 cells, 2 corners; worst fa_1 ss: 1180 vs 696 ps) and 1.15 to 2.65x higher on energy per edge; dfxtp_1 clock energy 39.8 fJ (liberty) vs 17.3 fJ (SPICE); leakage 2.5 to 8.4x higher at ff/100 (3.8x on the 7-cell sum). "spice-scaled" TOPS/W uses these ratios and is a lower bound on power.
- ff/125 leakage = liberty ff/100 x SPICE ratio 125/100 (3.1 on average over 7 cells): 0.63 W native_fast. With SPICE absolute leakage it would be about 3.8x lower (0.17 W). Range disclosed, not resolved.

## Silicon anchors (Table I of Oh, Lin, Seok, ESSCIRC 2023, doi 10.1109/ESSCIRC59616.2023.10268725; read from the PDF)
1. Chih, ISSCC 2021 16.4, 22 nm, 64 Kb, 500 MHz at 0.72 V, 4.53 TOPS/mm2 and 24.7 TOPS/W (8b-op convention of that table; 16.3 and 89 in the title). Scaled by area only, (130/22)^2 = 35: 16.3 -> 0.47 TOPS/mm2; native_fast is 0.40.
2. D6CIM (same paper), 28 nm, 0.0159 mm2, 360 MHz at 1.1 V, 22.4 TOPS/W, 1.46 TOPS/mm2 (8b). 3. Lee, VLSI 2022, 12 nm, 800 MHz, 30.3 TOPS/W, 10.4 TOPS/mm2. No fabricated sky130 MAC array with a measured clock was found.

## Binding parameter, risks, unsure
Binding for throughput: one full adder + register overhead (clk-to-q + setup + skew), ss/-40/1.60. Not the multiplier (native/d01 fast), not the tree depth.
Risks: (1) no layout: a real route may cost 10 to 30 % of t_clk or the 0.7 density; (2) 246 mm2 is one tile, 4838 flops per 64-row column: clock distribution and IR drop are not modelled (next line gives the current); such a tile may not be buildable at this clock;
(3) wire C: dense met2 (232 aF/um) and the iso value (78) span 1.34 vs 1.05 ns. Power at tt: 6017 fJ x 65536 / 1.34 ns = 294 W, 164 A at 1.8 V, 1.2 W/mm2 (native_fast; 524 W at ff/-40). A power-limited native tile would run slower; the bar has no power limit because the spec row has none.
Least sure: (a) power and leakage (liberty vs SPICE up to 2.65x and 8.4x); (b) skew and derate (ASSUMED, OpenLane defaults not verified by search); (c) the sensitivity of the pick to the single-seed sweep.

## Choices made after seeing results (order)
1. Placement and generator were improved four times (Z-order inputs, per-column x registers, tag-sorted tree, annealer) and register duplication added because the numbers were slow; each step made digital FASTER. 2. First sweep had placement noise (RNG state leaked between calls, hash-randomised order): +-10 % on t_clk, found when the same design read 1.15 and 1.31 ns; fixed and the sweep, all designs and their picks rerun.
3. **First activity run was wrong**: inputs froze after 60 clocks inside the counted window, so switching was understated (0.075 vs 0.32 toggles/clk). Fixed with a periodic stimulus and an assert comparing x-port toggles to the stimulus Hamming distance. 4. native K = 256 flat placement read 1.62 ns; 4 x 64 blocks + exact merge (1.34) was then adopted (flat: scratch derived_v1...).
5. Median of 5 placement seeds reported after (2). 6. Output units were re-pipelined because the first version was slower than the column. 7. a10 bias finding (above).
9. Selection redone and a10 demoted to 4 passes (see the correction section). 8. The a10 debias mode and the D-of-hardware runs (dcheck_views, dcheck_bias) were added last, after a10 rows existed.
Tried: 142 sweep rows x 1 seed (26 of 34 native abc-target pairs are the same netlist, so fewer distinct designs), 9 final designs x 5 seeds, three earlier sweeps (superseded) and about 15 one-off flow-debug runs whose numbers are not kept. K = 256 was tried flat once. The winner is the best of these, so it carries some selection optimism; the 5-seed median on fresh seeds is the guard.

## ASSUMED (not from the kit or a paper): see params.json `assumed`
density 0.70; derate 1.05; skew 10 % of clock insertion delay; clock tree fan-out 20/10/10; activity mix 0.69 dense / 0.31 dn; output and recombination units 0.5 toggles; a10 skew registers 0.25; liberty ff/100 leakage x SPICE ratio for 125 C; e_fetch 0 (default, weights resident); n_reuse default 1024.

## Commands (inside `nix develop`, repo root)
run_all.sh (sweeps, derive.py --full, final.py small) ; python3 aimc/study/digital/final.py params ; final.py table > results/table.md ; run_floor.py (prints each floor.py command, saved in results/floor_commands.txt) ;
dcheck.py results/native_D.json ; dcheck_views.py results/views_pow2_D.json ; dcheck_bias.py results/bias_test.json ; spicecheck.py results/spicecheck.json ; spicecheck.py flop results/spicecheck_flop.json ; xcheck.py ; derive.py (self-check) ; select_map.py (results/selection.json).
sha256 of delivered files: results/sha256.txt
