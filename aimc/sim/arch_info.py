"""Catalogue text and block-diagram specs for the report. One entry per tile.

Diagram spec: main = [(title, subtitle, accent?)], lanes = [(nodes, from, to, label)],
loop = (first, last, label) drawn as an arc over main[first..last], edges = labels between main nodes.
"""
A = {}

A['a01_xbar_tia'] = dict(
    name='Resistive crossbar, TIA + SAR per column', family='Existing · current domain',
    lineage='ISAAC / PUMA cells, TetraMem MLC RRAM, IBM HERMES PCM pairs',
    eq='I_j = Σ_i (G⁺−G⁻)_ij · v_rd·x_i/15 → TIA → 8-bit SAR, LSB = 4 y-units',
    summary='The textbook analog MVM. Every row is driven at once by a 4-bit amplitude DAC, Ohm and Kirchhoff do the multiply-accumulate on the bitline, and each column has its own TIA and SAR. One conversion per column per vector.',
    pros=['One conversion per output: the lowest conversions per MAC of any NVM design', 'Dense non-volatile weights, no weight traffic', 'Simple timing: DAC, settle, convert'],
    cons=['Device spread dominates: programming error and drift spread give 1.1 LSB of excess error at 16 rows', 'IR drop reaches 17 % at 256 rows with 2 Ω per cell: needs segmenting or compensation', 'TIA static power costs as much energy as the ADC', 'Not pipelined: issue interval = settle + convert'],
    main=[('x[i]', '4-bit codes', 0), ('Row DAC', 'amplitude, 4 b', 0), ('Crossbar', 'G⁺/G⁻ pairs', 1), ('TIA ×NC', 'I → V', 0), ('SAR ×NC', '8 b', 0), ('y[j]', '8-bit code', 0)],
    edges=['', 'V_i', 'I_j', '', ''])

A['a02_xbar_isaac'] = dict(
    name='ISAAC: bit-serial crossbar, one shared ADC', family='Existing · current domain',
    lineage='ISAAC (ISCA 2016), PUMA (ASPLOS 2019), Newton (IEEE Micro 2018)',
    eq='plane b: p_bj = Σ_i bit_b(x_i)·w_ij → shared 1.28 GS/s ADC → y_j = Σ_b 2^b p_bj',
    summary='1-bit row drivers avoid DACs; each input bit plane is read, held on a sample-and-hold and digitised by one fast ADC multiplexed over all columns, then shifted and added. Reading plane b+1 overlaps converting plane b.',
    pros=['No multi-bit DAC: 1-bit drivers are tiny', 'One ADC per 128 columns saves area', 'Exact planes in ideal mode: digital recombination is clean'],
    cons=['4 planes × NC conversions on one ADC: 13.9 ns per 16×4 MVM, slowest current-domain tile', 'Shift-add amplifies plane ADC offset and noise: 1.5 LSB excess', 'An exact plane at 256 rows needs a 12-bit ADC; with 8 bits the planes clip', 'ADC is 58 % of tile power in the original paper'],
    main=[('x[i]', '4-bit codes', 0), ('Bit slicer', '4 planes', 0), ('1-b drivers', 'v_rd or 0', 0), ('Crossbar', 'G⁺/G⁻', 0), ('S&H ×NC', 'hold plane', 0), ('Shared ADC', '1 per tile', 1), ('Shift-add', 'Σ 2^b p_b', 0), ('y[j]', '', 0)],
    edges=['', 'bit_b', '', 'I_j', 'mux', 'p_bj', ''], loop=(1, 6, 'repeat for 4 bit planes'))

A['a03_xbar_cco'] = dict(
    name='HERMES: PWM inputs, CCO counter per column', family='Existing · frequency domain',
    lineage='IBM HERMES (Nature Electronics 2023; JSSC 2022 linearised CCO, 300 ps/LSB)',
    eq='count_j = round(k·Σ_q t_pwm·(I⁺−I⁻)_q), window T_w = 2^8 · 300 ps',
    summary='Each row is on for x·t_pwm; a current mirror subtracts G⁻ from G⁺ and drives one current-controlled oscillator per column, whose counter over a fixed window is the digital output. The ADC is a counter, so it is small and linear.',
    pros=['Compact, linear ADC: area per column far below a SAR', 'No voltage DAC: PWM inputs', 'Measured silicon: 63 TOPS peak at 14 nm with 256 ADCs per core'],
    cons=['Throughput set by the counting window: 77 ns per 8-bit MVM', 'CCO power over the whole window dominates energy (16 pJ per 16×4 MVM)', 'Same device spread as any crossbar (1.1 LSB excess)'],
    main=[('x[i]', '', 0), ('PWM driver', 'on for x·t_pwm', 0), ('Crossbar', 'PCM pairs', 0), ('Mirror', 'I⁺ − I⁻', 0), ('CCO + counter', '2^8 × 300 ps', 1), ('y[j]', 'count', 0)],
    edges=['', 'pulse', 'I⁺, I⁻', 'I_diff', ''])

