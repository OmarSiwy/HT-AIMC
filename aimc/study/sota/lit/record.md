# Literature check of the document, for sky130A and ASAP7 (evidence agent, 2026-12-01, second issue)

Architecture level only; no circuit topologies. Nothing here is simulated.
Sources: `claims.md` (claim by claim), `sources.tsv` (URL, sha256). Arithmetic: `arith.py` -> `arith.txt` (sky130 card, c01 `params.json`), `arith7.py` -> `arith7.txt` (`study/asap7/card7.json`).
ASAP7 documents read: `~/pdks/asap7_pdk_r1p7/docs/asap7_drm_201207a.pdf` (DRM) and `mej_paper_asap7.pdf` (the ASAP7 paper), both as text.

## Verdict
**No architecture in the document is supported, on either kit. On sky130 c01 stays. For ASAP7 the literature does not show that an analog tile beats digital, and the document adds nothing to settle it.**
- Every projected number of the three designs is cited to Works cited [5], the string `unknown_url`.
- WaveCharge-SA is n01's idea, the planar part of SplitDomain-HySA is n04/n08, Harmonic-TDC-Pipe is n03's family. Three of its mechanisms are already in c01 (64-row segments, statistical range, signed line).
- One idea with silicon behind it helps on both kits and is not a recommendation of the document: multi-bit input in one pass (28 nm, and 22 nm FinFET).
- The digital bar moves with the kit (section 4). Measured digital macros: 16.3 TOPS/mm2 at 22 nm, 41.6 at 12 nm, 221 at 5 nm (4b x 4b where stated). Measured charge-domain silicon at FinFET nodes: 4.0 TOPS/mm2 at 22 nm (8b x 8b), 3 TOPS for a 16-core chip at 16 nm.
  I found no analog silicon at 16 nm or below with a higher TOPS/mm2 than a digital macro of its node. Published macros are not built for c01's 1 ns issue interval, so this is absence of evidence, not a result against c01 on ASAP7.

## 1. Claims and sources
See `claims.md`. 49 pages fetched, 39 returned content; 18 title lookups through OpenAlex. Contradicted by its own sources: statistical clipping ([63]), the Flash-SAR speed ([131]), the TDC energy ([132]: 24.8 fJ per step measured, the document says 1.8 to 3.5),
the C-2C figures ([81]: 32.2 TOPS/W and 4.0 TOPS/mm2 at 8 bit), the 3 nm digital figure ([11]: 55.0 TOPS/mm2 at INT12 x INT12, not INT8). Presented as silicon but simulated: Charge-CIM [67]. Could not open: [5], six entries reachable only through ResearchGate ([42], [57], [105], [115], [133], [135]), Scribd [77].

## 2. Shortlist: mechanisms with measured silicon, on both cards
**S1. Multi-bit input in one pass (could help on both kits).**
- Silicon, 22 nm FinFET: Wang et al., JSSC 2023, doi 10.1109/JSSC.2022.3232601, abstract. Intel 22FFL, C-2C charge domain: "2k multiply-accumulate (MAC) operations in one clock cycle ... 8-bit precision in both input activation and weight", error below 0.5 %, "less than 1% over PVT", 32.2 TOPS/W, 4.0 TOPS/mm2.
- Silicon, 28 nm: Lee, Valavi, Tang, Verma, Symp. VLSI Circuits 2021, full text. 1152 x 256, 5-bit inputs through 16 explicit levels, measured column "INL < 1LSB" of 8 bits (0.39 % of full scale), megahertz rate (my derivation from its table).
- sky130: c01 sends 6 bits as two passes of 7 levels. One pass needs 31. Row settling x 1.56 (ASSUMED exponential tail) stays below the line reset at three corners, so t_iss is unchanged: **A x 2.0, B x 1.57 to 1.74** (switches +15,891 um2, buffers +1,427 to +14,996 um2 ASSUMED range, on 114,008 um2).
- ASAP7: the factor of 2 in passes does not depend on the node. 31 levels inside 0.7 V are 22.6 mV apart; 0.6 % of full scale is 4.2 mV (3.8 mV at 0.63 V). The kit has no resistor layer and no mismatch model, so level accuracy cannot be checked in it.

