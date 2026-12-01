# Literature check of the document against c01 on sky130A (evidence agent, 2026-12-01)

Nothing here is simulated. Sources: `claims.md` (claim by claim), `sources.tsv` (URL, sha256). Arithmetic: `arith.py` -> `arith.txt` (card and `study/charge_static/params.json`, read-only).

## Verdict
**c01 stays. None of the document's three architectures survives on this kit, and none of its numbers has a source.**
- All projections (53.3, 34.2, 102.3 TOPS/mm2 and everything behind them) are cited to Works cited [5], which is the string `unknown_url`.
- Its three "novel" designs are ideas already derived on this kit and already lost on B: WaveCharge-SA is n01 (charge partial sums hopping through segments, one conversion at the end),
  SplitDomain-HySA is n04/n08 plus a second die, Harmonic-TDC-Pipe is the time-domain family of n03.
- Three of its mechanisms are already in c01: 64-row segments, a statistical output range, a signed line with no common mode.
- One thing in its bibliography could help c01, and the document does not recommend it: a 5-bit row DAC in one pass (its citation [75], measured in 28 nm). This is the orchestrator's own one-pass finding; the paper is the silicon behind it.

## 1. Claims and sources
See `claims.md`. Summary: 46 pages fetched, 36 returned content. Supported by a source I read: the N^-1/2 swing law [63], the PANNA, AACIM, Charge-CIM, RAELLA and Verma-lab headline numbers, 1.39 Mb/mm2 for a 28 nm eDRAM macro [80].
Contradicted by its own source: statistical clipping ([63] forbids analog clipping and says it adds noise); "below 1 % across PVT" (not in [75]); Flash-SAR in 1.5 to 2.5 ns (its Flash-SAR citation [131] is a 0.18 um simulation at 100 MS/s);
the Vernier TDC at 1.8 fJ/step (the title of [132] says 25 fJ per step). Presented as silicon but simulated: Charge-CIM [67]. Could not open: [5], all ResearchGate entries (8 tried, 403), Scribd [77].