A['a04_flash_subvt'] = dict(
    name='Mythic: NOR flash in sub-threshold', family='Existing · current domain',
    lineage='Mythic M1076 / M1108 analog compute engine (40 nm eFlash, 8-bit ADC); next-gen 3D-stacked chiplet',
    eq='I_cell = i0·exp((V_GS−V_T)/(n·U_T)); V_T programmed so I(T0) = i_lsb·|w|',
    summary='Weights are programmed threshold voltages of flash cells biased in sub-threshold, so a few nA per cell and very high density. Inputs are bit-serial on the gates; each plane is converted per column and shift-added.',
    pros=['Highest density: 80 M weights per chip in the M1076', 'nA cell currents, tiny array energy', 'Mature embedded-flash process'],
    cons=['Exponential sensitivity: 2 mV of V_T error is 2.3 LSB of error, 44 % of codes within ±1.5 LSB', 'Temperature needs calibration (exponent changes with U_T)', 'nA currents settle slowly: 60 ns per 16×4 MVM', 'Bit-serial: 4 conversions per output'],
    main=[('x[i]', '', 0), ('Bit slicer', '4 planes', 0), ('Gate drivers', 'V_GS on/off', 0), ('NOR flash', 'sub-V_T cells', 1), ('SAR ×NC', '8 b per plane', 0), ('Shift-add', '', 0), ('y[j]', '', 0)],
    edges=['', 'bit_b', '', 'nA', 'p_bj', ''], loop=(1, 5, 'repeat for 4 bit planes'))

A['a05_cap_sram'] = dict(
    name='Charge-domain SRAM + capacitors, bit-serial', family='Existing · charge domain',
    lineage='Valavi / Verma (JSSC 2019, 866 TOPS/W binary), EnCharge AI EN100 (16 nm)',
    eq='dV_j = Vdd·c_u·Σ_i bit_b(x_i)·(C⁺−C⁻)_ij / C_line, then SAR per plane',
    summary='Each SRAM cell holds a weight and drives |w| unit metal capacitors to Vdd when its input bit is 1; the line charge-shares and a SAR converts each plane. Capacitor matching, not device physics, sets the accuracy.',
    pros=['Capacitors match to 0.3 %: array error is negligible', 'Standard CMOS, fast SRAM writes, no drift', 'Linear: no IR drop, kT/C small on a large line'],
    cons=['Bit-serial: 4 planes × NC conversions, 10 ns per 16×4 MVM', 'Plane ADC offset and noise amplified by shift-add: nearly all of its 0.9 LSB excess', 'SRAM + capacitor cell is ~30× larger than a 1T1R device'],
    main=[('x[i]', '', 0), ('Bit slicer', '4 planes', 0), ('SRAM + caps', '|w|·C_u per cell', 1), ('Charge share', 'C_line', 0), ('SAR ×NC', '8 b per plane', 0), ('Shift-add', '', 0), ('y[j]', '', 0)],
    edges=['', 'bit_b', 'Q', 'dV', 'p_bj', ''], loop=(1, 5, 'repeat for 4 bit planes'))