**S2. Array capacitors reused as the converter's DAC (cannot help c01 on sky130; open on ASAP7).**
- Silicon, 65 nm only: Yoshioka et al., arXiv 2302.06463, full text (1088 x 78, 10-bit, measured at 0.6 V, "2x larger signal swings"); PICO-RAM, JSSC 2024, doi 10.1109/JSSC.2024.3422826, abstract ("reuse one set of local capacitors inside the array", -40 to 105 C, 0.65 to 1.2 V). None found at 16 nm or below; Charge-CIM (28 nm) is simulated.
- sky130: c01's own table gives 16.5 ns without the sampled copy against 2.06 ns with 8 interleaved converters: **A x 0.125, B x 0.26 to 0.32**.
- ASAP7: by c01's bit-cycle recipe (decision 10.4 latch time constants, ASSUMED to carry over, plus 7 FO4) an 8-bit conversion takes 0.62 ns (TT/27/0.7), 1.08 ns (SS/-40/0.63), 0.53 ns (FF/125/0.77). Reuse costs nothing only if the tile issues no faster than that. The card has no wire or capacitor data, so the issue interval of a charge tile on ASAP7 is not known.

**S3. Gain-cell weights (cannot on sky130; possible in ASAP7, benefit unknown).**
- Silicon, 16 nm: ISSCC 2024 34.2, doi 10.1109/ISSCC49657.2024.10454447, abstract. A digital macro "with 4T GCs", 96 kb, two-port so that update and compute run together, 8b x 8b with 128 accumulations, 163.3 TOPS/W. Silicon, 28 nm: ESSERC 2026 paper 8153, abstract, 1.39 Mb/mm2, 77.1 TOPS/W.
- sky130: retention 0.1 to 2.7 us at 125 C from card leakage, storage is 3.6 % of the instance: **B x 1.04**.
- ASAP7: the kit has low-leakage devices for it (`nmos_sram`, `pmos_sram`; ASAP7 paper Table 3: 0.001 nA per fin at 25 C against 0.019 for RVT). Card leakage of the RVT n device at 125 C is 0.53 to 1.34 nA per fin. Time to lose 0.1 V per 0.1 fF of node (both ASSUMED): 7.5 to 19 ns with RVT, 0.14 to 0.36 us with the SRAM device (ASSUMED 19 times lower, the 25 C ratio).
  The silicon uses 4 transistors per cell, not 2. What share of an ASAP7 tile is storage is not known, so no factor.

**S4. Analog results passed on without a converter (not assessable).**
- Silicon: PANNA, IEEE SSC-L 2025, abstract, 22 nm FD-SOI, analog I/O, 6-bit weights, 1 ns/layer, 290 TOPS/W. Lee et al., ESSERC 2024, abstract, 28 nm, "ADC sharing across either two or four binary-weighted columns". Nothing at 16 nm or below.
- sky130: a 20 fF hold is 524 uV at 398 K, 1.97 LSB of c01; 1 pF is 0.28 LSB and 492 um2. Bound B x 1.46 with the stages not sized; the stages are what made n01 lose.
- ASAP7: the same capacitors against a signal that shrinks with the supply. With c01's level fractions the LSB is 103 uV at 0.63 V, so 20 fF is 5.08 LSB and 1 pF is 0.72 LSB; the capacitance for equal noise grows 6.6 times. The kit has no MIM layer.
  Converters shrink with the node (14 nm, measured: 8 bit, 10 GS/s, 2,850 um2, 37.2 dB SNDR, doi 10.1109/ISSCC42614.2022.9731625); hold capacitors do not. The trade that the idea rests on gets worse.

**Time domain, for the record.** Silicon: ISSCC 2022 11.8, doi 10.1109/ISSCC42614.2022.9731681, abstract: 28 nm, 1 Mb, 8b x 8b with 64 accumulations, 6.6 ns, 1241.2 GOPS, 37.01 TOPS/W. The 14 nm converter above.
On the ASAP7 card a 2-FO4 tick (ASSUMED 2) is 14 to 23 ps: 7 ticks 0.10 to 0.16 ns, 15 ticks 0.22 to 0.34 ns. FO4 is 8.2 times shorter than on sky130. The error that decides a delay chain is mismatch, and the kit has no statistical model.

