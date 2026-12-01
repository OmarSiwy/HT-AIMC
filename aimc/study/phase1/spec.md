# Draft tile spec, phase 1 (for the orchestrator to sign; not signed, not frozen)

Machine file: `spec.toml` (parses with flow.py's `spec()`, 0 problems, 276 points before the gate's own needs). Number sources: `floor.md` (metric), `floor.py` (code),
`results/*.json` (data), `flow/kit/sky130A/card.json` (kit). CHOICE = a target I picked; what it rests on is stated. ASSUMED = carried in from a model constant.

## 1. Rows

| row (measure key) | condition | target | margin | unit | status |
|---|---|---|---|---|---|
| d_loss_6b | 6-bit activations, common floor (floor.md version 2), every corner of section 3 with the corner's parameters | <= 0.05 | 20 % (pass at <= 0.04) | nat | CHOICE, see below |
| clip_6b | same runs, codes at the limits | <= 0.02 | 20 % | fraction | kept from tb_ml_layer.va (2 %), applies to the output codes |
| tops_vs_digital | 256 x 256 MVM, 2KN/(passes x t_iss), tile and d01 both on the same kit card | >= 1.0 | 10 % (must beat the digital tile by the band of PLAN) | ratio | CHOICE (the digital bar is PLAN's "bar to clear") |
| tops_256 (ranking, not gated) | 2 x 65536 / t_vec with t_vec = passes x max over starts of t_iss | report | band 10 % (lexicographic order in PLAN) | TOPS | definition in floor.md; the t_iss is the tile's own event code, never the 50 ps grid |
| tops_mm2 (ranking, not gated) | TOPS / area of (256/NR) x 64 tile instances | report | band 10 % | TOPS/mm2 | area model is sim/scale.py's constants, replaced by the card and the cell spike in phase 2; cells not computed here |
| tops_w (ranking, not gated) | 2 x 65536 / (passes x instances x mean e_op + 5 fJ per digital shift-add) | report | band 10 % | TOPS/W | 5 fJ is ASSUMED: the models' own e_sa |

Ranking order (PLAN): throughput (10 % band), then TOPS/mm2, then TOPS/W, among tiles that pass d_loss_6b and clip_6b. A tile that fails either row is not ranked.

Margin note: the 20 % in the gate means slack >= 0.01 nat, so the gate wants D <= 0.04 while floor.py's verdict uses D <= 0.05 (no margin). The gap decides four
views (section 4); the orchestrator must pick which one is the row.

## 2. Thresholds and what they rest on
- D = 0.05 nat: CHOICE. Rests on results/bits_summary.json (6 training seeds x 3 noise seeds per width, exact-arithmetic networks): 8 bit to 6 bit costs 0.0288 (sd over training
  seeds 0.0015, all 6 seeds positive), the c01 closed-form analog model costs 0.0266 at 6 bit. 0.05 is about twice the first. It was chosen before the full view run, from the bits experiment only (see floor.md, which also discloses three early debug runs of views that existed when it was set). Equivalent SNR: pooled layer SNR of about 28 dB (all points with D <= 0.05 are at >= 28.1 dB, none above 28.1 fails; none of the points above 26 dB but below 28 passes: 10 of 34 points at
  SNR >= 26 dB fail D). So the existing 26 dB figure is too loose for this floor, by about 2 dB.
- clip 2 %: kept as in tb_ml_layer.va. It is checked on 8-bit output codes, one count per output and pass. On this data it is not decisive at 6 bits: the only views near 2 % (a02 1.95, a05 2.08, a09 2.06, a04 2.04 %, all in the 'split' mapping where
  the 4-rms range rule meets heavy-tailed pos/neg halves) all fail D as well. The row is kept because a view's clip can matter at other widths.
- Every margin is 20 % unless marked (PLAN's default), except the throughput band of 10 %.

## 3. Corners
Sections tt ff ss sf fs and tt_mm ss_mm ff_mm (all compared in flow/compared.json, so `gate` may select them) x {-40, 27, 125} C x VDD {1.62, 1.8, 1.95, 1.98} V, seeds 1..6 on the _mm sections.
- sf in this kit is FAST nmos / SLOW pmos. Carried in from the brief. Confirmed on the card tables (flow.py lut, L 0.5 um, gm/ID 15, 27 C): nfet j_d tt 2.576, sf 3.066, fs 2.101 A/m;
  pfet tt 0.441, sf 0.414, fs 0.445 A/m. (fs is the opposite: slow N, fast P.)
- The +10 % supply row: the models are valid to 1.95 V only (flow/kit/sky130A/card.json supply.model_valid_to: device-details.rst; the card warns that 1.98 is extrapolated by 0.03 V).
  Proposal: keep both 1.95 V (inside validity) and 1.98 V (the plan's +10 %, extrapolated by 0.03 V) as separate vdd points in the corner set, both must pass, and the report carries the word
  "extrapolated" for the 1.98 V numbers. 1.95 V alone would silently change the requirement, so it is NOT proposed as a substitute. Alternative (a decision for the human): the plan's +10 % becomes 1.95 V.
- These rows need the tile's parameters at each corner. Those come from phase 2 (kit card -> parameters); floor.py accepts them as an override dict. Until then only tt 27 C 1.8 V exists, and the tables in this directory are at that point.

## 4. The views against the row at 6 bits (information, not a ranking; floor.md mapping version 2)
Source: `results/final_table.md` (192 sequences, 4 (token draw, tile seed) pairs; mean, 1 s.e., verdict at the one-sided 95 % t rule below). The 48-sequence values in `results/table.json`/`summary.py` are superseded near the thresholds
(floor.md amendment 3). c03_log_ramp is not measured (log pins; floor.md).

| bar | PASS | UNRESOLVED | FAIL |
|---|---|---|---|
| 0.05 (floor.py verdict) | d01, a10, a07, n04, n08, n01, n07 (D 0.003 to 0.022), a08, a03, a01, n03, c01 (0.034 to 0.044) | n05, n02, c04, n06 | a05, a02, a06, a09, a04 |
| 0.04 (gate, the 20 % margin) | d01, a10, a07, n04, n08, n01, n07 | a08, a03, a01, n03, n05, n02, c01 | c04, n06, a05, a02, a06, a09, a04 |

Verdict rule: one-sided 95 % t interval with 4 draws (t(3) = 2.353) on the mean over 4 pairs (token seed 11..14, tile seed 1..4) at 192 sequences. The `verdict` field inside results/final/*.json was written with 2 s.e. (not a 95 % rule for 4 draws) and differs for one view (n05); the table and this list use 2.353.
4 draws is few: no verdict here is worth more than "95 % one-sided, if D is normal over draws". Seven views are clear of both bars (the digital ones, a07, n04, n08, n01, n07).

These verdicts are at shipped parameters, one network (training seed 1), tt 27 C 1.8 V behavioural. The spec decides whether the bar is 0.05 or 0.04 before any ranking.
Throughput of the passing views (t_vec, this definition, shipped timing constants which are NOT from the card, section 6): d01 131, a10 65.5, n08 56, c01 65.5, n01 33, n03 29.7, a01 9.4 TOPS at 256 x 256; the analog ones that clear 0.05 are below or at the digital d01 figure (131 TOPS at 6 bit because d01's 4-bit multiplier takes 2 passes for a 6-bit word; a digital tile designed for 6-bit words is not modelled).

## 5. Interface for phase 2: see floor.md "Interface". One function (`floor.measure`), one CLI (`floor.py eval`), runtimes there.
## 6. What the rows cannot see (phase 2 must bound): the parameters that change t_iss or energy without changing accuracy in the model (floor.md finding 5; results/sens_table.md lists them per view). nbit is guarded; t_bit, t_hop, tau_bl, t_conv, n_il, t_cco, t_pwm and the interleaving count are not.