A['a06_vmode_rram'] = dict(
    name='NeuRRAM: voltage-mode sensing', family='Existing · voltage domain',
    lineage='NeuRRAM (Wan et al., Nature 2022, 48 cores, 130 nm RRAM)',
    eq='V_BL = Σ_i bit·(G⁺−G⁻)·v_rd / Σ_i (G⁺+G⁻); complementary pairs keep Σ G constant',
    summary='Rows are driven to +v and −v, the bitline floats, and it settles to the conductance-weighted average. No current needs sinking, so every row and column runs at once; an integrate-and-fire neuron with a successive-approximation threshold converts.',
    pros=['All rows on at once with no TIA', 'Neuron 100× smaller than a 130 nm ADC', 'Normalisation keeps the line inside the rails'],
    cons=['Signal shrinks as 1/K: 94 µV per product unit at 256 rows, below a 0.3 mV comparator noise', 'Device spread enters both numerator and denominator: 1.6 LSB excess', 'Bit-serial with a slow neuron: 33 ns per 16×4 MVM'],
    main=[('x[i]', '', 0), ('Bit slicer', '4 planes', 0), ('±v row pairs', '', 0), ('RRAM pairs', 'bitline floats', 1), ('I&F neuron', 'SA threshold', 0), ('Shift-add', '', 0), ('y[j]', '', 0)],
    edges=['', 'bit_b', '±v', 'V_BL', 'p_bj', ''], loop=(1, 5, 'repeat for 4 bit planes'))

A['a07_mram_rsum'] = dict(
    name='Samsung: MRAM resistance sum + TDC', family='Existing · resistance / time domain',
    lineage='Jung et al., Nature 2022 (28 nm STT-MRAM, 64×64, TDC readout)',
    eq='R_string = Σ_i R_L + (R_H−R_L)·bit·bit; t = R·C·ln2 → TDC popcount',
    summary='MTJs are binary, so the array sums resistance in series strings instead of currents, and a TDC reads each string\'s RC discharge as a popcount. A 4-bit × 4-bit product needs 6 strings per output and 4 input planes.',
    pros=['Digital-like robustness: popcounts survive 3 % resistance spread (0.1 LSB excess)', 'Low-current series sensing suits low-resistance MTJs', 'Non-volatile, fast and endurant writes'],
    cons=['24 string reads per output per vector: 0.09 conversions per MAC', 'String length bounded by TDC range and TMR: slow (12.7 ns at 16×4, 179 ns at 256 rows)', 'Lowest projected TOPS/mm² of the analog set'],
    main=[('x[i]', '', 0), ('Bit slicer', '4 planes', 0), ('MTJ strings', '6 per output', 1), ('RC discharge', 't = R·C·ln2', 0), ('TDC', 'popcount', 0), ('Weighted add', '2^b·2^m', 0), ('y[j]', '', 0)],
    edges=['', 'bit_b', 'R', 't', 'cnt', ''], loop=(1, 5, 'repeat for 4 planes'))

A['a08_pwm_time'] = dict(
    name='TIMELY-style PWM inputs, integrator + TDC', family='Existing · time domain',
    lineage='TIMELY (ISCA 2020): DTC/TDC interfaces, analog local buffers',
    eq='Q_j = Σ_i (G⁺−G⁻)·v_rd·x_i·t_pwm; V = Q/C → VTC → TDC (2^8·20 ps)',
    summary='Inputs become pulse widths (DTC), column currents integrate on a capacitor, and the voltage is converted to time and measured by a TDC. No voltage DAC and no SAR; time does the scaling.',
    pros=['Cheap interfaces: DTC and TDC instead of DAC and SAR', 'High projected efficiency: 1177 TOPS/W at 256×256', 'One conversion per output'],
    cons=['Same device spread as any crossbar: 1.2 LSB excess', 'Pulse-width mismatch and jitter add per row', 'IR drop identical to a01; TDC full range grows as 2^B'],
    main=[('x[i]', '', 0), ('DTC', 'pulse x·t_pwm', 0), ('Crossbar', 'G⁺/G⁻', 0), ('Integrator', 'Q on C_int', 0), ('VTC + TDC', '8 b, 20 ps', 1), ('y[j]', '', 0)],
    edges=['', 'pulse', 'I', 'V', ''])