## 3. Feasibility
**sky130A** (kit `/nix/store/53z0486rs3vp90aw7i6xf06xhjynaymv-sky130A/sky130A`)
| Technology | In the kit? | File that shows it |
|---|---|---|
| Gain-cell eDRAM | no cell, no DRAM capacitor; drawable from `nfet_01v8`, `pfet_01v8_hvt` | `libs.ref/` holds only `sky130_fd_pr`, `sky130_fd_sc_hd`; no dram or trench in 636 files of `libs.tech/{magic,klayout,netgen,ngspice}` |
| NOR flash | no. SONOS models and a layout type, but no cell library, no corner section, no program or erase data | `libs.tech/ngspice/sonos*/`, `sky130A.tech:44,175`; `sky130.lib.spice` has 0 lines with sonos; card `nvm.SONOS_flash` |
| RRAM, MRAM, FeFET | no | card `nvm.RRAM`, `nvm.MTJ`; 0 matches for mtj, mram, fefet, ferro, hzo; one comment in `sky130A-GDS.tech:358` |
| SRAM bitcell | no foundry cell library | `libs.ref/` listing; `special_nfet_latch`, `special_nfet_pass`, `special_pfet_latch` models only |
| MOM, MIM | yes | `sky130_fd_pr__cap_vpp_*` (12.5 and 13.1 fF in the card), fringe 0.40 fF/um2 per layer (`sky130A.tech:5324`), MIM 2.03 to 2.64 fF/um2 |
| TDC | yes, standard cells | `sky130_fd_sc_hd`; FO4 66 ps (tt/27/1.8), 122 ps (ss/-40/1.62) |

**ASAP7 r1p7** (kit `~/pdks/asap7_pdk_r1p7`). The DRM's layer tables are the whole kit: front end WELL, FIN, GATE, GCUT, ACTIVE, SDT, NSELECT, PSELECT, SLVT, LVT, SRAMVT (Table 2.1.1, p. 11);
LIG, LISD, V0 (2.2.1, p. 12); M1 to M9, V1 to V9, Pad (2.3.1, p. 12); markers DUMMY, SRAMDRC, BOUNDARY (2.4.1, p. 13).
| Technology | In the kit? | Document that shows it |
|---|---|---|
| SRAM bitcell | its own example 6T cells only (111, 112, 123), drawn under the SRAMDRC marker with SRAM-threshold devices; no cell library on disk | ASAP7 paper section 5.2: "A SRAM DRC layer enables the SRAM design rules and is assumed usable only in repeated memory cells"; models `nmos_sram`, `pmos_sram` in `models/hspice/7nm_TT.pm` |
| Gain cell | drawable from kit FETs; no cell | same devices; paper Tables 3 and 4 |
| NVM (flash, RRAM, MRAM, PCM, FeFET) | no | no such layer in DRM Tables 2.1.1 to 2.4.1; 0 matches for flash, RRAM, MTJ, MRAM, ferro, PCM, phase change in DRM and paper |
| MIM capacitor, resistor | no | no layer; DRM has 0 matches for MIM, capacitor, resistor |
| MOM capacitor | drawable in the metal stack; no capacitance or matching data in the card | paper: "The BEOL is comprised of nine layers"; `card7.json` note: "mismatch (no statistical models), MIM, resistors" not in the kit |
| TDC | devices yes. Under this kit directory I found three example cells (`INVx1`, `DFFHQNx1`, `TAPCELL`) and no liberty file | `asap7ssc7p5t_05/`; `find` for `*.lib*` |
| Corners | TT, SS, FF only; no SF or FS, no Monte Carlo | `models/hspice/7nm_{TT,SS,FF}.pm` |

