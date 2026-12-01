# The accuracy floor: one definition for every view

VERSION 1. First saved 2026-12-01 03:22 EST (`date` run right after the write printed 03:22:32). An earlier save of this line said 03:31: that time
was typed, not read, and was wrong. Corrected in the next command, with two other slips (calibration vectors, 'split' pass counts). No threshold changed.
Written before the views were measured through it for ranking, but after the debug runs listed next. Code: floor.py (metric), engine.py (execution), controls.py (controls), net.py (networks).

## Before this file existed (disclosed)
While debugging the pipeline I ran three views (a05, n07, d01) through an unfinished version of it, at b = 6, network seed 1, 16 sequences:
a05 (typical: pooled layer SNR 8 dB, loss 4.66, against exact 1.88) and n07 (22.5 dB, loss 2.06, with an unphysical rule that shrank
ADC noise together with the output range; after I replaced that rule with "noise in product units never falls below the shipped value"
it read 15.9 dB, loss 2.63). d01 was run once at b = 6 (40 dB). The threshold below was set from the bit experiment
(bits_summary.json, no views) and not from those numbers. I saw them first, though, so the reader should weigh that.

## Definitions
- Signal: the exact integer product y = sum_i x_i w_ij of one matrix product, with the SAME codes (activations b-bit sign-magnitude, weights 4-bit
  sign-magnitude, per-vector / per-column scales of sim/ml_model.py). Error: tile output minus that exact product. Reference: exact integer arithmetic on
  the same codes. End-to-end loss is reported separately against that reference run at the same b (and against the float network).
- A tile is a black box with its own code: the view's event code (compiled from the .va; engine.py shows it equal to vamini on all 22 views).
  The network's weight matrices (about 113 k weights, 13 matrices, K = 64 to 256, N = 64 to 256) are cut into tile instances of the
  view's native size (NR rows x 4 columns). Every instance has its own mismatch seed. Outputs are 8-bit codes (clipped to -128..127), added digitally across blocks of rows.
- Output range: per tile instance and per pass, YLSB = max(4 rms(exact partial sum) / 128, 0.05), set on a separate calibration set
  (training text, 128 vectors), i.e. the "+-4 sigma" rule c01's data file uses. The two views whose code needs YLSB = 4 (n04_hybrid_msb, n08_casp:
  `code = yd/4 + ca`) keep YLSB = 4 in every pass.