A['a09_gain_cell'] = dict(
    name='2T eDRAM gain cell, bit-serial', family='Existing · current domain (volatile)',
    lineage='Gain-cell / eDRAM CIM macros (ISSCC); HT-AIMC gain_cell_array + write_dac',
    eq='V_sn = V_T + sqrt(i_lsb·|w|/k); I = k·(V_sn − V_T)², leak dV/dt = −droop',
    summary='A write DAC stores each weight as a voltage on a storage node; the read transistor turns it into a current. Logic-compatible and rewritable at SRAM speed, but volatile.',
    pros=['Logic process, fast writes: weights can change per layer', 'Analog weight in one 2T cell, denser than SRAM + caps', 'Retention is a parameter you can trade against refresh energy'],
    cons=['V_T mismatch hits small weights hardest (square law): 1.4 LSB excess', 'Refresh energy and droop', 'Bit-serial: 16 ns per 16×4 MVM'],
    main=[('x[i]', '', 0), ('Bit slicer', '4 planes', 0), ('RWL drivers', '', 0), ('Gain cells', 'I = k(V_sn−V_T)²', 1), ('SAR ×NC', '8 b per plane', 0), ('Shift-add', '', 0), ('y[j]', '', 0)],
    edges=['', 'bit_b', '', 'I', 'p_bj', ''], loop=(1, 5, 'repeat for 4 bit planes'),
    lanes=[([('Write DAC', 'refresh every 100 µs', 0)], 3, 3, 'V_sn')])

A['a10_sa_ref'] = dict(
    name='Digital weight-stationary systolic array', family='Baseline · digital',
    lineage='TPU-style MXU; HT-AIMC sa_top / sa_pe / sa_edge',
    eq='y_j = Σ_i x_i·w_ij exactly; one vector per clock once the pipe is full',
    summary='The reference every analog tile has to beat. NR × NC MAC processing elements; activations flow right, partial sums flow down. Bit-exact, one vector per 1 ns clock, latency NR + NC cycles.',
    pros=['Bit-exact: no calibration, no drift, no error budget', 'One vector per clock regardless of K', 'Scales with the process node'],
    cons=['25 fJ per MAC including registers: about 80 TOPS/W', 'One PE per weight: 5.2 mm² at 256×256 with the placeholder PE area', 'Weights must be loaded; latency grows as K + N'],
    main=[('x[i]', '', 0), ('Skew regs', 'stagger rows', 0), ('PE array', 'MAC, psum ↓', 1), ('Deskew', '', 0), ('y[j]', 'exact', 0)],
    edges=['', 'x →', 'psum', ''])

A['n01_ascpa'] = dict(
    name='ASCPA: analog systolic charge passing', family='Proposed · charge domain',
    lineage='Close prior art: CASCADE (MICRO 2019), TIMELY analog buffers, YOCO 2.0; TPU partial-sum bus',
    eq='Q ← α·(Q + α^−hops·P_s) + kT/C, s = 1..n_st; one SAR per column at the end',
    summary='The reduction dimension is cut into stages of a few rows. Each stage adds its charge-domain partial sum to a charge packet that hops to the next stage, exactly like a systolic partial-sum bus, and only the end of the chain converts. Every stage works on a different vector, so the tile accepts a new vector every hop.',
    pros=['A new vector every max(hop, conversion / interleave): 1 ns, 3.5× the throughput of a01 at 16×4', 'One conversion per output after the whole reduction', 'Prescaling stage capacitors by α^−hops cancels the nominal transfer loss', 'Error 0.47 LSB, 99.6 % of codes within ±1.5 LSB'],
    cons=['Packet capacitors and switches per stage per line cost area (1.1 mm² at 256×256)', 'Common α drift is not cancelled by prescaling', 'Charge injection per hop accumulates (tied with ADC noise as the largest error term)'],
    main=[('x[i]', '', 0), ('Row DAC', '4 b', 0), ('Stage 1', 'rows 0–3, +P₁', 1), ('Stage 2', '+P₂', 1), ('Stage n', '+P_n', 1), ('SAR ×2 IL', '8 b', 0), ('y[j]', '', 0)],
    edges=['', 'V_x', 'Q·α', 'Q·α', 'Q', ''])

A['n02_pingpong'] = dict(
    name='Ping-pong S&H, one fast ADC per tile', family='Proposed · current domain',
    lineage='ISAAC overlapped read; pipelined SAR banks',
    eq='t_iss = max(t_read, NC·t_conv) instead of t_read + NC·t_conv',
    summary='The a01 crossbar with one fast shared ADC and two sample-and-hold banks per column: while the ADC walks through vector n, the array reads vector n + 1 into the other bank.',
    pros=['4× fewer ADCs than a01 at the same accuracy', 'Throughput set by the slower of read and convert', '40 TOPS/mm² projected vs 29 for a01'],
    cons=['Still ADC-bound at NC × t_conv per vector', 'Hold droop and S&H kT/C on the last columns', 'Same device spread and IR drop as a01'],
    main=[('x[i]', '', 0), ('Row DAC', '', 0), ('Crossbar', 'G⁺/G⁻', 0), ('TIA ×NC', '', 0), ('S&H A | B', 'ping-pong', 1), ('Fast ADC', '1 per tile', 0), ('y[j]', '', 0)],
    edges=['', 'V_i', 'I', 'V', 'mux', ''])