## 4. The digital bar at FinFET nodes: measured digital compute-in-memory and adder-tree silicon
All through OpenAlex abstracts unless noted; ISSCC abstracts there are the first paragraph, so conditions missing below were not in what I could read.
| Node | Source (doi) | What | Precision | Number | What it includes |
|---|---|---|---|---|---|
| 22 nm | ISSCC 2021 16.4 (10.1109/ISSCC42613.2021.9365766) | all-digital SRAM macro | 4b x 4b (label in the survey arXiv 2305.18335) | 89 TOPS/W, 16.3 TOPS/mm2 (title) | macro |
| 16 nm | ESSCIRC 2023 (10.1109/ESSCIRC59616.2023.10268774) | digital, unmodified 6T cells, 128 kB | 8b MAC | 0.36 TOPS/mm2, 256 kB/mm2, 23.8 TOPS/W | macro built for memory density |
| 16 nm | ISSCC 2024 34.2 (10.1109/ISSCC49657.2024.10454447) | digital, 4T gain cells, adder tree, 96 kb | 8b x 8b, 128 accumulations, 23b out | 73.3 to 163.3 TOPS/W | macro; no area figure in the abstract |
| 12 nm | Symp. VLSI 2022 (10.1109/VLSITechnologyandCir46769.2022.9830438) | all-digital 64 x 64 SRAM macro | 4b/8b configurable | 121 TOPS/W, 41.6 TOPS/mm2 (title) | macro |
| 7 nm | ISSCC 2020 15.3 (10.1109/ISSCC19947.2020.9062985) | **analog** SRAM macro (multiply and average, flash ADC) | 4b x 4b (survey label) | 351 TOPS/W, 372.4 GOPS (title) | macro; no area in the title |
| 7 nm | JSSC 2021 (10.1109/JSSC.2021.3120113); area from the RaPiD abstract (IBM Research page) | 4-core digital accelerator chip, not in-memory | INT4 inference | 104.9 TOPS peak, 16.9 TOPS/W peak; chip 36 mm2, so 2.9 TOPS/mm2 (my division) | whole chip: cores, memory, ring |
| 7 nm | ISSCC 2020 7.1 (10.1109/ISSCC19947.2020.9063111) | 2-core accelerator in a phone SoC | 8-bit asymmetric | 3.6 TOPS, 3.4 to 13.3 TOPS/W (title) | accelerator block; no area in the abstract |
| 5 nm | ISSCC 2022 (10.1109/ISSCC42614.2022.9731754) | digital, 12T cell, 64 kb, MAC and write together | 4b x 4b (survey label) | 254 TOPS/W, 221 TOPS/mm2 (title) | macro; voltage of each figure not in the abstract |
| 4 nm | ISSCC 2023 7.4 (10.1109/ISSCC42615.2023.10067555) | digital, two 8T cells + OAI, adder-tree pipeline | 8/12b weights, 8/12/16b inputs | 6163 TOPS/W/b, 4790 TOPS/mm2/b (title, per bit) | macro; works down to 0.32 V |
| 3 nm | ISSCC 2024 34.4 (10.1109/ISSCC49657.2024.10454556) | digital on foundry 6T cells, parallel MAC | INT12 x INT12 | 32.5 TOPS/W (25 % input toggle, 50 % weights = 1), 55.0 TOPS/mm2, 3.78 Mb/mm2, 1.5 GHz at 0.9 V | macro with BIST on a test chip |
| 2 nm | ISSCC 2027 15.1, 16 Feb 2027 | digital macro compiler | integer and floating point | 119 TOPS/W, 172 TOPS/mm2 (title) | title only, later than today |
Analog silicon at the same nodes, for comparison: 22 nm FinFET C-2C 4.0 TOPS/mm2 and 32.2 TOPS/W at 8b x 8b (S1); 16 nm, Jia et al., JSSC 2021, doi 10.1109/JSSC.2021.3119018, abstract: 4 x 4 cores, capacitor-based, "peak ... throughput of 3 TOPS and ... 30 TOPS/W, both for 8-b operations".
- No measured digital in-memory macro at 7 nm among what I found. ASAP7 sits between the 12 nm (41.6) and 5 nm (221) macros.
- These are macro figures at peak: no activation memory, no control outside the macro. The papers define an operation differently (per-bit, 4b, 8b, 12b), so I did not convert them to 6b x 4b.
- Against sky130: the digital tile there is 0.42 TOPS/mm2 (B 42.0, inclusive, 6b x 4b). The measured digital macros at 12 nm and 5 nm are about 100 and 500 times that (macro only, 4-bit class). c01's 5 times lead on sky130 says nothing about ASAP7.