## 2. Shortlist: mechanisms with measured silicon, and what they do on the card
**S1. Multi-level row DAC, one pass (could help).** Lee, Valavi, Tang, Verma, Symp. VLSI Circuits 2021, full text
(http://www.princeton.edu/~nverma/VermaLabSite/Publications/2021/LeeValaviTangVerma_VLSI2021.pdf). 28 nm, 1152 x 256, 5-bit inputs, 1-bit weights, 8-bit SAR, 0.9/0.6 V, measured.
Fig. 3: the DAC "employs CMOS transmission gates (TGs) to select and drive 16 explicit voltage levels". Fig. 5 and text: measured column transfer "INL < 1LSB", noise "0.98 LSBRMS" over 256 columns (a figure annotation reads +0.32/-0.98 LSB).
Fig. 6 table: 6144 GOPS and 5796 TOPS/W normalised to 1 bit, 0.51 mm2. Rate: 6144e9 / (2 x 1152 x 256 x 5) = 2.1 MVM per microsecond (my derivation; 4.2 if one operation per MAC), so megahertz, not gigahertz.
On sky130: c01 sends 6 bits as two 3-bit passes of 7 levels. One pass needs 31 levels. Half-LSB settling needs ln(62)/ln(14) = 1.56 times the time constants (ASSUMED exponential tail; p2-charge simulated the 7-level step, not this one). c01's row settling is 146 ps (tt), 254 ps (ss/-40/1.62), 169 ps (sf/125/1.62)
and its t_dac is set by the line reset (263, 540, 489 ps), so 1.56 x t_row still fits: t_iss unchanged, **A x 2.0** at all three corners. Area: 24/7 more DAC switches = +15,891 um2 per instance, level buffers +1,427 to +14,996 um2 (ASSUMED range), on 114,008 um2:
**B x 1.57 to 1.74**. The measured INL of 1 LSB in 256 is 0.39 % of full scale; the orchestrator's model needs 0.6 % (26.8 dB). Not shown by the paper: 31 levels, a 0.4 ns level bus, a 1.8 V kit, 64 rows.

**S2. Array capacitors reused as the SAR DAC (cannot help c01).** Yoshioka et al., arXiv 2302.06463 (VLSI 2023), full text: 65 nm, 1088 x 78, 10-bit ADC whose DAC is the compute array, 1.5 fF fringe capacitor, cell 2.3 um2, "All measurements@VDD=0.6V",
title figures 818 TOPS/W, CSNR 31 dB, SQNR 45 dB, "2x larger signal swings". Also Xie et al., ISSCC 2021 16.2, full text: 65 nm 1T1C eDRAM, in-array SAR, "2b/cycle ... 3 VREF comparisons/cycle", throughput x 1.14.
On sky130: c01 samples the line onto a 107 fF copy so that 8 converters interleave. Without the copy the line is busy for 8 bit cycles. c01's own table: n_il 1 gives 16.5 ns and 24,981 um2 bare, n_il 8 gives 2.06 ns and 63,285 um2 (ss/-40/1.62).
**A x 0.125, B x 0.32 bare, about x 0.26 inclusive.** The gain would be the DAC (225 of 1,368 um2 per converter) and at most 7 % of swing (107 fF on a 1,529 fF line).

**S3. Gain-cell weights (cannot on this kit, and below the band).** ESSERC 2026 paper 8153, abstract (https://epapers2.org/esserc2026/ESR/paper_details.php?paper_id=8153): 28 nm, 1.39 Mb/mm2, 77.1 TOPS/W, refresh hidden in the compute pipeline.
Xie et al. above use an eDRAM process. OpenGCRAM (arXiv 2507.10849, full text) supports TSMC 40 nm only and reports microsecond retention for silicon gain cells (Fig. 8b; a compiler paper, HSPICE).
On sky130: no DRAM capacitor. A 2T cell from kit FETs has a 0.83 fF node (0.64 read gate + 0.20 drain, W 0.42 um). Card leakage at 125 C, 1.62 V: nfet write device 0.09 nA (ff), 0.15 nA (sf); hvt pfet 0.73 nA (ff), 2.6 nA (fs).
Time to lose 0.3 V (ASSUMED threshold; the leak is the card's upper bound at full V_DS): 1.7 to 2.7 us (nfet, sf and ff), 0.1 to 0.3 us (hvt pfet, fs and ff). Refresh would be needed every 60 to 1,700 issue intervals (t_iss 1.63 ns at sf/125/1.62), and c01 has no read path for it.
Area: cells are 14 % of the instance; 48 -> 32 transistors per cell (ASSUMED 6T -> 2T per bit) saves 3.6 %: **B x 1.04**.

**S4. Analog results passed on without a converter (not assessable here).** PANNA, IEEE SSC-L 2025, abstract only (Stuttgart INT news page): 22 nm FD-SOI, measured, analog I/O, 6-bit weights, 290 TOPS/W, 500M inferences/s, 1 ns/layer.
Lee et al., ESSERC 2024, abstract only (Princeton page): 28 nm, 1152 x 256, "ADC sharing across either two or four binary-weighted columns", 8161 TOPS/W, 111.8 TOPS/mm2 (1-bit normalised).
On sky130: a hold capacitor of 20 fF (the document's) has sqrt(kT/C) = 524 uV at 398 K, 1.97 LSB of c01 (266 uV); 100 fF 0.88 LSB; 1 pF 0.28 LSB and 492 um2 of MIM. A unity-gain stage driving 1 pF to 0.3 % in 1.05 ns needs gm 5.5 mS,
0.55 mA at gm/ID 10, 2.0 mW differential; 1024 stages 2.0 W against 23 W for the tile. 200 uV of offset without trim needs 619 um2 per input device (A_VT 4.98 mV um). Per column of 256 rows the converters saved are 43,533 um2, the capacitors added 7,870 um2:
**B x 1.46 at most, with the stages not sized.** The stages are what made n01 lose (best B 46.4 against c01 205, ASK 13 and 15), so this bound is not a result.

## 3. Feasibility on sky130A (kit: /nix/store/53z0486rs3vp90aw7i6xf06xhjynaymv-sky130A/sky130A)
| Technology | In the kit? | File that shows it |
|---|---|---|
| Gain-cell eDRAM | no cell, no DRAM capacitor; a 2T/3T cell can be drawn from `nfet_01v8`, `pfet_01v8_hvt` | `libs.ref/` holds only `sky130_fd_pr` and `sky130_fd_sc_hd`; no match for dram or trench in 636 files of `libs.tech/{magic,klayout,netgen,ngspice}` |
| 3D hybrid bonding, 5 nm die | no | only `libs.tech/magic/bump_bond_generator/micross.tech` (flip-chip bumps); no bond layer in `sky130A.tech`; one kit |
| NOR flash (floating gate) | no. SONOS models and a layout type exist, but no cell library, no corner section, no program or erase data | `libs.tech/ngspice/sonos*/`, `sky130A.tech:44,175`; `sky130.lib.spice` has 0 lines with sonos; card `nvm.SONOS_flash` |
| RRAM | no | card `nvm.RRAM`; the only match is a comment, `libs.tech/magic/sky130A-GDS.tech:358` |
| MRAM | no | 0 matches for mtj or mram in the 636 files; card `nvm.MTJ` |
| FeFET, FeCAP | no | 0 matches for fefet, ferro, hzo |
| 10T SRAM bitcell | no foundry cell library; c01 uses logic-rule transistors | `libs.ref/` listing; `special_nfet_latch`, `special_nfet_pass`, `special_pfet_latch` models only |
| MOM capacitors | yes | `sky130_fd_pr__cap_vpp_*` (12.5 and 13.1 fF in the card), drawn fringe 0.40 fF/um2 per layer (`sky130A.tech:5324`), MIM `cap_mim_m3_1` 2.03 to 2.64 fF/um2. c01 uses the MIM |
| TDC | yes, standard cells | `sky130_fd_sc_hd`; card FO4 66 ps (tt/27/1.8), 122 ps (ss/-40/1.62) |

## 4. Verdict per idea
| Idea | Evidence | On this kit | Verdict | Who would test |
|---|---|---|---|---|
| WaveCharge-SA as written | none ([5]) | it is n01, which lost on B; its 20 fF hold is 1.97 LSB of noise per hop | cannot: contradicted by card arithmetic | nobody |
| Sum of 2 or 4 c01 segments with 1 pF holds | no silicon for this scheme; orchestrator's model 28.6 to 28.8 dB | bound B x 1.46 before the stages; 2.0 mW per stage; trim needed | not assessable from literature | topo-fable for the stage (gain error under 3 %, offset, 1 ns settling), then `c01m.py` |
| SplitDomain-HySA | none ([5]); [119] is not an MSB/LSB split | no second die, no bond; on one die it is n04/n08, which lost | cannot on this kit | nobody |
| Harmonic-TDC-Pipe | none ([5]); PANNA abstract has no VTC | 7 ticks of 2 FO4 = 0.93 ns (tt), 1.70 ns (ss cold) before integration and TDC; c01's whole word takes 2.10 and 4.13 ns; n03 lost by 10x on B | not assessable; adds two rails with a 16:1 ratio that the document itself lists as a risk | nobody |
| Embedded C-DAC (array as SAR DAC) | 65 nm silicon (S2); Charge-CIM is simulated | B x 0.26 to 0.32 | cannot help c01 | nobody |
| 2-bit flash step in the SAR | no silicon; [131] simulated, 0.18 um, 10 ns | at best 1 of 8 bit cycles: converters are 51 % of area, so -6.4 %: B x 1.07 before 3 comparators and references (ASSUMED 2 bits per cycle) | could help, inside the 10 % band | not worth an agent |
| VTC+ReLU bridges, no converter between layers | PANNA abstract | the floor checks codes and 26.1 dB at every layer | not assessable in the frozen bench | user decision first |
| Gain-cell weights | 28 nm silicon (S3) | retention 0.1 to 2.7 us at 125 C; B x 1.04 | cannot on this kit | nobody |
| RAELLA centring | slides, simulated | c01's line carries a signed sum with no common mode (`arch/c01_tall_seg.va` header) | already in c01 | nobody |
| Statistical clipping, gain ranging | [63] argues against it; [78] 1.14x with a 3.79 % accuracy drop | c01 has a +-4 sigma range and the clip row | already in c01; contradicted by its own source | nobody |
| N^-1/2 swing | [63] | the reason c01 has 64 rows | supported, already in c01 | nobody |
| 5-bit row DAC, one pass (from [75]; not a recommendation of the document) | 28 nm silicon (S1) | A x 2.0, B x 1.57 to 1.74 if 31 levels hold to 0.6 % of full scale | **could help c01** | topo-fable: level generation, bus, switch INL and settling in a deck; `c01m.py` with the measured INL. Needs a one-pass pin format in `floor.py`, which is frozen: the user's decision |

## What the document's versions would add to n01, n04/n08, n03
- n01: a voltage hold on 20 fF between 64 x 64 blocks in place of charge packets, and a 2-bit flash step. The first fails on noise, the second is worth 7 % at most.
- n04/n08: a 5 nm die for the digital part. Not available.
- n03: two parallel pulse rails weighted 16:1 and a converter-free link between two layers. No silicon cited for either.

## Not checked
- The digital baselines and company news. [79], [122], [116] were fetched and not read. [64], [65], [3], [1] were searched for specific numbers only (the 30 to 81 % ADC share was not found in [3] or [1]).
- The orchestrator's `c01m.py` results (told not to simulate): 27.2 dB for one pass and 28.6 to 28.8 dB for summed segments are quoted, not reproduced.
- Whether the level buffers scale with the number of levels (range given), and the 31-level reference generation.
- A, B and TOPS/W at the five corners: none produced. The factors above are arithmetic on c01's own parameters.

## Choices made after seeing results
- WaveCharge was first set down as a possible gain (x 1.46). After reading `arch/n01_ascpa.va` it is n01's idea, so the verdict became "cannot as written; the 1 pF variant is not assessable".
- Majority voting in the SAR (in the CR-CIM paper) was left out: the figure text was garbled in extraction.
- The 0.3 V retention threshold, the 2 FO4 tick and the 0.3 % settling target were fixed before the numbers; all three are ASSUMED.

## Least sure of
1. S1's factor of 2. It rests on p2-charge's row settling time staying below the line reset after x 1.56, and on 31 levels reaching every row within 0.6 % of full scale. The silicon is at megahertz rate and 0.9 V.
2. The rate I derived for [75] and where exactly the +0.32/-0.98 LSB annotation sits in its figures.
3. Retention: the card's leakage is taken at full V_DS with the gate off, an upper bound; a real cell could be several times better and the verdict would not change (B x 1.04).

## Commands
`bash get.sh <name> <url>` for each line of `sources.tsv` (curl, then `pdftotext -layout` or `h2t.py`); `python3 study/sota/lit/arith.py > study/sota/lit/arith.txt`; kit searches with `grep -r -l -i` over `libs.tech/{magic,klayout,netgen,ngspice}`.
Hashes: `SHA256SUMS`.