A['n03_tdac'] = dict(
    name='Time-domain accumulation chain', family='Proposed · time domain',
    lineage='Close prior art: TIMELY time interfaces, delay-line MAC macros, Samsung MRAM TDC',
    eq='Δt_j = Σ_i τ_lsb·x_i·(w⁺ − w⁻)_ij + jitter; TDC LSB = 4·τ_lsb',
    summary='Each row is a programmable delay stage. An edge launched at the top of each column picks up τ0 + τ_lsb·x·w; a positive and a negative line race, and one TDC measures the difference. Edges are wavefronts marching through the stages, with no charge, current or voltage ADC. One row\'s data serves every column, so the next vector must wait out the spread of edge arrivals, which grows as √rows.',
    pros=['Lowest socket energy: 0.37 pJ per MVM, 349 TOPS/W', 'Fully digital-process friendly: delay cells and TDCs', 'Static line offsets calibrate out'],
    cons=['Edge-arrival spread across columns caps the vector rate: 1.1 ns at 16 rows, 4.4 ns at 256', 'Delay-cell gain mismatch (2 %) is the dominant error: 0.9 LSB excess, 91 % within ±1.5 LSB', 'Jitter grows as √K; the cell is a small multiplier, area is a guess'],
    main=[('x[i], w', 'delay codes', 0), ('Stage 1', 'τ0 + τ·x·w', 1), ('Stage 2', '', 1), ('Stage NR', '', 1), ('TDC ×2 IL', 'Δt⁺ − Δt⁻', 0), ('y[j]', '', 0)],
    edges=['edge', 'edge', 'edge', 'Δt', ''])

A['n04_hybrid_msb'] = dict(
    name='Digital MSB / analog LSB, sparse ADC', family='Proposed · hybrid',
    lineage='Close prior art: digital CIM (TSMC), Newton adaptive ADC, RAELLA, HT-AIMC sign early exit',
    eq='|w| = 4m₂ + 2m₁ + m₀: y = Σ x·s·4m₂ (digital, exact) + Σ x·s·(2m₁+m₀) (charge)',
    summary='The weight MSB is computed by digital AND and adder trees and is exact; only the two LSBs ride in the charge domain, so every analog error is scaled by 3/7 and the ADC needs 7 bits. A coarse comparator skips conversions too small to change the code.',
    pros=['Analog error halves: 0.46 LSB excess, 99.6 % within ±1.5 LSB', 'Fewer ADC bits: faster and cheaper conversion', 'Skipped conversions save energy on sparse partials'],
    cons=['Digital adder tree per output adds area and 4 fJ per MAC', 'Two datapaths to verify and align', 'Conversion still bounds throughput (1.75 ns issue)'],
    main=[('x[i]', '', 0), ('Row DAC', '4 b', 0), ('Cap array', 'bits 1..0', 0), ('Coarse comp', 'skip if small', 0), ('SAR ×NC', '7 b', 0), ('Merge', 'y_d/4 + code_a', 1), ('y[j]', '', 0)],
    edges=['', 'V_x', 'dV', '', 'code_a', ''],
    lanes=[([('AND + adder tree', 'bit 2, exact', 1)], 0, 5, 'y_d')])

A['n05_os_accum'] = dict(
    name='Output-stationary analog integrator', family='Proposed · current domain',
    lineage='Close prior art: charge-sharing weighted accumulator (arXiv 2026, 1023 TOPS/W), SC partial-sum CIM',
    eq='v ← v·(1−leak) + (I⁺−I⁻)_g / i_unit for each sub-array g; convert once',
    summary='Short sub-arrays take turns on one integrator per column; the integrator is the output-stationary PE that holds the partial sum, and only the final sum is converted. Short bitlines keep IR drop negligible.',
    pros=['IR drop at 256 rows falls from 17 % to under 1 % (4-row segments)', 'One conversion after the whole reduction', 'Same NVM density as a01'],
    cons=['Sequential groups: 5.4 ns at 16×4 and 56 ns at 256 rows', 'Integrator leak and swing limit', 'Device spread unchanged: 1.15 LSB excess'],
    main=[('x[i]', '', 0), ('Row DAC', '', 0), ('Sub-array g', '4 rows each', 0), ('Integrator', 'holds partial sum', 1), ('SAR ×NC', '8 b', 0), ('y[j]', '', 0)],
    edges=['', 'V_i', 'I_g', 'v', ''], loop=(2, 3, 'for each group g = 1..n_grp'))