- "Never free": a view that gets a finer output LSB than it was designed with keeps its ADC noise and offset in absolute terms
  (product units): the LSB-unit noise parameters are scaled by max(1, YLSB_ship / YLSB) before the run (LSB_PARAMS in floor.py), with
  YLSB_ship = 4 sqrt(NR/16). Bit-serial views (ADC LSB = one product unit) and c01, c03, c04 (volts) need no rule. c04 uses lsb_b = YLSB (c01's convention).
- Bit widths: activation codes of b bits (b = 4, 5, 6, 8), sign-magnitude values |x| <= 2^(b-1)-1.
  Format A pins take unsigned 4-bit words. A wider or signed word is mapped by the caller:
    'off'    offset-binary x + 2^(b-1)-1 split into 4-bit digits: ceil(b/4) passes (b = 4: 1, b = 5..8: 2), the offset is removed digitally (exact).
    'split'  positive and negative part in separate passes, 4-bit digits: 2 ceil((b-1)/4) passes (b = 4: 2, 5: 2, 6: 4, 8: 4).
  Format Q pins take sign-magnitude, 3 magnitude bits each: ceil((b-1)/3) passes (4: 1, 5: 2, 6: 2, 8: 3). A view is measured with BOTH mappings (A) and the
  one that passes with the smaller t_vec is used; both are kept in the results. Every extra pass costs a full tile operation (time, energy, conversions) and
  digital recombination; nothing is free. (Exact pass counts are in digits() of floor.py; the cost uses n_pass().)
- Cost: t_vec = passes x max over starts of t_iss (the tile waits for its slowest instance; the maximum includes a conditional retry, n06),
  TOPS = 2 K N / t_vec on the 256 x 256 MVM, built from (256/NR) x 64 tile instances; energy = instances x passes x mean e_op + 5 fJ per output per
  digital shift-add or row-block add (ASSUMED, the views' own e_sa). Area: not modelled here (phase 2 uses scale.py; the tile instances counted are (256/NR)*64).
- Networks: 6 training seeds (net.py, corpus_source.json); the floor uses seed 1's network, 48 validation sequences, tile seeds 1 and 2, unless said otherwise.

## Thresholds (version 1)
- **D = loss(tile in the loop) - loss(exact arithmetic, same codes) <= 0.05 nat at b = 6.** Rests on (bits_summary.json, 6 training seeds, 18 noise runs per width,
  closed-form c01 noise, not the tiles): the 6-vs-8-bit gap is 0.028 +- 0.002, and the c01 closed-form tile costs 0.027 above exact arithmetic at 6 bits. 0.05 is about twice that gap
  (CHOICE). A view above it has lost more to its analog errors than 6-bit activations already gave up to 8-bit.
- Clipping <= 2 % of output codes at +-128 / 127 (the tb_ml_layer.va rule), checked with the same runs.
- Layer SNR >= 26 dB is REPORTED but not used as pass/fail: controls show a 26 dB layer SNR costs +0.11 (noise) to +0.16 (gain) nat at b = 4
  (8 sequences, one seed), so 26 dB is not a substitute for the loss. Whether SNR predicts D across views and knobs is in "Findings" below (to be filled after the run, before
  any threshold change).

## What cannot be measured (by rule, not by result)
- c03_log_ramp: its pins take log codes, so it cannot compute the exact-codes reference; it has its own end-to-end loss against its own log-coded exact
  arithmetic and is not ranked on this table. (Reason to exclude: format, not quality.)
- Time-constant-free tricks: none. Nothing else is excluded a priori.
- Any view whose t_iss has no native dependence (all): measured at shipped parameters unless overridden. A view whose native NR is not divisible
  by the requested slicing is measured at its own NR.

---
# VERSION 2 (amendment, written after the version 1 view results at 6 bits were seen; both versions kept)

What changed: the digit assignment of multi-pass words only. Version 1 is selected with `FLOOR_MAP=1` and its results are kept in results/views_v1/.
Thresholds (D <= 0.05 at b = 6, clip <= 2 %) are NOT changed. Version 2 is the default of floor.py.

Why. Version 1 ran the views at 6 bits and found a02, a04, a05 (three architectures) at nearly the same SNR (7.2 to 7.4 dB, d_loss about +2.87)
and most others at 12 to 16 dB. Equal numbers from three different architectures need an explanation. A likely one, read off the code and NOT tested by itself:
the multi-pass word used a 4-bit pin range for a digit that fills only 1/5 (offset hi digit, values 0..3 of 15) or 1/16 (split hi digit, 0..1) of it, so the signal
of that pass is far below the fixed absolute noise of the converters, and that error is multiplied by 16 when the digits are recombined. The three views have the same
converter parameters (sigma_os 0.2, sigma_adc 0.25 LSB), so they would share the error. The version 1 error is then a property of my digit choice and not of the views.
Version 2: every pass's digit is scaled by the largest integer that keeps it inside the pin code range (A: 15, Q: 7), and the pass weight is divided by it.
The recombined integer product is unchanged (exact check run: floor.py digits, all widths). Cost: the pass uses higher pin codes; the view's own e_op is computed from the
pins, so the extra drive energy of the scaled digit is in the numbers.
What I know that makes this weaker than a change made blind: I saw the v1 per-view numbers (including which views failed) before making it, it moves every
multi-pass view's accuracy upward, and the rule was chosen by its physics, not from a list of which views it helps. A reader who does not accept it has version 1.
Not a threshold change; the comparison between versions is in results/views_v1 against results/views.

Also seen before this amendment: a run of a01 (default settings: 4, 6, 8 bit, two tile seeds, both mappings) that was started by mistake from a malformed job list was stopped by
me (its output was not captured and I did not look at it; results/logs/DISCARDED_*), and the 26 dB / 34 dB relation in the controls (known by then).

Tested after the paragraph above was written (diag_tie.py, results/diag_tie_*.json; a02 and a05, 16 sequences, one tile seed): with only the converter
parameters active (sigma_os, sigma_adc) version 1 reads 7.3 to 7.5 dB, the same as with everything active (7.1 to 7.3); with the converter neutral it reads
24.7 to 35.8 dB. So the tie is the shared converter. Under version 2 the same two views read 18.0 and 20.1 dB (offset) and 26.4 and 27.5 dB (split).
That the gain from version 1 to 2 is as large as predicted supports the digit explanation; a04 was not run in this test. c01 and c04 near-tie because
floor.md version 1 already sets c04's low-rank delta to zero, so its border is not exercised: their base arrays and mapping are the same.

---
# Findings (after the runs; nothing above was edited after this point except where the diff says so)

1. Bits (deliverable 3). Training seeds 1..6, the exact-arithmetic network, 512 validation sequences: loss above float at b = 4, 5, 6, 8 is
   +0.713, +0.345, +0.247, +0.218 (sd over training seeds 0.017 to 0.026). Adding the c01 closed-form analog model (3 noise seeds each) gives
   +0.730, +0.370, +0.273, +0.245. The 8-to-6-bit step costs 0.0288 exact and 0.0279 analog (paired over training seeds: sd 0.0015 and 0.0024, positive in all 6); the 6-to-5 step
   costs 0.098, 6-to-4 costs 0.467. The paired 6-versus-8 gap exceeds the spread by more than ten times, so the gap is real. The step is small in absolute terms (about a tenth of the 6-bit loss over float).
   Verdict: the 6-bit choice is NOT overturned (8 bit is better by 0.028 nat, 5 bit and 4 bit are worse by 0.098 and 0.467). The numbers are near the plan's (+0.287 / +0.262 there, +0.273 / +0.245 here, b = 6 / 8, same closed-form model on a different corpus and different seeds). NOT varied: the network (2 layers, d 64),
   the corpus and the validation split, the 4-bit weights, the mismatch of a real tile (the noise seeds of this experiment only redraw dynamic noise; the closed-form model has no per-instance static mismatch). Weights in all runs come from the training-seed networks.
2. Layer SNR against exact codes predicts loss. Over 64 points (21 views, both mappings, knob variants of c01, n07, a05; b = 6) the Spearman rank correlation of pooled SNR with
   minus D is 0.994 (0.984 for the min-layer SNR, 0.988 for the median). Restricted: one point per view (21 views, the chosen mapping) 0.96; within 24 to 31 dB, where the decision lies, 0.90 (17 unmodified points, views only) and 0.95 (30 points with knobs). Every point at pooled SNR >= 28.1 dB has D <= 0.05 (3-seed means), and no point between 26 and 28 dB does: 10 of the 34 points at or above
   26 dB fail the D floor. Consequence for the "26 dB" figure in tb_ml_layer.va: it is too low for this floor by about 2 dB. It is still a useful check for the
   tb and is NOT changed here; proposal: keep it as a quick check and use D <= 0.05 (equivalently pooled SNR >= 28 dB, at 6 bits, this network and mapping) as the criterion.
   Exception seen: D at fixed SNR depends slightly on what the error looks like (fake-noise control: SNR 30.0 at b = 4 gives d +0.077, at b = 6 the views at 30 dB give +0.029 to +0.041), so SNR is a predictor, not the definition. Do not swap the two silently.
3. What the floor can measure: 21 of 22 views. Not c03 (log pins; see the first version of this file). n04_hybrid_msb and n08_casp are measured at their hard-coded
   YLSB = 4 (code = yd/4 + ca) and cannot use the range gear: ideal builds of both FAIL under mapping version 1 (d +0.64, +0.57), because the output step is too coarse
   for these partial sums; under version 2 their TYPICAL builds read d +0.018 and +0.025 (their ideal builds were not rerun under version 2). Any evaluation at another NR or range needs their YLSB to be addressed first.
4. Three "same result from different views" reports, explained: (a) every A view's IDEAL build gives the same numbers at a given mapping (exact arithmetic up to the 8-bit output rounding; the t_iss and energy columns differ, so it is not a shared code path); (b) a10 and the ideal views: a10's typical build IS ideal (digital);
   (c) a02/a04/a05 near-tie in version 1: shared converter noise (tested, diag_tie.py). The ideal builds all pass at 6 bit except n04 and n08 in version 1.
5. Decoupled parameters (what the floor CANNOT see). In most views the timing parameters change t_iss and energy without changing any code: t_bit, nbit, n_il, t_hop, t_conv, tau_bl, depending on the view (results/sens_table.md lists them per view). nbit: lowering it below the shipped value is accepted by most views with identical codes, so a search would
   take it for free; floor.py now checks this (nbit_guard): an override that lowers nbit but leaves every code unchanged on random pins is reported as GUARD and the point does not pass. The guard cannot help
   for t_bit, t_hop, tau_bl, n_il, t_dac: the models charge no accuracy for them, so the phase 2 derive.py must bound every one of them from the kit card before an optimiser touches them. The ranking row is only meaningful with
   those bounds. n06 is not caught (nbit enters its code only through the position of random bit errors, so its codes change): an nbit override below 8 on n06 is still accepted. a07 and n03 have no nbit. The guard may also flag n04/n08 wrongly (random pins do not reach their clip); that fails closed (the point does not count).
6. VerA at the new operating points: five runs, codes identical to the C engine and (by construction) to the transpiled view. n07 (NR 16, trained q0 weights, YLSB 2.27, noise rescaled), c01 (same, YLSB 1.66), a08, a01 (same stimulus, ours), and c01 with the hash weights (c01h): 36 of 36 codes each, 5 of 5 cases. This checks one pass of one tile instance (9 vectors); the block assembly, the mapping arithmetic and the 6-bit recombination are
   Python (checked exactly in digits(), not on VerA). n04/n08 (fixed YLSB) were not run on VerA. VerA results files: results/vera/. These took 407 to 1228 s each (c01 with trained weights is slow: its 16 nested ?: compile for 20 minutes).
7. Range check hole, fixed during this work: the C engine did not enforce the views' `from` ranges or the divisibility of n_st, n_grp by NR; overrides that vamini would refuse (n_avg 0) ran silently and made a tile that converts nothing. engine.Tile.check now raises.
   One sweep over c01, c04, n01, n08 (and n05's n_grp) had used such values; those JSON files are in results/sens_discarded_invalid_steps/ with a README, and the sweep was rerun.
8. Discarded or superseded: results/logs/DISCARDED_* (malformed job file), results/controls_prelim.json and results/controls_map1.json (earlier controls), results/views (version 1 of the mapping, kept; also copied to results/v1).

## Interface for phase 2 (deliverable 6)
Python: `from floor import measure; r = measure(view, params, bits=(4, 6, 8), seeds=(1, 2), nseq=48)`; `r['bits'][6]['best']` holds
`{pass, d_loss, d_loss_seeds, snr_pool, snr_min, clip, passes, enc, t_iss, e_op, t_vec, tops, fj_per_mac, tops_w, e_vec}`; `r['bits'][b]['mappings']` lists every mapping tried; `r['guard']` is a refusal reason or null.
  Command line: `cd aimc/experiments/accuracy_floor && python3 floor.py eval VIEW --bits 4,6,8 --params sigma_cmp=150e-6,t_bit=300e-12 --seeds 1,2 --json OUT.json` (inside `nix develop`).
Override values must be inside the view's `from` range (raises otherwise). `tops`: 256 x 256, t_vec = passes x max over starts of t_iss; `e_vec`: instances x passes x e_op + 5 fJ per digital shift-add; area is not included (tile instances = (256/NR) x 64, NR from native_nr).
Runtime, one width, 3 seeds, 48 sequences, one core: d01 4 s, c01 13 s, a01 106 s, a05 148 s, a03 about 900 s (per seed count, both mappings). Processes are single threaded; run several views in parallel with jobs.sh (bash job lines). Set OMP_NUM_THREADS=1.
`floor.py` takes no corner: pass the corner's parameters in `params`. A 4-, 6- and 8-bit result on the same view costs the mapping passes of each width.

---
# AMENDMENT 3: error bars on D (written after the first results; the thresholds are unchanged)

sampling.py (results/sampling.json) measures the part of D that is the validation-token draw, on its own: D at 48 sequences moves with sd 0.0034 (d01), 0.0052 (a10), 0.0043 (n01, split), 0.0091 (c01) at 6 bits,
and 0.022 at 4 bits; at 192 sequences the d01 sd is 0.0020 (6 bit) and 0.0086 (4 bit). My earlier standard errors over tile seeds only (results/more) did not include this, and are too small.
Consequence, two parts: (a) verdicts near the threshold are reported from results/final (192 sequences, 4 draws, each draw with its own token seed and tile seed; s.e. = sd/2), as
PASS if mean + t * s.e. <= 0.05, FAIL if mean - t * s.e. > 0.05, else UNRESOLVED, with t = 2.353 (one-sided 95 %, 3 degrees of freedom; changed from 2 after the runs because 2 s.e. on 4 draws is not a 95 % rule, recorded in final_table.py and spec.md; it changes one verdict, n05, PASS to UNRESOLVED; the raw JSON field `verdict` keeps the 2 s.e. value). They are in results/final_table.md; the 48-sequence numbers in table.json and spec.md's section 4 are kept but are
not resolved near 0.05. (b) every 4- and 8-bit D in table48.json (48 sequences, 2 tile seeds) is a single token draw and is indicative only; at 4 bits its sampling sd is 0.02, so
the 4-bit numbers cannot separate most views from one another.
The rank-correlation result above (Spearman 0.994) is robust to this; the precise "28.1 dB" boundary is not: D carries about 0.004 to 0.009 of sampling sd per point, so read it as 28 dB +- about 1 dB.

# AMENDMENT 4: the verdict multiplier was chosen after the values were seen (disclosure)
Three multipliers of the s.e. were considered: 2 (first rule, in finalcheck.py), 2.353 (one-sided 95 % t, 3 d.o.f., adopted) and 3.182 (two-sided 95 %). I had the 21 means and s.e. in front of me and had
worked out which views each one moves before adopting 2.353. The sentence in amendment 3 that gives only the correctness reason is incomplete. results/verdict_rules.txt lists the verdicts under all three for both bars, so the
reader can take the stricter one. The thresholds (0.05; clip 2 %) did not move in any version. History of choices made after results: mapping v1 to v2; 48 to 192 sequences with 4 draws; 2 to 2.353; the nbit guard; the range check.

# AMENDMENT 5 (orchestrator, G0a, 2026-12-01; thresholds unchanged)
- `temp` added to evaluate, measure and the command line (K, default 300.15). At the default the 6-bit verdict files of d01, c01, n01 are byte-identical
  before and after. Effect: c01 at 125 C reads D 0.051 (one tile seed, 48 sequences), at 27 C 0.041. Supply is set with the view's own `vdd_nom` parameter. Corner rows need both.
- All 21 final verdicts were rerun from a clean rebuild (no cached object files): 21 of 21 files byte-identical. d01 was also computed with a separate
  program that imports neither floor.py nor engine.py: same D on all four draws (mean 0.0034334).
- Known and left: the dynamic noise stream restarts at each 64-sequence batch, and tile seeds are arithmetic progressions. Tested with hashed seeds and fresh noise
  per batch, 12 draws: c01 0.0436 -> 0.0414 (sd 0.0047 both), n01 0.0188 -> 0.0205 (sd 0.0044 both), d01 unchanged (noise-free). Shifts of opposite sign, about 1 to 1.5 s.e.
  of the difference. No effect resolved, so the seeding was not changed.
- Strict per-layer SNR row added to spec.toml (PLAN's 26 dB, every layer). At shipped values it also fails c01, c04 and n06 (24.2 to 24.3 dB).
