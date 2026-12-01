# Current-domain family, phase 2 record (a01 a02 a03 a04 a06 a07 a09 n02 n05 n06)

Read with `derive.py` (card in, parameters out; self-check runs with no arguments), `params.json` (60 corners per view), `sim.py`/`sim_data.json` (this kit's own decks),
`table.py`, `results/`. Every number is from a command in section 9. ASSUMED items are in derive.py's `ASSUMED` and repeated in section 7.

## 1. Kit feasibility (looked, not recalled). Every view needs a device the kit lacks, except a09
- Search: `sky130A.tech` (magic), `setup.tcl` (netgen), `sky130.lvs` (klayout): 0 matches for reram|rram|memrist|mram|mtj with comments stripped. All `*.spice` under
  `libs.tech/ngspice`, `libs.tech/combined`, `libs.ref/sky130_fd_pr/spice`: 0. (Only false hits: base64 image data in `xschem/sky130_tests/*.sch`, one RERAM git link in `top.sch`, one magic-tech comment.)
  So RRAM/PCM (a01 a02 a03 a06 n02 n05 n06) and MTJ (a07) are absent from sky130A.
- SONOS (a04): layout and LVS types exist (`sky130A.tech:5966`, 28/13 matches in tech/LVS), and models in `libs.tech/ngspice/sonos_*` in 3 fixed W/L bins and two fixed states (programmed,
  erased), no weight level in between. `all.spice` includes only `sonos_*/begin_of_life/mm.spice` (two mismatch `.param` lines), so no `sky130.lib.spice` section models the device. Erase/program voltages: not in the kit files read. Analog multi-level: not derivable.
- Realisation used for everything that survives (a change from the view's assumption, as the brief allows): weight magnitude in SRAM bits; 7 equal-size (same L, W) NMOS legs per polarity with a static
  gate, triode (transistor as resistor), rows pulled down from 0.4 V: a01 a02 a03 a06 n02 n05 n06. a04: 7 weak-inversion current sources. a09 is the view's own device (2T gain cell, native).
  Each leg is gated by weight bit AND sign (14 legs per weight). An earlier version steered legs with series switches: wrong, removed (section 8).
- a07 (MTJ): out as a CMOS realisation, with a measured test (section 8, ngspice string, sim.py `string`): delay of a 16-cell series string depends on WHERE its R_H cells are by 2 to 42 counts
  (for every sense capacitor from 10 to 800 fF, 3 corners), and counting needs < 0.5. No parameters are claimed for a07; params.json keeps the view's own linear formula, flagged `_out`.

## 2. Back of the envelope for t_iss (tt, 27 C, 1.8 V, from derive.py; every time a sum of simulated or card terms)
- t_bit (StrongARM, async SAR, 8 bit): 8 x 596 ps = 4.8 ns. Split: comparator decisions 1100 ps total of which the one metastability-bound decision is 382 ps, reset 225 ps or CDAC 272 ps, logic 187 ps (3 FO4).
- a01: 232 ps row DAC (4-bit settle + cell settling 81 ps) + 6.24 tau_bl (147 ps: TIA, OTA 0.8 mA) 0.9 ns + 4.8 ns = 5.9 ns. a02: 4 planes x (read/convert overlap) + 4 conversions: 77 ns
  (one shared ADC, t_conv 4.8 ns each). a03: 256 x 136 ps CCO periods = 35 ns. a04: 34 ns, a06: 23 ns, a09: 24 ns (bit-serial, 4 planes each with 8 x t_bit). n02: max(read, 4 x 4.8 ns) = 19 ns.
  n05: 4 x (0.23 + 0.92 ns) + 4.8 ns = 9.4 ns. n06: 5.9 ns + 10 x 569 ps fast pass + checksum, with a retry possible (the floor's t_iss includes it: 13 ns).
- The binding corner (ss, -40 C, 1.62 V) about doubles the conversion and comparator terms: 12 ns for a01, and 2 to 3 x slower for the bit-serial ones.

## 3. Results: 48-sequence D, 192-sequence verdict (4 draws, bars 0.04 gate and 0.05 floor), worst layer SNR (row 26 dB), t_iss, TOPS at 256 x 256, area, TOPS/mm2, TOPS/W