A['n06_abft'] = dict(
    name='Checksum-guarded hot ADC', family='Proposed · current domain + ABFT',
    lineage='Algorithm-based fault tolerance (Huang & Abraham 1984); HT-AIMC checksum column + abft_check',
    eq='w_c = Σ_j w_j; accept if |c_c − Σ c_j| ≤ 3, else reconvert at the safe speed',
    summary='The a01 crossbar plus one checksum column. ADCs first run fast (150 ps per bit, more noise, rare bit errors); when the checksum disagrees with the column sum, every column is converted again at the safe speed.',
    pros=['Catches column-local faults: bit errors, noise bursts, stuck cells', 'Faster on average than a01 (3.1 ns vs 3.5 ns)', 'Detection costs one extra column and ADC'],
    cons=['Cannot see gain errors common to all columns', 'Retries make latency data-dependent', 'Device spread untouched: 1.3 LSB excess'],
    main=[('x[i]', '', 0), ('Row DAC', '', 0), ('Crossbar', '+ checksum col', 0), ('TIA ×(NC+1)', '', 0), ('Fast ADC', '150 ps/bit', 0), ('Checksum test', '|c_c − Σc_j| ≤ 3', 1), ('y[j]', '', 0)],
    edges=['', 'V_i', 'I', 'V', 'codes', 'ok'], loop=(4, 5, 'mismatch: reconvert at 250 ps/bit'))

A['n07_cap_bp_pipe'] = dict(
    name='Charge domain, bit-parallel, pipelined SAR', family='Research rank 1 · charge domain',
    lineage='Verma / EnCharge multi-bit inputs, YOCO 2.0 switched-capacitor MAC, pipelined SAR CIM macros',
    eq='dV_j = Vdd·c_u·Σ_i (x_i/15)·(C⁺−C⁻)_ij / C_line; two banks overlap compute and convert',
    summary='The charge-domain array driven by 4-bit row DACs (bit-parallel), one conversion per column per vector, and two capacitor banks so the next vector computes while this one converts.',
    pros=['Best energy and density balance projected: 585 TOPS/W, 157 TOPS/mm² at 256×256', '0.47 LSB excess, 99.7 % within ±1.5 LSB', 'No drift, no IR drop, standard CMOS'],
    cons=['Throughput bounded by one SAR per column (2 ns issue)', 'Two capacitor banks double the cell area', 'Row DAC accuracy enters directly'],
    main=[('x[i]', '', 0), ('Row DAC', '4 b', 0), ('Cap array', 'bank A | B', 1), ('Charge share', 'C_line', 0), ('SAR ×NC', '8 b, pipelined', 0), ('y[j]', '', 0)],
    edges=['', 'V_x', 'Q', 'dV', ''])

A['n08_casp'] = dict(
    name='CASP: Calibrated Analog Systolic Pipeline (new)', family='Proposed here · combined',
    lineage='Combines n04 (digital MSB), n01 (charge passing), a reference column with background calibration, interleaved 7-bit ADCs',
    eq='code = y_d/4 + round(g_cal·(Q⁺−Q⁻)/4); g_cal ← (1−μ)·g_cal + μ·Σx / Q_ref',
    summary='The proposal this study converged on. The weight MSB runs in exact digital logic; the two LSBs travel as charge packets through systolic stages with prescaled capacitors; a reference column with known weights runs beside the data, and its ratio recalibrates the ADC reference in the background; three interleaved 7-bit ADCs per column keep up with the hop rate.',
    pros=['Highest projected throughput: 225 TOPS at 256×256, 1.7× the digital systolic array', '0.41 LSB excess, 100 % of socket checks within ±1.5 LSB', 'Reference calibration removes common α drift that ASCPA cannot', '7-bit ADCs: lower energy per conversion than 8-bit designs'],
    cons=['Area of packet capacitors and three ADCs per column (1.2 mm² projected)', 'Most complex tile: digital lane, charge chain and calibration loop', 'Energy per MAC (7 fJ) above the pure charge-domain pipeline'],
    main=[('x[i]', '', 0), ('Row DAC', '4 b', 0), ('Stage 1', 'LSB caps', 1), ('Stage n', 'prescaled α', 1), ('7-b SAR ×3', 'interleaved', 0), ('Merge', 'y_d/4 + code_a', 0), ('y[j]', '', 0)],
    edges=['', 'V_x', 'Q·α', 'Q', 'code_a', ''],
    lanes=[([('AND + adder tree', 'bit 2, exact', 0)], 0, 5, 'y_d', 3),
           ([('Reference chain', 'w = +1 every row', 1), ('9-b SAR', 'every 4th vector', 0)], 1, 4, 'g_cal')])