## 5. Verdict per idea
| Idea | Best evidence | sky130A | ASAP7 | Who would test |
|---|---|---|---|---|
| WaveCharge-SA as written | none ([5]) | cannot: n01's idea, lost on B; 20 fF hold = 1.97 LSB | cannot: 5.08 LSB at 0.63 V | nobody |
| Segment sum with large hold capacitors | none for the scheme | not assessable; bound B x 1.46, stages unsized | not assessable and less likely: capacitance x 6.6, no MIM, converters shrink and capacitors do not | the charge-domain agent, only after a tile exists |
| SplitDomain-HySA as a planar digital-MSB + analog-LSB split | 28 nm, KAIST [120] (abstract): analog and digital in-memory computing mixed on one die, 1.96 mm2, 85.7 TOPS/W; the abstract does not say the split is by weight bit. Nothing at 16 nm or below | cannot: it is n04/n08, which lost | not assessable. The split works on one die. What needs a second die is the document's density figure | the digital agent's bar first |
| Harmonic-TDC-Pipe | none for it; time domain at 28 nm and 14 nm (above) | not assessable; n03 lost by about 10x on B | not assessable: mismatch cannot be checked in the kit | the time-domain derivation, if one is made |
| Array capacitors as the converter DAC | 65 nm silicon | cannot help c01 (B x 0.26 to 0.32) | open: pays only if the tile issues no faster than 0.5 to 1.1 ns | charge-domain agent |
| 2-bit flash step in the SAR | no silicon | B x 1.07 at best, inside the band | same ratio argument, inside the band | nobody |
| VTC+ReLU links, no converter between layers | PANNA, 22 nm FD-SOI (abstract) | not assessable in the frozen bench | same | user decision first |
| Gain-cell weights | 16 nm (4T cells) and 28 nm silicon | cannot: B x 1.04, retention 0.1 to 2.7 us | possible in the kit; refresh within about 0.14 to 0.36 us at 125 C (ASSUMED node); benefit unknown | charge-domain agent, after a tile exists |
| Centring, clipping, segments, N^-1/2 | [63], [119] | already in c01 | node-independent; full scale shrinks with the supply | nobody |
| Multi-bit input in one pass | 22 nm FinFET and 28 nm silicon (S1) | **could help: A x 2.0, B x 1.57 to 1.74** if 31 levels hold to 0.6 % | **could help**: same factor of 2 in passes; 4.2 mV level accuracy not checkable in the kit | charge-domain agent and `c01m.py`; a one-pass pin format in `floor.py` is the user's decision |

## Application (not used in any verdict)
The document's second design stacks two dies. Facts with a source: the ISSCC 2027 advance program lists paper 15.5, a hybrid-bonded 3D NAND analog macro "offering 4.8M weights/mm2" (title only). Neither kit has a bonding layer (ASAP7 DRM layer tables; sky130A has only a bump-bond generator).

## What the document's versions would add to n01, n04/n08, n03
- n01: a voltage hold on 20 fF between 64 x 64 blocks in place of charge packets, and a 2-bit flash step. The first fails on noise on both kits; the second is worth 7 % at most.
- n04/n08: nothing on one die.
- n03: two parallel pulse rails weighted 16:1 and a converter-free link between two layers. No silicon cited for either.

## Not checked
- A, B and TOPS/W at any corner: none produced. No tile exists on ASAP7, and its card has no capacitor, wire, mismatch or SF/FS data, so no ASAP7 factor is given except the node-independent ones.
- Conditions of the 22 nm, 12 nm and 5 nm digital figures beyond title, first paragraph and one survey label. The digital bar on ASAP7 itself (no liberty file found under the kit directory).
- The orchestrator's `c01m.py` results (quoted, not reproduced). The digital baselines and company news of the document. [79], [122], [116] fetched and not read.

## Choices made after seeing results
- WaveCharge was first set down as a possible gain (x 1.46); after reading `arch/n01_ascpa.va` it is n01's idea: "cannot as written".
- First issue said "below 1 % across PVT" had no source. It has one, [81], a different chip from the one cited; corrected in `claims.md`.
- First issue named only the 28 nm paper for S1. The 22 nm FinFET paper was found afterwards and put first because the target is now a FinFET kit.
- The retention thresholds (0.3 V on sky130, 0.1 V per 0.1 fF on ASAP7), the 2-FO4 tick and the 10.4 ratio for the comparator were fixed before the numbers; all are ASSUMED.

## Least sure of
1. Section 4 as a bar. The figures are peak macro numbers with different definitions of an operation; the conclusion I draw from them is only that sky130's ratio does not carry over.
2. S1's factor of 2: on sky130 it rests on row settling staying under the line reset and on 31 levels reaching every row within 0.6 %; on ASAP7 nothing in the kit can check the levels.
3. The ASAP7 conversion time: c01's comparator ratio carried to a 0.7 V FinFET latch is an assumption, and a noise-sized comparator may be slower.

## Commands
`bash get.sh <name> <url>`; `python3 -I oa.py <name> "<title>"` (OpenAlex); `python3 study/sota/lit/arith.py`; `python3 study/sota/lit/arith7.py`; `pdftotext` on the two ASAP7 documents; `grep` over the kit directories. Hashes: `SHA256SUMS`.