ORDER = ['n08_casp', 'n01_ascpa', 'n03_tdac', 'n04_hybrid_msb', 'n07_cap_bp_pipe', 'a10_sa_ref',
         'a01_xbar_tia', 'n02_pingpong', 'n06_abft', 'n05_os_accum', 'a08_pwm_time', 'a05_cap_sram',
         'a06_vmode_rram', 'a03_xbar_cco', 'a02_xbar_isaac', 'a09_gain_cell', 'a07_mram_rsum', 'a04_flash_subvt']

# ----------------------------------------------------------------------------- co-designed views
CO = {}
CO['c01_tall_seg'] = dict(
    name='TALL-SEG: tall segmented charge array', family='Co-designed · data format Q',
    lineage='Verma / EnCharge charge arrays; MXFP4 and NVFP4 block scaling; QuaRot statistics',
    eq='p = Σ_i m_ij·x_i per segment → q = round(dV/(v_unit·lsb)) → y_j = Σ_g 2^e_gj·lsb·q_g',
    summary='The array built for the data change. Activations are sign-magnitude and drive a complementary pair of row wires; each cell holds |m| unit capacitors on one column line, so the line carries the signed sum and no common-mode charge. One SAR converts each segment against a dummy line; the block exponent is a digital shift after the conversion. Averaging conversions trades time for precision per layer, and weights are SRAM-backed and reused across vectors.',
    pros=['One conversion per column per segment: its cost divides by the rows it covers', 'Output SNR holds at 33 to 36 dB from 16 to 1,024 rows, as the thermal argument predicts', 'Block exponents cost no analog hardware; INT4 mantissas need no bit-slicing', 'Standard parts only: SRAM, metal capacitors, SAR'],
    cons=['Past about 500 rows per conversion the comparator must get quieter, so energy per MAC stops falling near 1 fJ', 'Line swing shrinks as 1/√rows: a 300 µV comparator fails at 1,024 rows (71 % of codes within ±1.5 LSB)', 'Needs data without outliers: rotation, per-column scales, ±4 σ output range'],
    main=[('x[i]', 'sign + magnitude', 0), ('Row DAC', '+|x|, −|x| wires', 0), ('Cell array', '|m| caps, one line', 1), ('SAR per segment', 'vs dummy line', 0), ('Shift-add', '× 2^e per block', 1), ('y[j]', '±4 σ range', 0)],
    edges=['', '±V_x', 'dV', 'q', ''],
    lanes=[([('SRAM weight load', 'used n_reuse times', 0)], 2, 2, 'm, e')])
CO['c03_log_ramp'] = dict(
    name='LOG-RAMP: multiply by adding times', family='Co-designed · data format L (logarithmic)',
    lineage='Logarithmic number systems; RC-decay log and antilog converters; TIMELY time interfaces; FP4 E2M1 as a semi-log code',
    eq='sample = v_ref·2^(−((7−q_x)+(7−q_w))/2) = v_ref·|x|·|w|;  dV_j = c_u·Σ_i ±sample / C_line',
    summary='A logarithmic format turns the multiply into an add of exponents. This tile does the add in time and takes the antilog from an RC decay: a global ramp falls one half-octave per step, each row fires a digital strobe at a time set by its exponent, and each cell samples the ramp tap selected by its weight exponent onto one unit capacitor. The sampled voltage is the product. Accumulation is ordinary charge sharing.',
    pros=['No row DAC and no analog row settling: rows carry one digital edge', 'Unit capacitors only: no weighted capacitors to match', 'Bit-true in ideal mode; 31 to 33 dB output SNR at the typical corner', 'Same thermal floor and area class as TALL-SEG'],
    cons=['4-bit log codes for both operands keep 17.4 dB of format SQNR: equal to INT4 for both, 3 dB below INT4 weights with 8-bit activations', 'No energy win: strobe and tap wires cost what the DAC cost', '14 analog tap wires per column and picosecond strobe skew (1 ps per row modelled)', 'Newest idea here: no silicon prior art for the full scheme'],
    main=[('x code', 'sign + exponent', 0), ('Strobe timer', 'time = exponent', 0), ('Cell', 'tap by q_w, 1 cap', 1), ('Charge share', 'one line', 0), ('SAR ×2', '8 b', 0), ('y[j]', '', 0)],
    edges=['', 'edge', '|x|·|w|', 'dV', ''],
    lanes=[([('RC ramp, 7 taps', 'both polarities', 1)], 2, 2, 'antilog')])
CO['c04_lora_border'] = dict(
    name='BASE + BORDER: resident weights with a low-rank rewritable edge', family='Co-designed · weight reuse',
    lineage='LoRA; Relaxed Recursive Transformers (tied layers + layer-wise LoRA); multi-adapter serving; HT-AIMC lora_sidecar',
    eq='W = W_base + U·V:  y_j = round((lsb_b·ADC(Σ m_ij x_i) + lsb_h·Σ_r U_jr·ADC(Σ V_ri x_i)) / YLSB)',
    summary='Weights are split by how often they change. The base matrix, shared by every layer of a tied model and by every fine-tune, sits in the TALL-SEG array and is never rewritten in service. A few extra columns on the same rows hold V and compute h = V·x in the same charge share; a small digital table holds U and adds U·h to every output. Switching layer or tenant rewrites only the border.',
    pros=['Weight traffic falls to 3 % of a full reload at rank 64 on a 4096×4096 layer', 'At 256 vectors per load: 2.6 fJ per MAC all-in, against 48 for reloading the full matrix', 'Border costs 1.6 % more columns and one digital add per rank and output', 'Bit-true in ideal mode; 34 dB output SNR at 64 and 256 rows'],
    cons=['The model must be trained or converted to base + low rank', 'A resident 70-billion-weight base needs about 35,000 mm² of cells at 0.5 µm²: layer tying or smaller models', 'Rank adds latency in the digital expansion'],
    main=[('x[i]', '', 0), ('Row DAC', '±|x| wires', 0), ('Resident base', 'never rewritten', 1), ('SAR per column', '', 0), ('Merge', 'base + U·h', 0), ('y[j]', '', 0)],
    edges=['', '±V_x', 'dV', 'q', ''],
    lanes=[([('Border columns', 'V, rank r, rewritable', 1), ('SAR ×r', 'h codes', 0), ('U table', 'digital', 0)], 1, 4, 'U·h', 1)])
CO['d01_dig_tree'] = dict(
    name='Digital adder tree on the same format', family='Baseline · digital, data format Q',
    lineage='TSMC 3 nm digital CIM macros (ISSCC 2024, VLSI 2025); adder-tree DCIM; TPU MXU',
    eq='y_j = Σ_i x_i·w_ij exactly → round(y_j / YLSB)',
    summary='The fair rival: the same numbers computed exactly by one small multiplier per weight and a pipelined adder tree per column. Its energy and area come from a transistor count per MAC, calibrated to TSMC\'s measured 3 nm digital compute-in-memory macro.',
    pros=['Exact at any row count: no calibration, no noise budget', 'Also benefits from low-bit formats: a ternary MAC is about a fifth of an INT8 one', '2 GHz pipeline regardless of rows'],
    cons=['Energy per MAC is flat in rows: about 22 fJ at 0.8 V for INT4 × 8-bit', 'About 13 µm² per MAC at 3 nm-class density', 'Voltage scaling trades speed for energy: 8.5 fJ at 0.5 V but 5× slower'],
    main=[('x[i]', 'sign + magnitude', 0), ('Multipliers', '4 b × 4 b per weight', 0), ('Adder tree', 'pipelined, exact', 1), ('Round', '÷ YLSB, saturate', 0), ('y[j]', '', 0)],
    edges=['', 'x·w', 'Σ', ''])
CO_ORDER = ['c01_tall_seg', 'c04_lora_border', 'c03_log_ramp', 'd01_dig_tree']
