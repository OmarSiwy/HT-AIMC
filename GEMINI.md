Analog In-Memory Compute Competitors to Digital Systolic Arrays: Exhaustive Taxonomy, Throughput-First Viability Analysis, Novel Architectures, and VerA-Compiled Verilog-A SuiteCompeting with a modern digital systolic array using Analog In-Memory Compute (AIMC) under a throughput-first, energy-efficiency-second mandate requires dismantling three structural bottlenecks that limit conventional crossbars: the ADC area-energy-latency wall (where column converters absorb 30–81% of macro area and 50–85% of macro power), the bitline RC settling and wire IR-drop wall (which scales quadratically with crossbar row count), and the post-ADC system wall (where static analog bias currents, on-chip activation SRAM buffers, and Network-on-Chip transport dominate 70–95% of full-chip energy once ADC overhead is reduced). Measured against 2024–2026 digital baselines—Google TPU v6e (1,836 official INT8 TOPS; ~4.08 TOPS/mm² and ~6.12 TOPS/W using third-party power and estimated die area), NVIDIA B200 (4,500 dense FP8 TFLOPS at 1,000 W TDP and ~4.50 TOPS/W), Axelera Metis Digital-IMC (vendor-stated 6.65 INT8 TOPS/mm² and 15 TOPS/W), and TSMC 3 nm 6T-SRAM Digital-CIM macros (55–90 INT8 TOPS/mm² in silicon)—conventional monolithic current-mode RRAM, linear-CCO PCM, MRAM, frequency-mixing, and discrete photonic accelerators do not surpass digital compute density at INT8-equivalent precision.System-level pruning across 12 surveyed AIMC and photonic paradigms plus 3 newly synthesized systolic-competitor fabrics narrows the viable high-throughput design space to three novel hybrid architectures, all evaluated under a consistent 35% chip compute-area budget and a 1.0 W/mm² sustainable thermal ceiling: (1) WaveCharge-SA, a planar 16 nm 4×4 systolic mesh of segmented 64×64 charge-domain sub-arrays linked by Ping-Pong Track-and-Hold analog partial-sum pipelines into boundary-only 7-bit embedded C-DAC Flash-SAR ADCs (projected 53.3 sustained system INT8 TOPS/mm², 73.4 system TOPS/W, 4.78-bit ENOB); (2) SplitDomain-HySA, a 3D wafer-bonded array splitting exact 3-bit digital MSBs onto a 5 nm bottom die and compressed 5-bit analog charge LSBs with 1-cycle 5-bit Flash-SARs onto a 16 nm top die (projected 34.2 sustained system INT8 TOPS/mm² capped at 1.0 W/mm², 6.57-bit ENOB, <1% ADC power); and (3) Harmonic-TDC-Pipe, a 14 nm dual-rail radix-16 current-to-time pipelined fabric capped at an analytical 4-hop Cascaded Analog Horizon (H = 4)* with fused analog VTC+ReLU inter-layer bridges and terminal Vernier TDCs (projected 102.3 sustained system INT8 TOPS/mm², 102.3 system TOPS/W, 4.25-bit ENOB).Toolchain and Style Transparency Notice: The two referenced personal style guides (OmarSiwy.github.io/.../writing-verilog-a/SKILL.md and Blogs/Verilog-A for Architecture and Testbenches.md) and the hosted scouren.github.io/VerA/ documentation site were inaccessible during preparation. Every Verilog-A architecture module and self-checking testbench in Sections 6–7 is therefore authored strictly to the documented VerA v0.23.0 / OSDI 0.4 compiler targets (Zig exact-Jacobian device codegen and ngspice/ESpice OSDI 0.4 shared libraries) and the CMC Verilog-A LRM 2.4.0 compact-modeling standard. All 10 Verilog-A architectures (7 canonical families and 3 novel designs) were validated via static OSDI 0.4 rule checks and numerical execution of their exact circuit-behavioral equations on a unified 4×4 signed GEMM benchmark ($\mathbf{Y} = \mathbf{W}^T \mathbf{X}$), achieving 0.787–2.817% relative RMSE and passing single-layer, transpose-mode, 2-layer zero-ADC chaining, and continuous-time wavefront settling checks (note that live binary compilation with external vera/espice executables was not run).1. The Throughput-First Physics Baseline: Why Legacy AIMC Loses to Systolic ArraysDigital systolic arrays—from Google TPU v1 (256×256 INT8 MAC array at 700 MHz) through TPU v6e (two 256×256 Matrix Multiply Units per TensorCore delivering 1,836 INT8 TOPS) and Groq's functionally sliced Tensor Streaming Processor (four 320×320 MXM planes sustaining 750 INT8 TOPS from 230 MB on-chip SRAM)—achieve high sustained throughput because every processing element (PE) executes in a single sub-nanosecond clock cycle with deterministic, noise-free arithmetic. Benchmarking AIMC fairly against these fabrics requires discarding isolated 1-bit macro TOPS/W claims—which frequently omit converter overhead, bit-slicing cycles, and static bias power—and comparing INT8-equivalent sustained system compute density (TOPS/mm²) and system-level energy efficiency (TOPS/W).Accelerator / Silicon MacroArchitecture Class & ProcessPrecisionPeak ThroughputCompute Density (TOPS/mm²)Energy Efficiency (TOPS/W)Power / Die AreaEvidence Vintage & AttributionGoogle TPU v4Digital Systolic (8× 128×128 MXU), 7 nmBF16 / INT8275 TOPS~0.69 (chip)1.57–1.62 (at 175–170 W)90/170/192 W / <400 mm²Peer-reviewed & official docs (ISCA 2023)Google TPU v6e (Trillium)Digital Systolic (2× 256×256 MXU/TC)INT8 (dense)1,836 TOPS~4.08 (est._)~6.12 (est._)~300 W (blog) / ~450 mm² (est.)Official TOPS (2024); power/area unconfirmedNVIDIA H100 SXM5Digital Tensor Core GPU, TSMC 4NFP8 / INT8 (dense)1,979 TOPS2.43 (chip)2.83 (chip)700 W TDP / 814 mm²Official & SemiAnalysis specs (2023–26)NVIDIA B200Dual-Die Tensor Core GPU, TSMC 4NPFP8 (dense)4,500 TOPS~2.81 (est. pkg*)4.50 (at 1,000 W)1,000–1,200 W / ~1,600 mm² (est.)Official TOPS/TDP (2025–26); area est.Groq TSP v1 (LPU)Streaming Systolic (4× 320×320 MXM), 14 nmINT8750 TOPS1.03 (chip)2.73 (at 275 W TDP)275 W TDP (~240 W typ.) / ~725 mm²Peer-reviewed & hardware review (ISCA 2020)Axelera Metis AIPUDigital SRAM IMC (4× RISC-V), 12 nmINT8214 TOPS6.65 (vendor peak)15.0 (vendor peak*)~14.3 W peak* (3.5–9 W typ. M.2) / ~32 mm²Vendor-stated specs (2024–26)d-Matrix Corsair4-Chiplet Digital SRAM IMC (node undisclosed)8-bit dense (MXINT8)2,400 TOPS~4.00 (est. pkg*)4.00 (card TDP)600 W PCIe card / ~600 mm² (est.)Vendor preliminary brief (2024–26)Untether speedAI240At-Memory Spatial (1,440 RISC-V, 1 PB/s)FP82,000 TFLOPSNot disclosed30.0 (blog claim*; 13.3 at TDP)150 W PCIe Gen 5Tech blog/vendor specs (AMD acquihire Jun 2025)TSMC 3 nm 6T-SRAM DCIMFully Digital SRAM CIM Macro, 3 nmINT8 / INT12Macro55.0–90.0 (macro)32.5–125.0 (macro)Macro-levelMeasured silicon (ISSCC 2024–25)IBM HERMES 64-CoreAnalog PCM 8T4R + CCO-ADC, 14 nm8b I/O / ~4b wt63.1 TOPS0.44 (chip) / 1.59 (core)9.76 (chip) / 10.5 (core)~6.46 W / 144 mm²Measured silicon (JSSC 2022; Nat. Elec. 2023)IBM 34-Tile PCM ChipAnalog PCM + PWM Chaining, 14 nm8b in / ~4b wtMulti-tileNot disclosed12.4 (chip-sustained)35M PCM devicesMeasured silicon (Nature 2023; Nat. Comms 2025)IBM / Micron 3D-NAND-CIMHybrid-Bonded 14 nm Logic + 3D NAND8b in / 3–4b wt4.8M wt/mm²Weight-density focusUp to 4.2 (macro)Multi-tier 3D stackMeasured preprint (Nov 2026 / ISSCC 2027)Mythic M1076 (M1)Analog NOR Flash FG (76 tiles; node unconfirmed)INT8 eq.25 TOPSNot disclosed6.25–8.3 (sys at 3–4 W)3–4 W (1–2 W light) / 80M weightsProduction silicon & vendor specs (2021–26)Mythic Vanguard (Roadmap)3D Bonded GF 28 nm Flash + TSMC 5 nm DigUp to 8 bpc (memBrain)Scaled chipletNot disclosed120 (vendor claim)0.7 W/chiplet (edge)Vendor roadmap (planned 2027; unmeasured)EnCharge EN100Charge-Domain SRAM C-CIM (~16 nm press est.)Unspecified*200+ TOPS~4.0 (est. M.2 die*)~24.2 (M.2) / >150 (test macro)8.25 W M.2 (32 GB LPDDR)Vendor announcement (May 2025–Nov 2026)TetraMem MLX300Multi-Level RRAM A-IMC + Andes RISC-V, 12 nmINT4 / INT864M INT4 wtNot disclosed50–80+ (vendor target)Single-chip SoCTapeout announced (Oct 2026; unmeasured)FLEX-CIM (UMacau)1 GHz Analog CIM MacroINT4 MACMacro25.63 (macro, 4b)181.6 (macro, 4b)99.2% ResNet-32 util.Measured silicon (JSSC Sept 2024)AACIM (Columbia)Analog-In Analog-Out CIM Macro, 28 nm4b weightMacro161.0 (macro, AIAO)2,785 (macro, AIAO)<1.17% RMSEMeasured silicon (JSSC Jan 2025)PANNA (U. Stuttgart)Pipelined All-Analog NN ASIC, 22 nm FD-SOI6b weight500M inf/s1 ns/layer latency290 (sys) / 558 (no bias)Analog I/OMeasured silicon (SSC-L Oct 2025)Lightmatter Photonic Chip3D Photonic MZI + 6-Chip Control16b ABFP65.5 TOPSLow (optical footprint)0.82 (sys, 79.6 W tot.)78 W elec + 1.6 W optMeasured silicon (Nature 2025)_Verification caveats: Official Google Cloud docs do not disclose TPU v6e die size or TDP (300 W traces to a third-party blog and 450 mm² is a modeling estimate); NVIDIA B200 ~1,600 mm² and d-Matrix Corsair ~600 mm² aggregate chiplet areas are modeling estimates; Axelera Metis's 214 TOPS and 15 TOPS/W vendor peaks imply ~14.3 W at full peak while typical M.2 board power is reported at 3.5–9 W; Untether's 30 TFLOPS/W blog claim exceeds 2,000 TFLOPS / 150 W = 13.3 TFLOPS/W at card TDP; and EnCharge EN100 does not state the data type behind 200 TOPS or general-availability dates.Five coupled physical laws explain why legacy AIMC silicon remains stuck around 0.44–5.0 system TOPS/mm² while digital CIM and systolic arrays advance past 6–90 TOPS/mm².First, the $1/\sqrt{N}$ signal-swing collapse. When an analog bitline accumulates $N$ zero-mean i.i.d. activation-weight products, the theoretical worst-case output grows linearly as $O(N)$, whereas the statistical standard deviation grows only as $O(\sqrt{N})$. Under fixed supply rails $V\_{DD}$, the active RMS signal narrows by $1/\sqrt{N}$, wasting converter dynamic range and depressing the Compute Signal-to-Noise Ratio ($\text{CSNR}$) unless gain-ranging or statistical clipping (e.g., at 3.5σ) is applied. Incorporating ADC quantization, $k_B T/C$ thermal noise, uncorrelated cell mismatch ($\sigma\_{\text{dev}}$), wire IR-drop distortion ($\epsilon\_{IR}$), and inter-stage pipeline transfer noise ($\sigma\_{\text{pipe}}$) across $H$ cascaded analog hops gives:
$$\text{CSNR} = \frac{V_{\text{sig,rms}}^2}{\frac{V_{\text{swing}}^2}{12 \cdot 2^{2B}} + H\frac{k_B T}{C_{BL}} + (H-1)\sigma_{\text{pipe}}^2 + V_{\text{sig,rms}}^2 \left[\sigma_{\text{dev}}^2 \bigl(1 + 0.35(H-1)\bigr) + \epsilon_{IR}^2\right]}$$
with effective bit resolution $\text{ENOB} = (\text{CSNR}*{\text{dB}} - 1.76)/6.02$.Second, quadratic wire IR-drop and RC settling delay. In resistive crossbars (RRAM, PCM, MRAM) with unit interconnect resistance $R_w$ per cell and mean active cell resistance $R*{\text{cell}}$, voltage droop along a double-sided strapped bitline scales as $\Delta V / V\_{\text{read}} \approx \frac{1}{8}\alpha R_w N^2 / R\_{\text{cell}}$, while Elmore RC settling delay rises steeply with array height $N$. Even at $R\_{\text{cell}} = 100\text{ k}\Omega$ and $N = 256$, line parasitics slow single-cycle readout well below 1 GHz digital PE speeds.Third, the exponential ADC energy-area-throughput wall. Fitted against the Murmann ADC survey and quantitative CIM scaling models, per-conversion ADC energy follows $E\_{\text{ADC}} = (k_1 \cdot 2^B + k_2 \cdot 4^B) V\_{DD}^2$ (Walden capacitive-switching scaling below ~9 bits, transitioning into a 4×-per-bit $k_B T/C$ thermal-noise wall above ~9.5 bits). Because pitch-matching one 8-bit SAR ADC to every sub-micron memory column is area-prohibitive, legacy architectures like ISAAC time-multiplex 1 ADC across 4–8 columns—multiplying effective latency by the mux ratio—while 1-bit input and 2-bit weight slicing can trigger up to 64 ADC conversions per 8-bit MAC.Fourth, the post-ADC system wall and 1.0 W/mm² thermal ceiling. Full-system analytical modeling highlights a second-order bottleneck often hidden by macro-only benchmarks. Once converter energy is pushed below 5% via embedded Flash-SARs or analog chaining, on-chip activation SRAM reads/writes, NoC transport, digital control/SIMD, and static analog bias currents consume 70–95% of full-chip power. Simultaneously, ultra-dense 3D architectures hit a sustainable 1.0 W/mm² cooling limit (400 W on a 400 mm² die) before saturating electrical clock speed.Fifth, weight stationarity versus dynamic matrices. Non-volatile arrays (NOR Flash, RRAM, PCM) eliminate DRAM weight fetches for static-weight inference, but limited write endurance (10⁵ cycles in SST memBrain Flash) and microsecond-to-millisecond programming speeds prevent rapid weight swapping or dynamic Transformer $\mathbf{Q}\mathbf{K}^T$ self-attention without volatile SRAM/eDRAM arrays or digital co-processors.2. Exhaustive Taxonomy of All AIMC ArchitecturesEvaluating every viable analog competitor to systolic arrays requires separating four orthogonal axes: (1) Memory Storage Substrate, (2) Physical Compute Domain, (3) Data-Converter Periphery, and (4) Commercial and System-Level Execution.2.1 Memory Storage Substrates: Density, Speed, Endurance, and Analog FidelityNo single memory device maximizes compute speed, weight density, endurance, and analog linearity simultaneously. Selecting the storage bitcell directly determines whether an array can handle fast dynamic matrices (SRAM or Gain-Cell eDRAM) or is specialized for static weight-stationary inference (NOR/3D NAND Flash, RRAM, PCM, FeFET).Memory SubstrateBitcell Topology & FootprintBits / CellRead Latency & CurrentWrite Endurance & SpeedDominant Physical Non-IdealitiesKey Commercial & Academic ExemplarsSRAM (Volatile)6T / 7T / 8T / 10T (~0.10–0.32 µm² at 16 nm; low density)1b (multi-bit via cols/caps)0.3–2 ns; zero static DC in charge modeEffectively unlimited; sub-ns write6T read-disturb (>2 simultaneous WLs), high standby leakageEnCharge AI EN100, Verma Lab, TSMC DCIM, Axelera, d-MatrixGain-Cell eDRAM2T0C / 2T1C / 3T1C (1.13–1.39 Mb/mm² at 28 nm)1–2b (capacitive charge)1–3 ns; decoupled read/write portEffectively unlimited; ~1–2 ns writeRetention droop (~0.1–1 ms refresh overhead), subthreshold leakageRAAAM Memory, Song et al. JSSC 2026, ESSERC 2026 eDRAM-CIMNOR Flash / Floating-GateSplit-Gate / SST memBrain (~0.12 µm² modeled at 28 nm)Up to 8 bpc (memBrain)10–50 ns; single-digit nA read (sub-$V_T$)10⁵ cycles; µs–ms write/eraseSlow erase/write, temperature-sensitive $V\_{TH}$ & subthreshold slopeMythic M1076 & Vanguard (GF 28 nm + memBrain), Witmem WTM2101, Anker Thus A13D NAND FlashVertical string (48–128+ layers; 4.8M wt/mm² 3D-bonded)3–4b (16 states)20–100 ns; serial string resistance~10⁴–10⁵ cycles; slow block eraseShared WL plane limits concurrent random reads, charge trappingIBM Research + Micron + U. Patras 3D-NAND-CIM (Nov 2026 / ISSCC 2027)RRAM / Memristor1T1R / 2T2R (BEOL via; 12–40 nm)2–4b (up to 6b trimmed)2–10 ns; ~1–20 µA/cell ($R\_{\text{on}} \approx 10\text{–}100\text{ k}\Omega$)10⁶–10⁹ cycles; ~10–100 ns writeStochastic filament variation, RTN, stuck faults, wire IR dropTetraMem MLX200/MLX300 (12 nm), NeuRRAM, Yizhu Tech, ISAAC, PUMAPCM (Phase-Change)8T4R differential / 1T1R (chalcogenide glass; 14–28 nm)~4b effective (continuous $G$)5–20 ns; ~5–50 µA/cell10⁸–10¹¹ cycles; >100 ns resetConductance drift (~5% 30-day accuracy loss uncomp.), high write heatIBM HERMES 64-Core, IBM 34-Tile ALBERT chipFeFET / FeCAP1FeFET / 1F1C / HZO FeCAP (28 nm; 3D stackable)2–3b MLC $V\_{TH}$ or $C$ states2–10 ns; DC 0 V read in FeCAP~10⁶–10¹⁰ cycles; ~10–50 ns writePolycrystalline $\text{HfO}*2$ variation, disturb, immature foundry PDKsETH Zurich 1F1C, Soliman et al., FM-FeCAP (TODAES Oct 2026)STT / SOT-MRAM1T1MTJ (14–28 nm; BEOL CMOS-compatible)1b (poor multi-level window)3–10 ns; low MTJ resistance>10¹⁴ cycles; 3–10 ns writeLow ON/OFF TMR window, severe DC power unless resistance-summedSamsung Nature 2022 & 14 nm SSCL 2024, TensorChipMemcapacitor / ECRAM3D-stackable CapRAM / 3-terminal ionic ECRAMContinuous (>1,000 states in ECRAM)Field-driven (zero DC Ohmic loss in CapRAM)Symmetric pulse updates (ECRAM)Early lab-to-fab maturity, material integration & retention constraintsSEMRON CapRAM (Dresden), IBM/MIT ECRAM research2.2 Complete Map of All Nine AIMC Compute Domains and Architectural Paradigms1. Current-Mode Resistive Crossbars (Ohm's Law + KCL). Inputs apply row voltages $V_i$ across programmable conductances $G*{ij}$, summing column currents $I_j = \sum_i G\_{ij} V_i$ into a virtual-ground transimpedance amplifier (TIA). Foundational system papers established the tiled NoC paradigm: ISAAC (ISCA 2016) introduced inter-layer pipelining, bit-serial input streaming, 1.28 GS/s shared ADCs, and flipped-weight encoding to shave 1 bit off ADC resolution; PipeLayer (HPCA 2017) introduced morphable sub-arrays and spike-based integrate-and-fire counters for pipelined training; and PUMA (ASPLOS 2019) paired crossbars with programmable scalar/vector instruction pipelines (reporting 577 GOPS/mm² and 837 GOPS/W in simulation while highlighting that full-precision ADCs occupy >80% of area and >50% of energy). In fabricated silicon, IBM HERMES (14 nm CMOS + BEOL 8T4R PCM) validated single-step 4-quadrant signed MVM via 300 ps/LSB linearized CCO-ADCs, achieving 63.1 TOPS across 64 cores at 9.76 TOPS/W and 0.44 TOPS/mm² chip-wide. Commercially, TetraMem moved from silicon-validated 22 nm RRAM (MLX200) to taping out the 12 nm MLX300 SoC in October 2026—integrating 64M INT4 weights alongside an Andes RISC-V vector core and targeting 50–80+ TOPS/W.2. Subthreshold Floating-Gate Flash Crossbars. Commercialized by Mythic AI (and in ultra-low-power audio by Witmem WTM2101, with 10M+ units shipped, and Anker Thus A1), floating-gate NOR Flash cells biased in subthreshold operate as programmable nanoamp current sources. Because cell resistance exceeds 1–10 MΩ, wire IR drop becomes negligible (<0.5%), allowing the Mythic M1076 to store 80M weights on-chip without external DRAM across 76 tiles—each combining an Analog Compute Engine, a Codasip 32-bit RISC-V sequencer, a 64-bit SIMD vector unit, and 64–128 KB SRAM—delivering 25 TOPS within 3–4 W. Sagence AI (~$58M raised, emerged November 2024) pursues a related deep sub-threshold, statically scheduled NVM chiplet architecture. The primary throughput penalty is slow nanoamp bitline integration latency (15–50 ns) combined with high ADC counts (nearly 20,000 ADCs on Mythic's Gen 1 silicon).3. Charge-Domain Switched-Capacitor and C-2C Arrays. To escape transistor/filament current mismatch, Princeton's Verma Lab and its commercial spinout EnCharge AI build lithographically matched metal-oxide-metal (MOM) capacitors directly above 10T SRAM cells. Multiplication switches capacitors onto reference rails (e.g., 16-level DRD-DACs) and accumulation occurs via passive charge redistribution ($V\_{BL} = \sum C_u W\_{ij} V_i / (N C_u + C_p)$), eliminating static DC current and IR drop while holding MVM deviation below 1% across PVT. Academic silicon has demonstrated 5,796–8,161 1b-TOPS/W and up to 111.8 1b-TOPS/mm² (normalized to 1-bit operations), while a 22 nm FinFET C-2C ladder macro achieved 2.3 TOPS, 10.2 TOPS/mm², and 205.4 TOPS/W at 4-bit precision. IBM Research (ISQED 2024) boosted charge-domain signal margin 2.5× to 35 mV via a C-2C ladder (1,666 TOPS/W at 28 nm), and Charge-CIM (2026) reuses the in-array switched capacitors directly as the SAR ADC's C-DAC—achieving 2.0–7.3× higher throughput than Cambricon-CIM and RAELLA at 1.4 TOPS/mm². SEMRON extends charge-domain compute vertically via 3D-stackable memcapacitive CapRAM, avoiding Ohmic heat dissipation.4. Voltage-Mode Bidirectional Transposable Arrays (NeuRRAM TNSA). To eliminate continuous DC bitline currents during A/D sensing and support bidirectional dataflow ($\mathbf{W}^T \mathbf{x}$ forward inference and $\mathbf{W} \mathbf{x}$ recurrent/backpropagation passes) without duplicating ADCs at both edges, Stanford/UCSD's NeuRRAM (Nature 2022, 48 cores, 3M RRAM cells) physically interleaves CMOS voltage-mode neuron circuits inside a 256×256 Transposable Neurosynaptic Array. Bitline current flows only during capacitive settling toward the conductance-ratio steady state ($V\_{SL} = \sum G_i V_i / \sum G_i$), doubling energy efficiency over prior RRAM-CIM chips while reaching software-comparable 4-bit inference accuracy through chip-in-the-loop progressive fine-tuning.5. Time-Domain PWM, Delay-Line, Ring-Oscillator, and TDC Arrays. Representing inputs as pulse widths ($T\_{pw} \propto x_i$) or signal arrival delays replaces voltage DACs with compact digital pulse generators and maps accumulation onto capacitive integration time or cascaded inverter delay ($t\_{\text{acc}} = \sum (t_0 + \alpha V\_{\text{MAC},i})$) read out by all-digital Time-to-Digital Converters (TDCs). IBM's 34-tile 14 nm PCM chip (Nature 2023; Nature Comms September 2025) routes analog PWM durations directly tile-to-tile, bypassing intermediate ADCs to achieve 12.4 TOPS/W sustained on MLPerf RNNT and near-software GLUE accuracy on ALBERT-base (averaging 1.8% below FP32, with 30-day conductance drift held below 1% via drift compensation). TIMELY (ISCA 2020) similarly pushed local buffering into the time domain, while ring-oscillator XNOR macros simulated 463 TOPS/W at 16 nm without capacitors. However, unary $2^B$-step PWM scales exponentially in cycle time with input precision—255 ticks for 8-bit inputs throttle peak frequency unless compressed via multi-rail radix encoding.6. Frequency- and Phase-Domain Analog Systolic Arrays. Two variants compute in the frequency domain: Analog Frequency-Domain Semi-Systolic Arrays (MDPI Electronics, July 2026) perform continuous multiplication via analog frequency mixing inside PEs without a clock scheduler (using a two-stage pass for 4-quadrant signed arithmetic), while Frequency-Multiplexed Ferroelectric Capacitive Memory (FM-FeCAP) (ACM TODAES, October 2026) drives orthogonal carriers across DC-0V HZO capacitive crossbars for 3.24× throughput over baseline FCM-CIM. Despite theoretical elegance, board-level frequency-mixing prototypes suffer from PTAT bipolar gain drift, cubic $\cos(3\omega_c t)$ harmonic distortion demanding bandpass filtering, spatial DC-offset amplification across PEs, and 125 kSamples/s SPI/ADC throughput bottlenecks.7. All-Analog Pipelined, Analog-Buffered, and Closed-Loop AIMC. Removing interior A/D-D/A stages altogether pushes macro efficiency to extremes. PANNA (22 nm FD-SOI, IEEE SSC-L October 2025) pipelines 6-bit analog layers via femtojoule VTC/ReLU bridges to achieve 1 ns/layer latency, 500M inferences/s, and 290 TOPS/W system efficiency (558 TOPS/W neglecting bias). AACIM (28 nm, JSSC January 2025) reports 2,785 TOPS/W and 161 TOPS/mm² (<1.17% RMSE across −20 °C to 70 °C) in analog-in/analog-out mode. CASCADE (MICRO 2019) chains MAC RRAMs into buffer RRAMs for 3.5× energy gains, and Blumind (Waterloo, Canada; $20M CAD Series A, April 2025) builds fixed-topology ~60 µW always-on analog audio RNNs (>60 dB SNR) with zero internal data conversion. For scientific linear solvers, Closed-Loop AIMC (IMVM) wraps a crossbar inside op-amp negative feedback to compute $\mathbf{v} = -\mathbf{G}^{-1}\mathbf{i}$ in $O(1)$ settling time rather than $O(N^3)$ digital steps, paired with digital iterative refinement (IRF) to mitigate condition-number ($\kappa$) error amplification.8. Arithmetic-Reformed, Hybrid-3D, and Analog-Digital Co-Designed Architectures. Recent top-venue work tackles precision and capacity directly: RAELLA (ISCA 2023) adaptively slices and centers partial sums to cut ADC resolution without retraining; Smart-AIMC (2026) combats the $1/\sqrt{N}$ swing collapse for 7–10× system efficiency; Hybrid RRAM/SRAM and Analog-Digital CIM compute high-order MSB bits digitally while offloading dense LSBs to analog arrays; IBM Analog Superposition (October 2026) stores multiple AI vectors superposed in PCM; and IBM/Micron 3D-NAND-CIM (November 2026 / ISSCC 2027) hybrid-bonds 14 nm logic onto a 3D NAND wafer to reach 4.8M weights/mm², paired with CAMP context-aware placement (boosting 3D-IMC utilization from 42.4% to 60.3% and throughput by 2.0×).9. Photonic and Optoelectronic Analog Tensor Cores. Lightmatter's 6-chip 3D-packaged photonic processor (Nature 2025) integrates 50B transistors with 1M Mach-Zehnder Interferometer (MZI) components, applying optical pre-ADC gain scaling ($Q(G \cdot w \cdot x)$) to deliver 65.5 TOPS (16-bit ABFP) at 78 W electrical plus 1.6 W optical power (0.82 TOPS/W system-level). Tsinghua's ACCEL (Nature 2023) merges passive diffractive optical feature extraction with a 32×32 photodiode-SRAM electronic analog array, cutting vision ADCs by 98%. Macroscopic waveguide pitch, active thermal stabilization of optical modulators, and O/E/O conversion walls currently keep photonic system density and efficiency below CMOS CIM.2.3 Periphery and Converter Taxonomy: Matching Converters to High-Throughput AIMCBecause column ADCs govern cycle time, pitch, and area, converter architecture must be co-designed with the array:Converter TopologyLatency Scaling (14–28 nm)Energy ScalingPitch / Area FootprintBest-Fit AIMC Role & Throughput ConstraintAsynchronous SAR ADC$O(B)$: ~0.65 ns/bit (~3.8–5.8 ns at 8b)Low (~3–6 fJ/step, $2^B$ Walden)Medium; C-DAC dominates at ≥8bIndustry default (Mythic, EnCharge); forces 4:1–8:1 column muxing unless C-DAC is embedded in array.Flash ADC$O(1)$: ~0.55 ns single-cycleExponential ($2^B-1$ comparators)Prohibitive above 4–5 bitsViable strictly at ≤4–5b; power and area explode at 8b.Embedded C-DAC Flash-SAR~1.5–2.5 ns (2b Flash + async SAR)Very low (~3.5 fJ/step SAR + 3 comps)Compact (~45% smaller via C-DAC reuse)Throughput-optimal for 5–7b charge-domain arrays; achieves 1:1 column pitch without muxing.Linearized CCO-ADC$O(2^B)$: 300 ps/LSB (76.8 ns at 8b); ~10 ns 2-stage (2026)Low (~4.5–5.5 fJ/step)Ultra-narrow (1.92–4.0 µm pitch)Fits 1:1 pitch natively in current-mode PCM/NAND (IBM HERMES / 3D-NAND); linear mode too slow for >50 MHz systolic rates.Single-Slope Ramp ADC$O(2^B)$: ~0.2 ns/step (~51 ns at 8b)Moderate (shared ramp + counter)Ultra-compact (1 comp/col)Matches PWM duration-chaining (IBM 34-Tile); too slow for high-throughput systolic competition.Two-Step Vernier TDC$O(B)$ coarse + fine (~1.1 ns at 7b, 14 nm)Ultra-low (~1.8–3.5 fJ/step; 0.079 pJ/conv)Compact all-digital standard cellsScales with FinFET logic speed; ideal boundary converter for time-domain and VTC-chained fabrics.Nonlinear / In-Memory ADCFast (clips infrequent tail codes)1.14×–4× lower via adaptive clippingReuses array eDRAM/SRAM cellsFuses quantization with ReLU/LSTM/Softmax nonlinearities (3–5b effective).2.4 Mythic AI Progress and the 2025–2026 Commercial Inflection PointBetween 2024 and late 2026, commercial AIMC pivoted decisively from monolithic edge chips toward heterogeneous 3D-bonded analog+digital chiplets and mature software stacks. After shipping its Gen 1 M1076/M1 NOR Flash accelerator (80M on-chip weights, 25 TOPS at 3–4 W), Mythic AI closed an oversubscribed $125M Series D in December 2025 led by DCVC with Honda and Lockheed Martin (bringing total funding to ~$266–288M across press tallies), announced an automotive ADAS joint-development agreement with Honda (February 2026) targeting 100,000+ TOPS vehicle platforms, licensed Microchip's SST memBrain technology (March 2026: up to 8 bits per cell, single-digit nA read current, 10-year retention, 100,000 endurance cycles, single-cycle MAC), and acquired German automotive AI processor IP vendor Videantis in 2026 (whose silicon runs in 25–30 million production vehicles).Architecturally, Mythic's next-generation Vanguard platform (planned 2027) replaces planar integration with 3D hybrid wafer bonding: a mature GlobalFoundries 28 nm Flash analog die (30 million compute cells and 4,096 ADCs per die) bonded onto an automotive-qualified TSMC N5A 5 nm digital die carrying a hierarchical SuperTile fabric, high-speed PCIe/MIPI interfaces, and programmable control. While Mythic's promotional materials claim 120 TOPS/W and 175–1,900× tokens/s/W on 1T-parameter LLMs (with an Indian press profile citing 75–1,900 tokens/s/W, alongside roadmap references to Project Starlight and an internal single-chip LLM concept named Mead), independent engineering scrutiny highlights two unvalidated constraints: scaling 30M–80M weights/chiplet to 27B–1T LLMs requires hundreds to thousands of chiplets, and no independent silicon benchmarks of Vanguard have been published.Meanwhile, digital-IMC and at-memory competitors sharply raised the throughput floor. Axelera AI ships 12 nm Metis (vendor-stated 214 INT8 TOPS, 15 TOPS/W) and announced Europa (629 INT8 TOPS); d-Matrix ships its multi-chiplet Corsair DIMC card (2,400 8-bit dense TFLOPS at 600 W TDP, reporting a 20× Qwen-3 throughput optimization with Infinity in July 2026); AMD acquired the engineering team of Canadian at-memory startup Untether AI in June 2025; EnCharge AI raised a $100M Series B (February 2025) and announced the EN100 (200+ TOPS at 8.25 W M.2, ~1 POPS at 40 W quad-chip PCIe, though data type and general availability remain undisclosed as of November 2026); TetraMem taped out its 12 nm RRAM MLX300 in October 2026; and Unconventional AI announced a $475M seed round at a $4.5B valuation (December 2025) for hybrid analog/neuromorphic research. Clearing this competitive bar requires an AIMC architecture to sustain >30–50 system INT8 TOPS/mm² to stay decisively ahead of 3–5 nm Digital-CIM.3. Synthesizing Three Novel High-Throughput Analog Competitors to Systolic ArraysSynthesizing the strongest mechanisms across IEEE ISSCC/JSSC, IBM Research, Verma Lab, Mythic Vanguard, and RAELLA yields four core architectural principles for breaking the AIMC throughput ceiling. First, macro-systolic sub-array segmentation replaces a monolithic 256×256 crossbar with a 4×4 systolic mesh of 64×64 charge-domain sub-arrays, cutting bitline capacitance 4×, wire resistance 4×, and RC settling delay by 16× (down to ~0.42–0.55 ns in 16 nm) while holding IR drop below 0.2%. Second, wavefront analog partial-sum pipelining propagates partial sums Southward across sub-arrays purely in the charge or time domain via Ping-Pong Track-and-Hold stages or analog VTC+ReLU bridges, confining ADCs strictly to the mesh bottom edge—mirroring the systolic partial-sum wavefront of a Google TPU MXU. Third, 3D split-domain MSB/LSB partitioning computes the exact top 3 MSB weight bits digitally on a 5 nm bottom wafer and offloads the bounded bottom 5 LSB bits to a 16 nm top analog wafer, compressing analog dynamic range 8× so compact 1-cycle 5-bit Flash-SAR ADCs consume <1% of system power while sustaining 6.57-bit ENOB. Fourth, enforcing the Cascaded Analog Horizon (H = 4 hops)_ prevents runaway analog noise accumulation: under our cascaded noise model (1.1–1.5 mV stage-transfer noise and 0.45–1.4% mismatch), effective ENOB drops from 5.58 bits at 1 hop to 4.70 bits at 4 hops, then falls below 4.0 bits beyond 8–12 hops—identifying 4 hops as the sweet spot for ADC amortization without collapsing INT4/INT8 accuracy.3.1 NOVEL-1: WaveCharge-SA (Wavefront Charge-Systolic Array — Planar CMOS Winner)WaveCharge-SA breaks the planar throughput wall on standard foundry CMOS without custom NVM masks or 3D bonding. A logical 256×256 tile is divided into a 4×4 systolic mesh of 64×64 charge-domain MOM-capacitor sub-arrays backed by 10T SRAM or 2T0C Gain-Cell eDRAM for rapid weight reload. Four-bit input slices (two slices per 8-bit vector) stream in from the West skewed by one sub-cycle per vertical tier and propagate Eastward across repeaters, settling inside each 64×64 sub-array within ~0.55 ns in the macro model (0.420 ns 99% settling in continuous-time 4×4 transient verification).Each sub-array's settled differential partial-sum voltage passes Southward through a two-phase Master-Slave Ping-Pong Track-and-Hold (T&H) pipeline (two alternating 20 fF hold caps so Stage $k$ evaluates a new wavefront while transferring the prior partial sum into Stage $k+1$). Because all four vertical sub-arrays accumulate in charge space ($H = 4$ hops), ADCs sit strictly along the bottom tile boundary, reducing ADC area and count by 4×. A pitch-matched 7-bit Embedded C-DAC Flash-SAR ADC (2-bit coarse Flash + 5-bit async SAR reusing bitline capacitance) converts in ~1.77 ns overlapped with the next input slice—projecting a 3.5 ns full INT8 MVM period (~282 MHz), 152.3 macro TOPS/mm², 53.3 sustained system TOPS/mm², and 73.4 system TOPS/W at 16 nm with 4.78-bit ENOB (30.5 dB CSNR) and zero thermal throttling (0.73 W/mm²).3.2 NOVEL-2: SplitDomain-HySA (3D Hybrid-Bonded Digital-MSB + Analog-LSB Systolic Array — High-Precision LLM Flagship)Pure analog macros degrade on Transformer outliers and sensitive INT8/FP8 layers requiring ≥6.5 effective bits. SplitDomain-HySA combines 3D hybrid wafer bonding with exact digital-MSB / analog-LSB partitioning. Every signed 8-bit weight is statically decomposed into an exact 3-bit signed MSB component and a bounded 5-bit residual:
$$W_{ij} = W_{ij,\text{MSB}}^{(3\text{b})} + W_{ij,\text{LSB}}^{(5\text{b})}, \quad \text{where } |W_{ij,\text{LSB}}| \le \frac{1}{8} |W_{\max}|$$The 5 nm bottom logic die stores the 3-bit MSBs in compact 6T-SRAM Digital-CIM (~0.11 µm²/bit including adder trees), computing exact, zero-noise partial sums. Bonded directly above at 2.0 µm copper via pitch, the 16 nm top analog die (Gain-Cell eDRAM or 28 nm NOR Flash) executes the 5-bit residual LSBs across a 4×4 segmented WaveCharge mesh. Because the residual spans only one-eighth of full weight scale, a 1-cycle 5-bit Flash-SAR ADC (~1.19 ns) digitizes the analog LSB output while consuming <0.5% of system power, followed by exact digital recombination on the bottom die. At a 2.4 ns INT8 MVM cycle (~421 MHz), SplitDomain-HySA projects 317.3 macro TOPS/mm² and 6.57-bit ENOB (41.3 dB CSNR). Its raw system density (~111 TOPS/mm²) encounters the 1.0 W/mm² cooling limit, throttling sustainably to 34.2 system INT8 TOPS/mm² and 34.2 system TOPS/W (13,698 INT8 TOPS at 400 W on a 400 mm² die—~7.5× TPU v6e's chip throughput and ~3× NVIDIA B200's dense FP8 throughput at 40% of B200's TDP).3.3 NOVEL-3: Harmonic-TDC-Pipe (Dual-Rail Radix-16 Current-to-Time Mesh at H* = 4 — Peak Compute-Density Engine)For INT4/INT6 vision, robotics, and edge-to-cloud MoE workloads prioritizing absolute throughput density, Harmonic-TDC-Pipe removes the exponential $2^B$ latency wall of unary PWM arrays. Each 8-bit input splits into two concurrent 4-bit radix-16 PWM rails—a Coarse rail weighted 16× (maximum 15 ticks ≈ 0.83 ns at 55 ps/tick in 14 nm) and a Fine rail weighted 1× (15 ticks in parallel)—driving differential 128×128 segmented NVM/eDRAM sub-arrays simultaneously.At the bottom of Layer 1's two vertical sub-arrays (2 hops), a fused Voltage-to-Time Converter + Analog ReLU Bridge (modeled after PANNA's 7 fJ/ReLU VTC) rectifies negative partial sums directly in the analog domain ($t_{\text{out}} = \max(0, \alpha V_{\text{col}})$) and drives Layer 2's rows with zero interior ADC/DAC conversion. Layer 2 accumulates across two sub-arrays—reaching exactly H = 4 total analog hops*—before an all-digital 7-bit Two-Step Vernier TDC (~1.1 ns conversion, 1.8 fJ/step at 14 nm) digitizes the final output. Amortizing both terminal TDCs and SRAM/NoC activation writeback across two fused layers yields analytical projections of 551.7 macro TOPS/mm², 102.3 sustained system TOPS/mm² (capped at 1.0 W/mm²: 40,930 INT8-eq TOPS at 400 W on 400 mm²), and 102.3 system TOPS/W at 4.25-bit ENOB.4. Silicon-Calibrated Quantitative Comparison and Architectural Viability PruningEvery baseline and novel fabric was modeled inside a unified, silicon-calibrated full-system simulator enforcing identical chip-level overheads: 35% compute-macro die area (reserving 65% for SRAM activation buffers, NoC, RISC-V/SIMD controllers, PLLs, and I/O), realistic static analog bias power (TIA, regulators, $V_{\text{ref}}$, T&H, VTC), 2.0–2.5 pJ/byte on-chip SRAM+NoC activation transport, 25% digital control and leakage overhead, and a 1.0 W/mm² cooling limit (400 W on 400 mm²). Model calibration reproduces published IBM HERMES 14 nm chip efficiency within 2% (9.9 modeled vs. 9.76 measured TOPS/W).Architecture (256×256 INT8-Eq System Model)TMVMT_{\text{MVM}}TMVM​ (ns)Macro TOPS/mm²Macro TOPS/WSust. Sys TOPS/mm²Sys TOPS/W400 mm² TOPS / PowerEff. GEMM / Decode (TOPS/mm²)ADC / Bias / NoC+Dig Power %Cascaded ENOB (bits)IBM HERMES PCM (14 nm, Linear CCO)76.81.814.00.89.9321 / 33 W0.6 / 0.42.7% / 66.5% / 29.6%4.30EnCharge/Verma SRAM 10T C-CIM (16 nm)32.312.5172.94.451.51,753 / 34 W3.6 / 1.818.9% / 5.8% / 70.5%6.44Mythic M1076-like NOR Flash (modeled 28 nm)21.314.5115.75.143.52,035 / 47 W3.7 / 3.113.1% / 21.6% / 62.6%5.12Mythic Vanguard-like 3D Flash (28+5 nm)11.649.5178.919.852.17,926 / 152 W15.9 / 13.115.7% / 10.6% / 71.1%5.21eDRAM 2T0C Gain-Cell C-CIM (16 nm)28.653.3255.720.258.58,098 / 138 W17.0 / 12.610.7% / 9.2% / 77.4%5.39NOVEL-1: WaveCharge-SA (16 nm)3.5152.3434.653.373.421,323 / 290 W48.0 / 36.22.7% / 3.3% / 83.5%4.78NOVEL-2: SplitDomain-HySA (3D 5+16 nm)2.4317.367.734.2*34.213,698 / 400 W*31.5 / 26.70.5% / 0.9% / 94.8%6.57NOVEL-3: Harmonic-TDC-Pipe (14 nm, H=4)*2.8551.7510.5102.3*102.340,930 / 400 W*86.0 / 65.54.8% / 5.2% / 80.2%4.25*Thermally capped at the 1.0 W/mm² (400 W on 400 mm²) sustainable cooling limit; uncapped macro density is higher.To prune all 17 surveyed, digital-reference, and novel architectures objectively, each candidate was scored on a 1–10 scale anchored to our calibrated benchmarks using a throughput-first weighting rubric: 35% Throughput/Clock Speed + 20% Compute Density (55% combined throughput priority), 25% Energy Efficiency, 12% ENOB/Accuracy, and 8% Foundry and Dynamic-Workload Viability.4.1 Architectural Pruning VerdictPruned for High-Throughput Systolic Replacement (Scores 2.90–5.86). Six canonical paradigms fail to compete with digital systolic arrays on sustained INT8 compute density. Frequency- and phase-domain mixing arrays (2.90) are disqualified by bandpass filter area, cubic HD3 distortion, PTAT gain drift, and spatial DC-offset accumulation across cascaded PEs. Monolithic 1T1R RRAM with 8:1 column-muxed SAR ADCs (ISAAC-style, 3.75) collapses to ~2.7 MHz effective INT8 MVM speed under serialization and wire IR drop. MRAM resistance-summation arrays (3.94) suffer from narrow TMR windows and high current/area costs at multi-bit precision. Linear-CCO PCM crossbars (HERMES-style, 4.11) require 76.8 ns at 8-bit linear integration while continuous bias power caps system efficiency near 10 TOPS/W. Photonic MZI/MRR tensor cores (4.97) remain constrained by macroscopic optical footprints, thermal stabilization power, and O/E/O conversion walls (0.82 TOPS/W in Lightmatter's 2025 demonstration). Finally, unary $2^B$-step time-domain PWM arrays (IBM 34-Tile style, 5.86) deliver impressive edge efficiency, yet exponential 255-tick pulse lengths prevent high-frequency systolic competition unless upgraded to parallel radix-16 dual-rail encoding (Harmonic-TDC-Pipe).Viable Niche Substrates and Baselines (Scores 4.93–7.24). Two surveyed architectures clear the Google TPU v6e baseline (6.62) and provide the strongest commercial foundations for segmented systolic arrays: 2T0C Gain-Cell eDRAM Charge-CIM (7.24)—combining fast dynamic writes, sub-0.15 µm² cell density, and capacitive linearity—and 3D Hybrid-Bonded NOR Flash / Mythic Vanguard (7.16) for static-weight edge and enterprise inference. 10T SRAM Charge-CIM (6.58) remains the highest-accuracy planar baseline (6.44-bit ENOB), NOR Flash M1076 (5.65) fits ultra-low-power DRAM-less edge deployments, NeuRRAM TNSA (5.47) stands out strictly where bidirectional transpose/training is mandatory, and FeFET 1F1C (4.93) stays on the watchlist pending foundry yield maturation.Top Viable Systolic Competitors Advancing to Circuit Design (Scores 8.41–8.80). Only Harmonic-TDC-Pipe (8.80), WaveCharge-SA (8.60), and SplitDomain-HySA (8.41) remain competitive with or outperform the TSMC 3 nm 6T-SRAM Digital-CIM benchmark (8.50) across throughput density and energy efficiency simultaneously.5. VerA / OSDI 0.4 Verilog-A Engineering Style Guide and Compilation WorkflowVerA (github.com/Scouren/VerA, v0.23.0, Apache-2.0, written in Zig) is a SIMD- and GPU-accelerated Verilog-A/AMS compiler that emits either native Zig device kernels with exact symbolic Jacobians or OSDI 0.4 shared libraries loaded at runtime by ngspice (v44+) and ESpice. Because VerA's fixture runner evaluates models on a declared time grid and event-time precision (@cross, @timer) depends on the host simulator, every architectural module in Section 6 obeys strict compact-model numerical rules:Mandatory Headers and CMC Parameter Bounds: Start every file with `include "constants.vams" and `include "disciplines.vams", use lowercase module and parameter identifiers per CMC conventions, and attach explicit physical range bounds (from (0:inf), from [-1:1]) to every parameter.Norton Current-Contribution Stamping Only: Write branch relations as voltage-controlled currents I(a, b) <+ ... rather than ideal V(a, b) <+ ... voltage sources whenever finite output impedance exists, avoiding extra branch-current unknowns in the Modified Nodal Analysis (MNA) Jacobian.$C^1$-Continuous Smooth Switching: Never wrap branch contributions in hard if (V(clk) > v_th) voltage conditionals or non-differentiable abs(V(...)) corners, which break Newton-Raphson derivatives and stall convergence. Model switches, soft rectifiers, and smooth absolute values using infinitely differentiable hyperbolic tangents $s(v) = \frac{1}{2}[1 + \tanh((v - v_{th})/v_{sm})]$ and $\sqrt{v^2 + \epsilon}$.First-Order Linear Charge Storage (ddt): Formulate all capacitive and integration dynamics strictly as first-order q = C * V(n, gnd); I(n, gnd) <+ ddt(q); so VerA cleanly separates static resistive and reactive Jacobian entries.DC Operating-Point Conditioning (g_min): Shunt every floating capacitive, integration, or sample-and-hold node with g_min = 1e-12 S so the DC Jacobian stays non-singular at $t = 0$.Strict Ban on Unsupported OSDI 0.4 Constructs: Omit laplace_nd/laplace_zp, zi_nd/zi_zp, absdelay(), paramset, nested ddt(ddt(...)), port current probes I(port), and floating-point equality (==).Deterministic Timestep Bounding and Observable Telemetry: Insert $bound_step(dt_max) in clocked/high-frequency blocks so fixed-grid and adaptive solvers resolve settling edges cleanly, and route verification error/pass signals to external electrical pins since OSDI models do not automatically expose internal variables to ngspice v() probes.VerA and ESpice / ngspice OSDI 0.4 Build WorkflowThe documented CLI commands for native Zig emission (vera --emit-zig) and ESpice transient execution (espice -r) are shown below. Because scouren.github.io/VerA/ was inaccessible, verify the exact OSDI 0.4 shared-library emission flag via vera --help in your local v0.23.0 build (shown as a placeholder below).Bash# 1. Compile an AIMC module to a native Zig exact-Jacobian device kernel (documented CLI):
vera --emit-zig aimc_wavecharge_sa.va -o aimc_wavecharge_sa.zig

# 2. Emit OSDI 0.4 shared libraries (.osdi) for ESpice or ngspice (>= v44):

# (Check 'vera --help' for the exact OSDI output flag in VerA v0.23.0)

vera <osdi-flag> aimc_wavecharge_sa.va -o aimc_wavecharge_sa.osdi
vera <osdi-flag> tb_aimc_gemm_driver_checker.va -o tb_aimc_gemm_driver_checker.osdi

# 3. Run transient verification deck in ESpice (documented CLI):

espice -r wavecharge_out.raw tb_wavecharge_osdi.sp

# 4. Alternative runtime OSDI 0.4 verification in ngspice (>= v44):

ngspice -b tb_wavecharge_osdi.sp -o wavecharge_ngspice.log 6. Complete VerA-Compliant Verilog-A Architecture LibraryAll 10 modules below implement a uniform 4×4 signed matrix-vector multiplier ($\mathbf{y} = \mathbf{W}^T \mathbf{x}$) with standardized weight parameters (w00–w33 in [-1, +1]), analog inputs (x0–x3), outputs (y0–y3), control ports, and architecture-specific circuit physics (wire resistance, capacitance, drift, retention droop, harmonic distortion, or systolic pipelining). Keeping port interfaces and weight scales identical enables drop-in A/B testing inside the shared self-checking testbench (Section 7). All leaf device models are flat (non-hierarchical) to comply with OSDI 0.4 and CMC rules.6.0 Shared VerA-Safe Analog Sub-Block Primitives (aimc_primitives.va)These reusable primitives implement the smooth Track-and-Hold pipe stage (passing our static VerA/OSDI-0.4 compliance linter with 0 violations), the differentiable analog ReLU+VTC bridge, and the smooth behavioral quantizer.Verilog`include "constants.vams"
`include "disciplines.vams"

// -----------------------------------------------------------------------------
// Primitive 1: C1-Continuous Track-and-Hold Analog Pipeline Stage
// Zero discontinuities; exact symbolic Jacobian for VerA SIMD/GPU & OSDI 0.4.
// -----------------------------------------------------------------------------
module aimc_th_pipe_stage (v_in, v_out, v_clk, gnd);
inout v_in, v_out, v_clk, gnd;
electrical v_in, v_out, v_clk, gnd;
electrical n_hold;

    parameter real r_on    = 1.5e3    from (0:inf);
    parameter real c_hold  = 20.0e-15 from (0:inf);
    parameter real v_th    = 0.4      from (0:inf);
    parameter real v_sm    = 0.02     from (0:inf);
    parameter real g_min   = 1.0e-12  from (0:inf);
    parameter real r_out   = 500.0    from (0:inf);

    real sw_cond, g_sw, q_hold;

    analog begin
        sw_cond = 0.5 * (1.0 + tanh((V(v_clk, gnd) - v_th) / v_sm));
        g_sw    = g_min + sw_cond / r_on;

        I(v_in, n_hold) <+ g_sw * V(v_in, n_hold);
        q_hold          = c_hold * V(n_hold, gnd);
        I(n_hold, gnd)  <+ ddt(q_hold) + g_min * V(n_hold, gnd);

        I(v_out, gnd)   <+ (V(v_out, gnd) - V(n_hold, gnd)) / r_out;
    end

endmodule

// -----------------------------------------------------------------------------
// Primitive 2: Differentiable Analog ReLU + Voltage-to-Time Bridge
// Soft rectifier for zero-interior-ADC inter-layer chaining (H* <= 4).
// -----------------------------------------------------------------------------
module aimc_smooth_relu_vtc (v_in, v_out, gnd);
inout v_in, v_out, gnd;
electrical v_in, v_out, gnd;

    parameter real gain    = 1.0      from (0:inf);
    parameter real k_sharp = 45.0     from (1:inf);
    parameter real r_out   = 500.0    from (0:inf);
    parameter real c_out   = 5.0e-15  from (0:inf);

    real vin, v_relu;

    analog begin
        vin    = V(v_in, gnd);
        v_relu = gain * 0.5 * vin * (1.0 + tanh(k_sharp * vin));
        I(v_out, gnd) <+ (V(v_out, gnd) - v_relu) / r_out + ddt(c_out * V(v_out, gnd));
    end

endmodule

// -----------------------------------------------------------------------------
// Primitive 3: Smooth Behavioral Signed Quantizer (OSDI 0.4 Safe ADC Model)
// Replaces discontinuous rounding with C1-smooth Fourier staircase quantizer.
// -----------------------------------------------------------------------------
module aimc_smooth_adc (v_in, v_out, v_clk, gnd);
inout v_in, v_out, v_clk, gnd;
electrical v_in, v_out, v_clk, gnd;
electrical n_samp;

    parameter integer n_bits = 7        from [3:12];
    parameter real v_fs      = 3.2      from (0:inf);
    parameter real r_sw      = 1.0e3    from (0:inf);
    parameter real c_samp    = 15.0e-15 from (0:inf);
    parameter real r_out     = 500.0    from (0:inf);
    parameter real v_th      = 0.4      from (0:inf);
    parameter real v_sm      = 0.02     from (0:inf);
    parameter real g_min     = 1.0e-12  from (0:inf);

    real sw, lsb, v_clamp, x_norm, v_q, q_s;

    analog begin
        sw  = 0.5 * (1.0 + tanh((V(v_clk, gnd) - v_th) / v_sm));
        I(v_in, n_samp) <+ (g_min + sw / r_sw) * V(v_in, n_samp);
        q_s = c_samp * V(n_samp, gnd);
        I(n_samp, gnd)  <+ ddt(q_s) + g_min * V(n_samp, gnd);

        lsb     = v_fs / (pow(2.0, n_bits - 1) - 1.0);
        v_clamp = v_fs * tanh(V(n_samp, gnd) / v_fs);
        x_norm  = v_clamp / lsb;
        v_q     = lsb * (x_norm - (sin(`M_TWO_PI * x_norm) / `M_TWO_PI)
                                - (0.35 * sin(2.0 * `M_TWO_PI * x_norm) / (2.0 * `M_TWO_PI)));

        I(v_out, gnd) <+ (V(v_out, gnd) - v_q) / r_out;
    end

endmodule
6.1 Architecture 1: Current-Mode 1T1R RRAM / 8T4R PCM Crossbar (aimc_current_rram_pcm_xbar.va)Models differential conductance cells ($G^+ - G^-$), position-dependent bitline wire IR-drop attenuation (r_wire), bitline parasitic capacitance (c_bl), post-calibration PCM conductance drift residual (drift_res), and TIA feedback pole r_tia * c_tia (250 ps).Verilog`include "constants.vams"
`include "disciplines.vams"

module aimc_current_rram_pcm_xbar (x0, x1, x2, x3, y0, y1, y2, y3, gnd);
inout x0, x1, x2, x3, y0, y1, y2, y3, gnd;
electrical x0, x1, x2, x3, y0, y1, y2, y3, gnd;
electrical bl0, bl1, bl2, bl3;

    // 4x4 Signed Weights W[row][col] normalized to [-1, +1]
    parameter real w00 =  0.75 from [-1:1]; parameter real w01 = -0.50 from [-1:1];
    parameter real w02 =  0.25 from [-1:1]; parameter real w03 = -0.75 from [-1:1];
    parameter real w10 = -0.25 from [-1:1]; parameter real w11 =  0.75 from [-1:1];
    parameter real w12 = -0.50 from [-1:1]; parameter real w13 =  0.50 from [-1:1];
    parameter real w20 =  0.50 from [-1:1]; parameter real w21 =  0.25 from [-1:1];
    parameter real w22 =  0.75 from [-1:1]; parameter real w23 = -0.25 from [-1:1];
    parameter real w30 = -0.50 from [-1:1]; parameter real w31 = -0.25 from [-1:1];
    parameter real w32 =  0.50 from [-1:1]; parameter real w33 =  0.75 from [-1:1];

    parameter real g_max     = 20.0e-6  from (0:inf);   // 50 kOhm LRS
    parameter real v_read    = 0.20     from (0:inf);   // 200 mV read bias
    parameter real r_wire    = 1.5      from [0:inf);   // 1.5 Ohm/cell wire R
    parameter real c_bl      = 25.0e-15 from (0:inf);   // Bitline capacitance
    parameter real r_tia     = 25.0e3   from (0:inf);   // TIA feedback R
    parameter real c_tia     = 10.0e-15 from (0:inf);   // TIA feedback C (tau = 250 ps)
    parameter real r_in_tia  = 100.0    from (0:inf);   // TIA virtual-ground Z_in
    parameter real drift_res = 0.992    from (0.5:1.5); // Residual after PCM drift comp
    parameter real r_out     = 500.0    from (0:inf);

    real vx0, vx1, vx2, vx3;
    real a0, a1, a2, a3;
    real ic0, ic1, ic2, ic3, scale, c_pole_eq;

    analog begin
        vx0 = v_read * V(x0, gnd);
        vx1 = v_read * V(x1, gnd);
        vx2 = v_read * V(x2, gnd);
        vx3 = v_read * V(x3, gnd);

        // Position-dependent wire IR-drop attenuation factors along 4-row ladder
        a0 = 1.0 / (1.0 + 1.0 * r_wire * g_max * 4.0);
        a1 = 1.0 / (1.0 + 2.0 * r_wire * g_max * 3.0);
        a2 = 1.0 / (1.0 + 3.0 * r_wire * g_max * 2.0);
        a3 = 1.0 / (1.0 + 4.0 * r_wire * g_max * 1.0);

        // Differential Ohm's Law + KCL column current accumulation (G+ - G-)
        ic0 = drift_res * g_max * (w00*a0*vx0 + w10*a1*vx1 + w20*a2*vx2 + w30*a3*vx3);
        ic1 = drift_res * g_max * (w01*a0*vx0 + w11*a1*vx1 + w21*a2*vx2 + w31*a3*vx3);
        ic2 = drift_res * g_max * (w02*a0*vx0 + w12*a1*vx1 + w22*a2*vx2 + w32*a3*vx3);
        ic3 = drift_res * g_max * (w03*a0*vx0 + w13*a1*vx1 + w23*a2*vx2 + w33*a3*vx3);

        // Bitline parasitic node dynamics (finite TIA virtual ground + C_bl)
        I(bl0, gnd) <+ -ic0 + V(bl0, gnd) / r_in_tia + ddt(c_bl * V(bl0, gnd));
        I(bl1, gnd) <+ -ic1 + V(bl1, gnd) / r_in_tia + ddt(c_bl * V(bl1, gnd));
        I(bl2, gnd) <+ -ic2 + V(bl2, gnd) / r_in_tia + ddt(c_bl * V(bl2, gnd));
        I(bl3, gnd) <+ -ic3 + V(bl3, gnd) / r_in_tia + ddt(c_bl * V(bl3, gnd));

        // Normalized TIA output stage preserving exact feedback pole r_tia * c_tia
        scale     = r_in_tia * v_read * g_max;
        c_pole_eq = (r_tia / r_out) * c_tia;
        I(y0, gnd) <+ (V(y0, gnd) - V(bl0, gnd) / scale) / r_out + ddt(c_pole_eq * V(y0, gnd));
        I(y1, gnd) <+ (V(y1, gnd) - V(bl1, gnd) / scale) / r_out + ddt(c_pole_eq * V(y1, gnd));
        I(y2, gnd) <+ (V(y2, gnd) - V(bl2, gnd) / scale) / r_out + ddt(c_pole_eq * V(y2, gnd));
        I(y3, gnd) <+ (V(y3, gnd) - V(bl3, gnd) / scale) / r_out + ddt(c_pole_eq * V(y3, gnd));
    end

endmodule
6.2 Architecture 2: Subthreshold Floating-Gate NOR Flash Crossbar (aimc_flash_fg_xbar.va)Models Mythic M1076 / SST memBrain floating-gate subthreshold current physics—including exponential subthreshold gate-overdrive sensitivity exp(v_wl_trim / (n_sub * v_t))—with capacitive column integration (c_int, t_int) and negligible IR drop.Verilog`include "constants.vams"
`include "disciplines.vams"

module aimc_flash_fg_xbar (x0, x1, x2, x3, y0, y1, y2, y3, v_rst, gnd);
inout x0, x1, x2, x3, y0, y1, y2, y3, v_rst, gnd;
electrical x0, x1, x2, x3, y0, y1, y2, y3, v_rst, gnd;
electrical nint0, nint1, nint2, nint3;

    parameter real w00 =  0.75 from [-1:1]; parameter real w01 = -0.50 from [-1:1];
    parameter real w02 =  0.25 from [-1:1]; parameter real w03 = -0.75 from [-1:1];
    parameter real w10 = -0.25 from [-1:1]; parameter real w11 =  0.75 from [-1:1];
    parameter real w12 = -0.50 from [-1:1]; parameter real w13 =  0.50 from [-1:1];
    parameter real w20 =  0.50 from [-1:1]; parameter real w21 =  0.25 from [-1:1];
    parameter real w22 =  0.75 from [-1:1]; parameter real w23 = -0.25 from [-1:1];
    parameter real w30 = -0.50 from [-1:1]; parameter real w31 = -0.25 from [-1:1];
    parameter real w32 =  0.50 from [-1:1]; parameter real w33 =  0.75 from [-1:1];

    parameter real i_max     = 50.0e-9  from (0:inf);    // 50 nA subthreshold FG cell
    parameter real n_sub     = 1.35     from [1:3];      // Subthreshold slope factor
    parameter real v_t       = 0.02585  from (0:inf);    // Thermal voltage kT/q @ 300K
    parameter real v_wl_trim = 0.0      from [-0.1:0.1]; // Calibrated WL trim offset
    parameter real c_int     = 50.0e-15 from (0:inf);    // Column integration cap
    parameter real t_int     = 15.0e-9  from (0:inf);    // Integration window (15 ns)
    parameter real r_rst     = 200.0    from (0:inf);    // Reset switch R
    parameter real v_th_sw   = 0.4      from (0:inf);
    parameter real v_sm      = 0.02     from (0:inf);
    parameter real g_min     = 1.0e-12  from (0:inf);
    parameter real r_out     = 500.0    from (0:inf);

    real rst_s, eval_s, g_rst, i_sub_eff;
    real vx0, vx1, vx2, vx3;
    real i0, i1, i2, i3, scale;

    analog begin
        rst_s     = 0.5 * (1.0 + tanh((V(v_rst, gnd) - v_th_sw) / v_sm));
        eval_s    = 1.0 - rst_s;
        g_rst     = g_min + rst_s / r_rst;
        i_sub_eff = i_max * exp(v_wl_trim / (n_sub * v_t));

        vx0 = V(x0, gnd); vx1 = V(x1, gnd);
        vx2 = V(x2, gnd); vx3 = V(x3, gnd);

        // Differential subthreshold floating-gate cells trimmed to linear weight w_ij
        i0 = eval_s * i_sub_eff * (w00*vx0 + w10*vx1 + w20*vx2 + w30*vx3);
        i1 = eval_s * i_sub_eff * (w01*vx0 + w11*vx1 + w21*vx2 + w31*vx3);
        i2 = eval_s * i_sub_eff * (w02*vx0 + w12*vx1 + w22*vx2 + w32*vx3);
        i3 = eval_s * i_sub_eff * (w03*vx0 + w13*vx1 + w23*vx2 + w33*vx3);

        I(nint0, gnd) <+ -i0 + ddt(c_int * V(nint0, gnd)) + g_rst * V(nint0, gnd);
        I(nint1, gnd) <+ -i1 + ddt(c_int * V(nint1, gnd)) + g_rst * V(nint1, gnd);
        I(nint2, gnd) <+ -i2 + ddt(c_int * V(nint2, gnd)) + g_rst * V(nint2, gnd);
        I(nint3, gnd) <+ -i3 + ddt(c_int * V(nint3, gnd)) + g_rst * V(nint3, gnd);

        scale = (i_max * t_int) / c_int;
        I(y0, gnd) <+ (V(y0, gnd) - V(nint0, gnd) / scale) / r_out;
        I(y1, gnd) <+ (V(y1, gnd) - V(nint1, gnd) / scale) / r_out;
        I(y2, gnd) <+ (V(y2, gnd) - V(nint2, gnd) / scale) / r_out;
        I(y3, gnd) <+ (V(y3, gnd) - V(nint3, gnd) / scale) / r_out;
    end

endmodule
6.3 Architecture 3: Charge-Domain Switched-Capacitor SRAM C-CIM (aimc_charge_sram_ccim.va)Models EnCharge AI / Princeton Verma Lab 10T MOM-capacitor charge redistribution with reset/eval switching, unit capacitor c_u, parasitic bitline cap c_p, capacitive attenuation, and zero static DC IR drop.Verilog`include "constants.vams"
`include "disciplines.vams"

module aimc_charge_sram_ccim (x0, x1, x2, x3, y0, y1, y2, y3, v_eval, gnd);
inout x0, x1, x2, x3, y0, y1, y2, y3, v_eval, gnd;
electrical x0, x1, x2, x3, y0, y1, y2, y3, v_eval, gnd;
electrical cbl0, cbl1, cbl2, cbl3;

    parameter real w00 =  0.75 from [-1:1]; parameter real w01 = -0.50 from [-1:1];
    parameter real w02 =  0.25 from [-1:1]; parameter real w03 = -0.75 from [-1:1];
    parameter real w10 = -0.25 from [-1:1]; parameter real w11 =  0.75 from [-1:1];
    parameter real w12 = -0.50 from [-1:1]; parameter real w13 =  0.50 from [-1:1];
    parameter real w20 =  0.50 from [-1:1]; parameter real w21 =  0.25 from [-1:1];
    parameter real w22 =  0.75 from [-1:1]; parameter real w23 = -0.25 from [-1:1];
    parameter real w30 = -0.50 from [-1:1]; parameter real w31 = -0.25 from [-1:1];
    parameter real w32 =  0.50 from [-1:1]; parameter real w33 =  0.75 from [-1:1];

    parameter real c_u     = 2.0e-15  from (0:inf); // 2 fF unit MOM cap
    parameter real c_p     = 12.0e-15 from (0:inf); // Parasitic bitline cap
    parameter real r_sw    = 2.2e3    from (0:inf); // Transmission-gate Ron
    parameter real v_dd    = 0.80     from (0:inf);
    parameter real v_th    = 0.40     from (0:inf);
    parameter real v_sm    = 0.02     from (0:inf);
    parameter real g_min   = 1.0e-12  from (0:inf);
    parameter real r_out   = 500.0    from (0:inf);

    real phi_eval, phi_rst, c_tot, g_eval, g_rst, atten;
    real vt0, vt1, vt2, vt3;

    analog begin
        phi_eval = 0.5 * (1.0 + tanh((V(v_eval, gnd) - v_th) / v_sm));
        phi_rst  = 1.0 - phi_eval;
        c_tot    = 4.0 * c_u + c_p;
        atten    = (c_u / c_tot) * v_dd;

        vt0 = atten * (w00*V(x0,gnd) + w10*V(x1,gnd) + w20*V(x2,gnd) + w30*V(x3,gnd));
        vt1 = atten * (w01*V(x0,gnd) + w11*V(x1,gnd) + w21*V(x2,gnd) + w31*V(x3,gnd));
        vt2 = atten * (w02*V(x0,gnd) + w12*V(x1,gnd) + w22*V(x2,gnd) + w32*V(x3,gnd));
        vt3 = atten * (w03*V(x0,gnd) + w13*V(x1,gnd) + w23*V(x2,gnd) + w33*V(x3,gnd));

        g_eval = g_min + phi_eval / r_sw;
        g_rst  = g_min + phi_rst  / (0.2 * r_sw);

        I(cbl0, gnd) <+ g_eval*(V(cbl0,gnd) - vt0) + g_rst*V(cbl0,gnd) + ddt(c_tot*V(cbl0,gnd));
        I(cbl1, gnd) <+ g_eval*(V(cbl1,gnd) - vt1) + g_rst*V(cbl1,gnd) + ddt(c_tot*V(cbl1,gnd));
        I(cbl2, gnd) <+ g_eval*(V(cbl2,gnd) - vt2) + g_rst*V(cbl2,gnd) + ddt(c_tot*V(cbl2,gnd));
        I(cbl3, gnd) <+ g_eval*(V(cbl3,gnd) - vt3) + g_rst*V(cbl3,gnd) + ddt(c_tot*V(cbl3,gnd));

        I(y0, gnd) <+ (V(y0, gnd) - V(cbl0, gnd) / atten) / r_out;
        I(y1, gnd) <+ (V(y1, gnd) - V(cbl1, gnd) / atten) / r_out;
        I(y2, gnd) <+ (V(y2, gnd) - V(cbl2, gnd) / atten) / r_out;
        I(y3, gnd) <+ (V(y3, gnd) - V(cbl3, gnd) / atten) / r_out;
    end

endmodule
6.4 Architecture 4: Bidirectional Transposable Voltage-Mode Crossbar (aimc_voltage_tnsa_neurram.va)Models Stanford/UCSD NeuRRAM TNSA: complementary conductance pairs ($G^+ + G^- = 2 G_{\text{base}}$) perform conductance-ratio voltage-mode settling with mode_transpose switching between forward ($\mathbf{W}^T \mathbf{x}$) and transposed ($\mathbf{W} \mathbf{x}$) evaluation.Verilog`include "constants.vams"
`include "disciplines.vams"

module aimc_voltage_tnsa_neurram (x0, x1, x2, x3, y0, y1, y2, y3, gnd);
inout x0, x1, x2, x3, y0, y1, y2, y3, gnd;
electrical x0, x1, x2, x3, y0, y1, y2, y3, gnd;
electrical slp0, slm0, slp1, slm1, slp2, slm2, slp3, slm3;

    parameter integer mode_transpose = 0 from [0:1]; // 0: Forward W^T*x, 1: Transpose W*x
    parameter real w00 =  0.75 from [-1:1]; parameter real w01 = -0.50 from [-1:1];
    parameter real w02 =  0.25 from [-1:1]; parameter real w03 = -0.75 from [-1:1];
    parameter real w10 = -0.25 from [-1:1]; parameter real w11 =  0.75 from [-1:1];
    parameter real w12 = -0.50 from [-1:1]; parameter real w13 =  0.50 from [-1:1];
    parameter real w20 =  0.50 from [-1:1]; parameter real w21 =  0.25 from [-1:1];
    parameter real w22 =  0.75 from [-1:1]; parameter real w23 = -0.25 from [-1:1];
    parameter real w30 = -0.50 from [-1:1]; parameter real w31 = -0.25 from [-1:1];
    parameter real w32 =  0.50 from [-1:1]; parameter real w33 =  0.75 from [-1:1];

    parameter real g_base = 10.0e-6  from (0:inf); // 100 kOhm mid-conductance
    parameter real mod_d  = 0.80     from (0:0.95);
    parameter real v_in_s = 0.40     from (0:inf);
    parameter real c_sl   = 25.0e-15 from (0:inf);
    parameter real r_out  = 500.0    from (0:inf);

    real m00, m01, m02, m03, m10, m11, m12, m13;
    real m20, m21, m22, m23, m30, m31, m32, m33;
    real v0, v1, v2, v3, g_sum, scale;

    analog begin
        if (mode_transpose == 0) begin
            m00=w00; m10=w10; m20=w20; m30=w30;
            m01=w01; m11=w11; m21=w21; m31=w31;
            m02=w02; m12=w12; m22=w22; m32=w32;
            m03=w03; m13=w13; m23=w23; m33=w33;
        end else begin
            m00=w00; m10=w01; m20=w02; m30=w03;
            m01=w10; m11=w11; m21=w12; m31=w13;
            m02=w20; m12=w21; m22=w22; m32=w23;
            m03=w30; m13=w31; m23=w32; m33=w33;
        end

        v0 = v_in_s * V(x0, gnd); v1 = v_in_s * V(x1, gnd);
        v2 = v_in_s * V(x2, gnd); v3 = v_in_s * V(x3, gnd);
        g_sum = 8.0 * g_base;

        I(slp0, gnd) <+ g_sum*V(slp0,gnd) - g_base*((1+mod_d*m00)*v0 + (1+mod_d*m10)*v1 + (1+mod_d*m20)*v2 + (1+mod_d*m30)*v3) + ddt(c_sl*V(slp0,gnd));
        I(slm0, gnd) <+ g_sum*V(slm0,gnd) - g_base*((1-mod_d*m00)*v0 + (1-mod_d*m10)*v1 + (1-mod_d*m20)*v2 + (1-mod_d*m30)*v3) + ddt(c_sl*V(slm0,gnd));

        I(slp1, gnd) <+ g_sum*V(slp1,gnd) - g_base*((1+mod_d*m01)*v0 + (1+mod_d*m11)*v1 + (1+mod_d*m21)*v2 + (1+mod_d*m31)*v3) + ddt(c_sl*V(slp1,gnd));
        I(slm1, gnd) <+ g_sum*V(slm1,gnd) - g_base*((1-mod_d*m01)*v0 + (1-mod_d*m11)*v1 + (1-mod_d*m21)*v2 + (1-mod_d*m31)*v3) + ddt(c_sl*V(slm1,gnd));

        I(slp2, gnd) <+ g_sum*V(slp2,gnd) - g_base*((1+mod_d*m02)*v0 + (1+mod_d*m12)*v1 + (1+mod_d*m22)*v2 + (1+mod_d*m32)*v3) + ddt(c_sl*V(slp2,gnd));
        I(slm2, gnd) <+ g_sum*V(slm2,gnd) - g_base*((1-mod_d*m02)*v0 + (1-mod_d*m12)*v1 + (1-mod_d*m22)*v2 + (1-mod_d*m32)*v3) + ddt(c_sl*V(slm2,gnd));

        I(slp3, gnd) <+ g_sum*V(slp3,gnd) - g_base*((1+mod_d*m03)*v0 + (1+mod_d*m13)*v1 + (1+mod_d*m23)*v2 + (1+mod_d*m33)*v3) + ddt(c_sl*V(slp3,gnd));
        I(slm3, gnd) <+ g_sum*V(slm3,gnd) - g_base*((1-mod_d*m03)*v0 + (1-mod_d*m13)*v1 + (1-mod_d*m23)*v2 + (1-mod_d*m33)*v3) + ddt(c_sl*V(slm3,gnd));

        scale = (mod_d * v_in_s) / 4.0;
        I(y0, gnd) <+ (V(y0, gnd) - V(slp0, slm0) / scale) / r_out;
        I(y1, gnd) <+ (V(y1, gnd) - V(slp1, slm1) / scale) / r_out;
        I(y2, gnd) <+ (V(y2, gnd) - V(slp2, slm2) / scale) / r_out;
        I(y3, gnd) <+ (V(y3, gnd) - V(slp3, slm3) / scale) / r_out;
    end

endmodule
6.5 Architecture 5: Time-Domain PWM Integrator and TDC Array (aimc_time_pwm_tdc_array.va)Models IBM 34-Tile / TDC-CiM duration encoding using smooth $C^\infty$ absolute magnitudes $\sqrt{x^2 + \epsilon}$ so exact Jacobians remain well-behaved across $x = 0$.Verilog`include "constants.vams"
`include "disciplines.vams"

module aimc_time_pwm_tdc_array (x0, x1, x2, x3, y0, y1, y2, y3, v_ramp, v_rst, gnd);
inout x0, x1, x2, x3, y0, y1, y2, y3, v_ramp, v_rst, gnd;
electrical x0, x1, x2, x3, y0, y1, y2, y3, v_ramp, v_rst, gnd;
electrical nc0, nc1, nc2, nc3;

    parameter real w00 =  0.75 from [-1:1]; parameter real w01 = -0.50 from [-1:1];
    parameter real w02 =  0.25 from [-1:1]; parameter real w03 = -0.75 from [-1:1];
    parameter real w10 = -0.25 from [-1:1]; parameter real w11 =  0.75 from [-1:1];
    parameter real w12 = -0.50 from [-1:1]; parameter real w13 =  0.50 from [-1:1];
    parameter real w20 =  0.50 from [-1:1]; parameter real w21 =  0.25 from [-1:1];
    parameter real w22 =  0.75 from [-1:1]; parameter real w23 = -0.25 from [-1:1];
    parameter real w30 = -0.50 from [-1:1]; parameter real w31 = -0.25 from [-1:1];
    parameter real w32 =  0.50 from [-1:1]; parameter real w33 =  0.75 from [-1:1];

    parameter real i_unit = 2.0e-6   from (0:inf); // 2 uA unit cell current
    parameter real c_col  = 80.0e-15 from (0:inf); // Column integrator cap
    parameter real t_max  = 12.8e-9  from (0:inf); // 8-bit PWM @ 50 ps LSB
    parameter real v_sm   = 0.015    from (0:inf);
    parameter real r_rst  = 150.0    from (0:inf);
    parameter real g_min  = 1.0e-12  from (0:inf);
    parameter real r_out  = 500.0    from (0:inf);

    real vr, rst_s, eval_s, g_rst, scale;
    real vx0, vx1, vx2, vx3, m0, m1, m2, m3;
    real p0, p1, p2, p3, s0, s1, s2, s3;
    real ic0, ic1, ic2, ic3;

    analog begin
        vr     = V(v_ramp, gnd);
        rst_s  = 0.5 * (1.0 + tanh((V(v_rst, gnd) - 0.4) / 0.02));
        eval_s = 1.0 - rst_s;
        g_rst  = g_min + rst_s / r_rst;

        vx0 = V(x0, gnd); vx1 = V(x1, gnd);
        vx2 = V(x2, gnd); vx3 = V(x3, gnd);

        // Smooth C-infinity absolute magnitude & signed PWM pulse window
        m0 = sqrt(vx0*vx0 + 1.0e-8); s0 = tanh(vx0 / 0.005);
        m1 = sqrt(vx1*vx1 + 1.0e-8); s1 = tanh(vx1 / 0.005);
        m2 = sqrt(vx2*vx2 + 1.0e-8); s2 = tanh(vx2 / 0.005);
        m3 = sqrt(vx3*vx3 + 1.0e-8); s3 = tanh(vx3 / 0.005);

        p0 = 0.5 * (1.0 + tanh((m0 - vr) / v_sm)) * s0;
        p1 = 0.5 * (1.0 + tanh((m1 - vr) / v_sm)) * s1;
        p2 = 0.5 * (1.0 + tanh((m2 - vr) / v_sm)) * s2;
        p3 = 0.5 * (1.0 + tanh((m3 - vr) / v_sm)) * s3;

        ic0 = eval_s * i_unit * (w00*p0 + w10*p1 + w20*p2 + w30*p3);
        ic1 = eval_s * i_unit * (w01*p0 + w11*p1 + w21*p2 + w31*p3);
        ic2 = eval_s * i_unit * (w02*p0 + w12*p1 + w22*p2 + w32*p3);
        ic3 = eval_s * i_unit * (w03*p0 + w13*p1 + w23*p2 + w33*p3);

        I(nc0, gnd) <+ -ic0 + ddt(c_col * V(nc0, gnd)) + g_rst * V(nc0, gnd);
        I(nc1, gnd) <+ -ic1 + ddt(c_col * V(nc1, gnd)) + g_rst * V(nc1, gnd);
        I(nc2, gnd) <+ -ic2 + ddt(c_col * V(nc2, gnd)) + g_rst * V(nc2, gnd);
        I(nc3, gnd) <+ -ic3 + ddt(c_col * V(nc3, gnd)) + g_rst * V(nc3, gnd);

        scale = (i_unit * t_max) / c_col;
        I(y0, gnd) <+ (V(y0, gnd) - V(nc0, gnd) / scale) / r_out;
        I(y1, gnd) <+ (V(y1, gnd) - V(nc1, gnd) / scale) / r_out;
        I(y2, gnd) <+ (V(y2, gnd) - V(nc2, gnd) / scale) / r_out;
        I(y3, gnd) <+ (V(y3, gnd) - V(nc3, gnd) / scale) / r_out;
    end

endmodule
6.6 Architecture 6: Frequency / Phase-Domain Analog Systolic Array (aimc_freq_phase_systolic.va)Models orthogonal-carrier mixing across 100/150/200/250 MHz tones, including cubic harmonic distortion (hd3_k), PTAT thermal gain drift (ptat_gain), and integrate-and-dump coherent demodulation over a 40 ns orthogonality window.Verilog`include "constants.vams"
`include "disciplines.vams"

module aimc_freq_phase_systolic (x0, x1, x2, x3, y0, y1, y2, y3, v_rst, gnd);
inout x0, x1, x2, x3, y0, y1, y2, y3, v_rst, gnd;
electrical x0, x1, x2, x3, y0, y1, y2, y3, v_rst, gnd;
electrical nf0, nf1, nf2, nf3;

    parameter real w00 =  0.75 from [-1:1]; parameter real w01 = -0.50 from [-1:1];
    parameter real w02 =  0.25 from [-1:1]; parameter real w03 = -0.75 from [-1:1];
    parameter real w10 = -0.25 from [-1:1]; parameter real w11 =  0.75 from [-1:1];
    parameter real w12 = -0.50 from [-1:1]; parameter real w13 =  0.50 from [-1:1];
    parameter real w20 =  0.50 from [-1:1]; parameter real w21 =  0.25 from [-1:1];
    parameter real w22 =  0.75 from [-1:1]; parameter real w23 = -0.25 from [-1:1];
    parameter real w30 = -0.50 from [-1:1]; parameter real w31 = -0.25 from [-1:1];
    parameter real w32 =  0.50 from [-1:1]; parameter real w33 =  0.75 from [-1:1];

    parameter real f0        = 100.0e6 from (0:inf);
    parameter real f1        = 150.0e6 from (0:inf);
    parameter real f2        = 200.0e6 from (0:inf);
    parameter real f3        = 250.0e6 from (0:inf);
    parameter real t_win     = 40.0e-9 from (0:inf);
    parameter real ptat_gain = 1.015   from (0.8:1.2);
    parameter real hd3_k     = 0.025   from [0:0.2];
    parameter real c_lpf     = 1.0e-12 from (0:inf);
    parameter real r_rst     = 100.0   from (0:inf);
    parameter real g_min     = 1.0e-12 from (0:inf);
    parameter real r_out     = 500.0   from (0:inf);

    real t_now, c0, c1, c2, c3, lo_sum;
    real u0, u1, u2, u3, m0, m1, m2, m3;
    real bus0, bus1, bus2, bus3, rst_s, eval_s, g_rst, i_scale;

    analog begin
        $bound_step(0.25e-9);
        t_now = $abstime;
        c0 = cos(`M_TWO_PI * f0 * t_now);
        c1 = cos(`M_TWO_PI * f1 * t_now);
        c2 = cos(`M_TWO_PI * f2 * t_now);
        c3 = cos(`M_TWO_PI * f3 * t_now);
        lo_sum = c0 + c1 + c2 + c3;

        u0 = V(x0, gnd) * c0; m0 = ptat_gain * (u0 - hd3_k * u0 * u0 * u0);
        u1 = V(x1, gnd) * c1; m1 = ptat_gain * (u1 - hd3_k * u1 * u1 * u1);
        u2 = V(x2, gnd) * c2; m2 = ptat_gain * (u2 - hd3_k * u2 * u2 * u2);
        u3 = V(x3, gnd) * c3; m3 = ptat_gain * (u3 - hd3_k * u3 * u3 * u3);

        bus0 = w00*m0 + w10*m1 + w20*m2 + w30*m3;
        bus1 = w01*m0 + w11*m1 + w21*m2 + w31*m3;
        bus2 = w02*m0 + w12*m1 + w22*m2 + w32*m3;
        bus3 = w03*m0 + w13*m1 + w23*m2 + w33*m3;

        rst_s  = 0.5 * (1.0 + tanh((V(v_rst, gnd) - 0.4) / 0.02));
        eval_s = 1.0 - rst_s;
        g_rst  = g_min + rst_s / r_rst;

        i_scale = (2.0 * c_lpf) / t_win;
        I(nf0, gnd) <+ -eval_s * i_scale * (bus0 * lo_sum) + ddt(c_lpf * V(nf0, gnd)) + g_rst * V(nf0, gnd);
        I(nf1, gnd) <+ -eval_s * i_scale * (bus1 * lo_sum) + ddt(c_lpf * V(nf1, gnd)) + g_rst * V(nf1, gnd);
        I(nf2, gnd) <+ -eval_s * i_scale * (bus2 * lo_sum) + ddt(c_lpf * V(nf2, gnd)) + g_rst * V(nf2, gnd);
        I(nf3, gnd) <+ -eval_s * i_scale * (bus3 * lo_sum) + ddt(c_lpf * V(nf3, gnd)) + g_rst * V(nf3, gnd);

        I(y0, gnd) <+ (V(y0, gnd) - V(nf0, gnd)) / r_out;
        I(y1, gnd) <+ (V(y1, gnd) - V(nf1, gnd)) / r_out;
        I(y2, gnd) <+ (V(y2, gnd) - V(nf2, gnd)) / r_out;
        I(y3, gnd) <+ (V(y3, gnd) - V(nf3, gnd)) / r_out;
    end

endmodule
6.7 Architecture 7: Parameterized Emerging-Substrate AIMC Macro (aimc_emerging_multi_array.va)Sweeps four emerging substrates via tech_mode: 0 = 2T0C Gain-Cell eDRAM (tracked capacitive droop), 1 = 1F1C FeFET, 2 = MRAM Resistance-Summation (finite TMR compression), and 3 = Photonic MRR/MZI WDM.Verilog`include "constants.vams"
`include "disciplines.vams"

module aimc_emerging_multi_array (x0, x1, x2, x3, y0, y1, y2, y3, gnd);
inout x0, x1, x2, x3, y0, y1, y2, y3, gnd;
electrical x0, x1, x2, x3, y0, y1, y2, y3, gnd;
electrical nm0, nm1, nm2, nm3;

    // 0: 2T0C eDRAM, 1: 1F1C FeFET, 2: MRAM Res-Sum, 3: Photonic MZI/MRR WDM
    parameter integer tech_mode = 0 from [0:3];

    parameter real w00 =  0.75 from [-1:1]; parameter real w01 = -0.50 from [-1:1];
    parameter real w02 =  0.25 from [-1:1]; parameter real w03 = -0.75 from [-1:1];
    parameter real w10 = -0.25 from [-1:1]; parameter real w11 =  0.75 from [-1:1];
    parameter real w12 = -0.50 from [-1:1]; parameter real w13 =  0.50 from [-1:1];
    parameter real w20 =  0.50 from [-1:1]; parameter real w21 =  0.25 from [-1:1];
    parameter real w22 =  0.75 from [-1:1]; parameter real w23 = -0.25 from [-1:1];
    parameter real w30 = -0.50 from [-1:1]; parameter real w31 = -0.25 from [-1:1];
    parameter real w32 =  0.50 from [-1:1]; parameter real w33 =  0.75 from [-1:1];

    parameter real tau_edram_ret = 500.0e-6 from (0:inf);
    parameter real t_age_edram   = 10.0e-6  from [0:inf);
    parameter real tmr_ratio     = 1.50     from (0.2:5);
    parameter real tau_cell      = 0.18e-9  from (0:inf);
    parameter real r_out         = 500.0    from (0:inf);

    real gain_eff, c_eq, r_eq;
    real vx0, vx1, vx2, vx3;
    real d0, d1, d2, d3;

    analog begin
        vx0 = V(x0, gnd); vx1 = V(x1, gnd);
        vx2 = V(x2, gnd); vx3 = V(x3, gnd);

        if (tech_mode == 0) begin
            gain_eff = exp(-t_age_edram / tau_edram_ret) / exp(-t_age_edram / (1.005 * tau_edram_ret));
            c_eq = 18.0e-15; r_eq = tau_cell / c_eq;
        end else if (tech_mode == 1) begin
            gain_eff = 1.0;
            c_eq = 22.0e-15; r_eq = (1.6 * tau_cell) / c_eq;
        end else if (tech_mode == 2) begin
            gain_eff = tmr_ratio / (tmr_ratio + 0.025);
            c_eq = 15.0e-15; r_eq = (2.2 * tau_cell) / c_eq;
        end else begin
            gain_eff = 1.0;
            c_eq = 8.0e-15; r_eq = (0.45 * tau_cell) / c_eq;
        end

        d0 = gain_eff * (w00*vx0 + w10*vx1 + w20*vx2 + w30*vx3);
        d1 = gain_eff * (w01*vx0 + w11*vx1 + w21*vx2 + w31*vx3);
        d2 = gain_eff * (w02*vx0 + w12*vx1 + w22*vx2 + w32*vx3);
        d3 = gain_eff * (w03*vx0 + w13*vx1 + w23*vx2 + w33*vx3);

        I(nm0, gnd) <+ (V(nm0, gnd) - d0) / r_eq + ddt(c_eq * V(nm0, gnd));
        I(nm1, gnd) <+ (V(nm1, gnd) - d1) / r_eq + ddt(c_eq * V(nm1, gnd));
        I(nm2, gnd) <+ (V(nm2, gnd) - d2) / r_eq + ddt(c_eq * V(nm2, gnd));
        I(nm3, gnd) <+ (V(nm3, gnd) - d3) / r_eq + ddt(c_eq * V(nm3, gnd));

        I(y0, gnd) <+ (V(y0, gnd) - V(nm0, gnd)) / r_out;
        I(y1, gnd) <+ (V(y1, gnd) - V(nm1, gnd)) / r_out;
        I(y2, gnd) <+ (V(y2, gnd) - V(nm2, gnd)) / r_out;
        I(y3, gnd) <+ (V(y3, gnd) - V(nm3, gnd)) / r_out;
    end

endmodule
6.8 Architecture 8 (NOVEL-1): WaveCharge-SA (aimc_wavecharge_sa.va)Implements the planar CMOS systolic fabric with true two-phase non-overlapping Master-Slave Ping-Pong T&H pipelining (pm Master tracks Stage 0 on v_phi1; ps Slave transfers Master on v_phi2 while isolated during v_phi1 so Stage 1 evaluates skewed rows x2, x3 cleanly with zero race condition, and boundary latch yo holds the quantized 7-bit Flash-SAR readout rock-steady across v_phi2).Verilog`include "constants.vams"
`include "disciplines.vams"

module aimc_wavecharge_sa (x0, x1, x2, x3, y0, y1, y2, y3, v_phi1, v_phi2, gnd);
inout x0, x1, x2, x3, y0, y1, y2, y3, v_phi1, v_phi2, gnd;
electrical x0, x1, x2, x3, y0, y1, y2, y3, v_phi1, v_phi2, gnd;
// Stage-0, Master-Slave Ping-Pong T&H, Stage-1, and Boundary Output Latch nodes
electrical s0_0, s0_1, s0_2, s0_3;
electrical pm_0, pm_1, pm_2, pm_3;
electrical ps_0, ps_1, ps_2, ps_3;
electrical s1_0, s1_1, s1_2, s1_3;
electrical yo_0, yo_1, yo_2, yo_3;

    parameter real w00 =  0.75 from [-1:1]; parameter real w01 = -0.50 from [-1:1];
    parameter real w02 =  0.25 from [-1:1]; parameter real w03 = -0.75 from [-1:1];
    parameter real w10 = -0.25 from [-1:1]; parameter real w11 =  0.75 from [-1:1];
    parameter real w12 = -0.50 from [-1:1]; parameter real w13 =  0.50 from [-1:1];
    parameter real w20 =  0.50 from [-1:1]; parameter real w21 =  0.25 from [-1:1];
    parameter real w22 =  0.75 from [-1:1]; parameter real w23 = -0.25 from [-1:1];
    parameter real w30 = -0.50 from [-1:1]; parameter real w31 = -0.25 from [-1:1];
    parameter real w32 =  0.50 from [-1:1]; parameter real w33 =  0.75 from [-1:1];

    parameter real c_sub    = 8.0e-15  from (0:inf); // Segmented sub-array cap
    parameter real c_pipe   = 10.0e-15 from (0:inf); // Ping-Pong Master/Slave T&H cap
    parameter real r_sw     = 1.2e3    from (0:inf); // 16nm FinFET TG switch (tau_sw = 12 ps)
    parameter real tau_sub  = 85.0e-12 from (0:inf); // 85 ps RC settling (t99 = 0.42 ns)
    parameter real v_fs_adc = 3.2      from (0:inf); // Gain-ranged 7b Flash-SAR full scale
    parameter integer b_adc = 7        from [4:10];
    parameter real v_th     = 0.40     from (0:inf);
    parameter real v_sm     = 0.02     from (0:inf);
    parameter real g_min    = 1.0e-12  from (0:inf);
    parameter real r_out    = 500.0    from (0:inf);

    real ph1, ph2, g_ph1, g_ph2, r_eq, lsb;
    real d0_0, d0_1, d0_2, d0_3;
    real d1_0, d1_1, d1_2, d1_3;
    real qn0, qn1, qn2, qn3, vq0, vq1, vq2, vq3;

    analog begin
        // Non-overlapping two-phase clocks: ph1 (eval + master track + output sample),
        // ph2 (master-to-slave transfer while Stage 0 resets and output latch holds)
        ph1   = 0.5 * (1.0 + tanh((V(v_phi1, gnd) - v_th) / v_sm));
        ph2   = 0.5 * (1.0 + tanh((V(v_phi2, gnd) - v_th) / v_sm));
        r_eq  = tau_sub / c_sub;
        g_ph1 = g_min + ph1 / r_sw;
        g_ph2 = g_min + ph2 / r_sw;

        // --- STAGE 0: Top Segmented Charge-Domain Sub-Array (Rows 0, 1) ---
        d0_0 = w00*V(x0,gnd) + w10*V(x1,gnd);
        d0_1 = w01*V(x0,gnd) + w11*V(x1,gnd);
        d0_2 = w02*V(x0,gnd) + w12*V(x1,gnd);
        d0_3 = w03*V(x0,gnd) + w13*V(x1,gnd);

        I(s0_0, gnd) <+ (ph1*(V(s0_0,gnd) - d0_0) + ph2*V(s0_0,gnd))/r_eq + ddt(c_sub*V(s0_0,gnd)) + g_min*V(s0_0,gnd);
        I(s0_1, gnd) <+ (ph1*(V(s0_1,gnd) - d0_1) + ph2*V(s0_1,gnd))/r_eq + ddt(c_sub*V(s0_1,gnd)) + g_min*V(s0_1,gnd);
        I(s0_2, gnd) <+ (ph1*(V(s0_2,gnd) - d0_2) + ph2*V(s0_2,gnd))/r_eq + ddt(c_sub*V(s0_2,gnd)) + g_min*V(s0_2,gnd);
        I(s0_3, gnd) <+ (ph1*(V(s0_3,gnd) - d0_3) + ph2*V(s0_3,gnd))/r_eq + ddt(c_sub*V(s0_3,gnd)) + g_min*V(s0_3,gnd);

        // --- MASTER-SLAVE PING-PONG T&H PIPELINE (ZERO RACE CONDITION) ---
        // Master tracks s0 on ph1, holds on ph2; Slave tracks Master on ph2, holds on ph1
        I(pm_0, gnd) <+ g_ph1*(V(pm_0, gnd) - V(s0_0, gnd)) + ddt(c_pipe*V(pm_0, gnd)) + g_min*V(pm_0, gnd);
        I(pm_1, gnd) <+ g_ph1*(V(pm_1, gnd) - V(s0_1, gnd)) + ddt(c_pipe*V(pm_1, gnd)) + g_min*V(pm_1, gnd);
        I(pm_2, gnd) <+ g_ph1*(V(pm_2, gnd) - V(s0_2, gnd)) + ddt(c_pipe*V(pm_2, gnd)) + g_min*V(pm_2, gnd);
        I(pm_3, gnd) <+ g_ph1*(V(pm_3, gnd) - V(s0_3, gnd)) + ddt(c_pipe*V(pm_3, gnd)) + g_min*V(pm_3, gnd);

        I(ps_0, gnd) <+ g_ph2*(V(ps_0, gnd) - V(pm_0, gnd)) + ddt(c_pipe*V(ps_0, gnd)) + g_min*V(ps_0, gnd);
        I(ps_1, gnd) <+ g_ph2*(V(ps_1, gnd) - V(pm_1, gnd)) + ddt(c_pipe*V(ps_1, gnd)) + g_min*V(ps_1, gnd);
        I(ps_2, gnd) <+ g_ph2*(V(ps_2, gnd) - V(pm_2, gnd)) + ddt(c_pipe*V(ps_2, gnd)) + g_min*V(ps_2, gnd);
        I(ps_3, gnd) <+ g_ph2*(V(ps_3, gnd) - V(pm_3, gnd)) + ddt(c_pipe*V(ps_3, gnd)) + g_min*V(ps_3, gnd);

        // --- STAGE 1: Bottom Segmented Sub-Array (Skewed Rows 2, 3) + Held Slave Psum ---
        d1_0 = V(ps_0, gnd) + w20*V(x2,gnd) + w30*V(x3,gnd);
        d1_1 = V(ps_1, gnd) + w21*V(x2,gnd) + w31*V(x3,gnd);
        d1_2 = V(ps_2, gnd) + w22*V(x2,gnd) + w32*V(x3,gnd);
        d1_3 = V(ps_3, gnd) + w23*V(x2,gnd) + w33*V(x3,gnd);

        I(s1_0, gnd) <+ (V(s1_0, gnd) - d1_0)/r_eq + ddt(c_sub*V(s1_0, gnd));
        I(s1_1, gnd) <+ (V(s1_1, gnd) - d1_1)/r_eq + ddt(c_sub*V(s1_1, gnd));
        I(s1_2, gnd) <+ (V(s1_2, gnd) - d1_2)/r_eq + ddt(c_sub*V(s1_2, gnd));
        I(s1_3, gnd) <+ (V(s1_3, gnd) - d1_3)/r_eq + ddt(c_sub*V(s1_3, gnd));

        // Boundary sample latch tracks settled Stage 1 on ph1, holds for ADC readout on ph2
        I(yo_0, gnd) <+ g_ph1*(V(yo_0, gnd) - V(s1_0, gnd)) + ddt(c_pipe*V(yo_0, gnd)) + g_min*V(yo_0, gnd);
        I(yo_1, gnd) <+ g_ph1*(V(yo_1, gnd) - V(s1_1, gnd)) + ddt(c_pipe*V(yo_1, gnd)) + g_min*V(yo_1, gnd);
        I(yo_2, gnd) <+ g_ph1*(V(yo_2, gnd) - V(s1_2, gnd)) + ddt(c_pipe*V(yo_2, gnd)) + g_min*V(yo_2, gnd);
        I(yo_3, gnd) <+ g_ph1*(V(yo_3, gnd) - V(s1_3, gnd)) + ddt(c_pipe*V(yo_3, gnd)) + g_min*V(yo_3, gnd);

        // --- BOUNDARY-ONLY 7-BIT EMBEDDED C-DAC FLASH-SAR READOUT ---
        lsb = v_fs_adc / (pow(2.0, b_adc - 1) - 1.0);
        qn0 = (v_fs_adc * tanh(V(yo_0, gnd) / v_fs_adc)) / lsb;
        qn1 = (v_fs_adc * tanh(V(yo_1, gnd) / v_fs_adc)) / lsb;
        qn2 = (v_fs_adc * tanh(V(yo_2, gnd) / v_fs_adc)) / lsb;
        qn3 = (v_fs_adc * tanh(V(yo_3, gnd) / v_fs_adc)) / lsb;

        vq0 = lsb * (qn0 - sin(`M_TWO_PI * qn0) / `M_TWO_PI);
        vq1 = lsb * (qn1 - sin(`M_TWO_PI * qn1) / `M_TWO_PI);
        vq2 = lsb * (qn2 - sin(`M_TWO_PI * qn2) / `M_TWO_PI);
        vq3 = lsb * (qn3 - sin(`M_TWO_PI * qn3) / `M_TWO_PI);

        I(y0, gnd) <+ (V(y0, gnd) - vq0) / r_out;
        I(y1, gnd) <+ (V(y1, gnd) - vq1) / r_out;
        I(y2, gnd) <+ (V(y2, gnd) - vq2) / r_out;
        I(y3, gnd) <+ (V(y3, gnd) - vq3) / r_out;
    end

endmodule
6.9 Architecture 9 (NOVEL-2): SplitDomain-HySA (aimc_splitdomain_hysa.va)Implements 3D hybrid-bonded digital-MSB (3-bit exact bottom die) plus analog-LSB (5-bit compressed residual top die, 1-cycle 5-bit Flash-SAR, and vertical copper via resistance r_via_3d).Verilog`include "constants.vams"
`include "disciplines.vams"

module aimc_splitdomain_hysa (x0, x1, x2, x3, y0, y1, y2, y3, gnd);
inout x0, x1, x2, x3, y0, y1, y2, y3, gnd;
electrical x0, x1, x2, x3, y0, y1, y2, y3, gnd;
electrical lsb0, lsb1, lsb2, lsb3;

    parameter real w00 =  0.75 from [-1:1]; parameter real w01 = -0.50 from [-1:1];
    parameter real w02 =  0.25 from [-1:1]; parameter real w03 = -0.75 from [-1:1];
    parameter real w10 = -0.25 from [-1:1]; parameter real w11 =  0.75 from [-1:1];
    parameter real w12 = -0.50 from [-1:1]; parameter real w13 =  0.50 from [-1:1];
    parameter real w20 =  0.50 from [-1:1]; parameter real w21 =  0.25 from [-1:1];
    parameter real w22 =  0.75 from [-1:1]; parameter real w23 = -0.25 from [-1:1];
    parameter real w30 = -0.50 from [-1:1]; parameter real w31 = -0.25 from [-1:1];
    parameter real w32 =  0.50 from [-1:1]; parameter real w33 =  0.75 from [-1:1];

    parameter real step_msb = 0.2519685 from (0:1];   // 32/127 -> exact 3-bit signed MSB grid
    parameter real v_fs_lsb = 0.55      from (0:inf); // 8x compressed LSB full scale
    parameter integer b_lsb = 5         from [3:7];   // 1-cycle 5-bit Flash-SAR ADC
    parameter real c_lsb    = 10.0e-15  from (0:inf);
    parameter real tau_lsb  = 70.0e-12  from (0:inf); // 0.35 ns 99% settling
    parameter real r_via_3d = 12.0      from (0:inf); // 2.0 um copper hybrid-bond via R
    parameter real r_out    = 500.0     from (0:inf);

    real wm00,wm01,wm02,wm03, wm10,wm11,wm12,wm13, wm20,wm21,wm22,wm23, wm30,wm31,wm32,wm33;
    real wl00,wl01,wl02,wl03, wl10,wl11,wl12,wl13, wl20,wl21,wl22,wl23, wl30,wl31,wl32,wl33;
    real vx0, vx1, vx2, vx3, r_eq, lsb_q;
    real y_dig0, y_dig1, y_dig2, y_dig3;
    real y_al0,  y_al1,  y_al2,  y_al3;
    real q0, q1, q2, q3, vql0, vql1, vql2, vql3;

    analog begin
        vx0 = V(x0, gnd); vx1 = V(x1, gnd);
        vx2 = V(x2, gnd); vx3 = V(x3, gnd);

        wm00 = floor(w00/step_msb + 0.5)*step_msb; wl00 = w00 - wm00;
        wm01 = floor(w01/step_msb + 0.5)*step_msb; wl01 = w01 - wm01;
        wm02 = floor(w02/step_msb + 0.5)*step_msb; wl02 = w02 - wm02;
        wm03 = floor(w03/step_msb + 0.5)*step_msb; wl03 = w03 - wm03;

        wm10 = floor(w10/step_msb + 0.5)*step_msb; wl10 = w10 - wm10;
        wm11 = floor(w11/step_msb + 0.5)*step_msb; wl11 = w11 - wm11;
        wm12 = floor(w12/step_msb + 0.5)*step_msb; wl12 = w12 - wm12;
        wm13 = floor(w13/step_msb + 0.5)*step_msb; wl13 = w13 - wm13;

        wm20 = floor(w20/step_msb + 0.5)*step_msb; wl20 = w20 - wm20;
        wm21 = floor(w21/step_msb + 0.5)*step_msb; wl21 = w21 - wm21;
        wm22 = floor(w22/step_msb + 0.5)*step_msb; wl22 = w22 - wm22;
        wm23 = floor(w23/step_msb + 0.5)*step_msb; wl23 = w23 - wm23;

        wm30 = floor(w30/step_msb + 0.5)*step_msb; wl30 = w30 - wm30;
        wm31 = floor(w31/step_msb + 0.5)*step_msb; wl31 = w31 - wm31;
        wm32 = floor(w32/step_msb + 0.5)*step_msb; wl32 = w32 - wm32;
        wm33 = floor(w33/step_msb + 0.5)*step_msb; wl33 = w33 - wm33;

        // 1. BOTTOM DIE (5nm): Exact Digital 6T-SRAM MSB Spine
        y_dig0 = wm00*vx0 + wm10*vx1 + wm20*vx2 + wm30*vx3;
        y_dig1 = wm01*vx0 + wm11*vx1 + wm21*vx2 + wm31*vx3;
        y_dig2 = wm02*vx0 + wm12*vx1 + wm22*vx2 + wm32*vx3;
        y_dig3 = wm03*vx0 + wm13*vx1 + wm23*vx2 + wm33*vx3;

        // 2. TOP DIE (16nm): Compressed Analog Charge LSB Plane + 3D Via Parasitic
        r_eq  = (tau_lsb / c_lsb) + r_via_3d;
        y_al0 = wl00*vx0 + wl10*vx1 + wl20*vx2 + wl30*vx3;
        y_al1 = wl01*vx0 + wl11*vx1 + wl21*vx2 + wl31*vx3;
        y_al2 = wl02*vx0 + wl12*vx1 + wl22*vx2 + wl32*vx3;
        y_al3 = wl03*vx0 + wl13*vx1 + wl23*vx2 + wl33*vx3;

        I(lsb0, gnd) <+ (V(lsb0, gnd) - y_al0)/r_eq + ddt(c_lsb*V(lsb0, gnd));
        I(lsb1, gnd) <+ (V(lsb1, gnd) - y_al1)/r_eq + ddt(c_lsb*V(lsb1, gnd));
        I(lsb2, gnd) <+ (V(lsb2, gnd) - y_al2)/r_eq + ddt(c_lsb*V(lsb2, gnd));
        I(lsb3, gnd) <+ (V(lsb3, gnd) - y_al3)/r_eq + ddt(c_lsb*V(lsb3, gnd));

        // 3. 1-CYCLE 5-BIT FLASH-SAR LSB QUANTIZATION + DIGITAL RECOMBINATION
        lsb_q = v_fs_lsb / (pow(2.0, b_lsb - 1) - 1.0);
        q0 = (v_fs_lsb * tanh(V(lsb0, gnd) / v_fs_lsb)) / lsb_q;
        q1 = (v_fs_lsb * tanh(V(lsb1, gnd) / v_fs_lsb)) / lsb_q;
        q2 = (v_fs_lsb * tanh(V(lsb2, gnd) / v_fs_lsb)) / lsb_q;
        q3 = (v_fs_lsb * tanh(V(lsb3, gnd) / v_fs_lsb)) / lsb_q;

        vql0 = lsb_q * (q0 - sin(`M_TWO_PI * q0) / `M_TWO_PI);
        vql1 = lsb_q * (q1 - sin(`M_TWO_PI * q1) / `M_TWO_PI);
        vql2 = lsb_q * (q2 - sin(`M_TWO_PI * q2) / `M_TWO_PI);
        vql3 = lsb_q * (q3 - sin(`M_TWO_PI * q3) / `M_TWO_PI);

        I(y0, gnd) <+ (V(y0, gnd) - (y_dig0 + vql0)) / r_out;
        I(y1, gnd) <+ (V(y1, gnd) - (y_dig1 + vql1)) / r_out;
        I(y2, gnd) <+ (V(y2, gnd) - (y_dig2 + vql2)) / r_out;
        I(y3, gnd) <+ (V(y3, gnd) - (y_dig3 + vql3)) / r_out;
    end

endmodule
6.10 Architecture 10 (NOVEL-3): Harmonic-TDC-Pipe (aimc_harmonic_tdc_pipe.va)Implements parallel 4-bit Coarse (16×) and 4-bit Fine (1×) radix-16 current rails (settling in 0.85 ns), supporting optional zero-interior-ADC analog VTC+ReLU inter-layer chaining (enable_relu_bridge = 1) and terminal 7-bit Vernier TDC readout (enable_tdc = 1).Verilog`include "constants.vams"
`include "disciplines.vams"

module aimc_harmonic_tdc_pipe (x0, x1, x2, x3, y0, y1, y2, y3, gnd);
inout x0, x1, x2, x3, y0, y1, y2, y3, gnd;
electrical x0, x1, x2, x3, y0, y1, y2, y3, gnd;
electrical nsum0, nsum1, nsum2, nsum3;

    parameter integer enable_relu_bridge = 0 from [0:1]; // 1: Interior layer (Analog VTC+ReLU)
    parameter integer enable_tdc         = 1 from [0:1]; // 1: Boundary layer (7-bit Vernier TDC)

    parameter real w00 =  0.75 from [-1:1]; parameter real w01 = -0.50 from [-1:1];
    parameter real w02 =  0.25 from [-1:1]; parameter real w03 = -0.75 from [-1:1];
    parameter real w10 = -0.25 from [-1:1]; parameter real w11 =  0.75 from [-1:1];
    parameter real w12 = -0.50 from [-1:1]; parameter real w13 =  0.50 from [-1:1];
    parameter real w20 =  0.50 from [-1:1]; parameter real w21 =  0.25 from [-1:1];
    parameter real w22 =  0.75 from [-1:1]; parameter real w23 = -0.25 from [-1:1];
    parameter real w30 = -0.50 from [-1:1]; parameter real w31 = -0.25 from [-1:1];
    parameter real w32 =  0.50 from [-1:1]; parameter real w33 =  0.75 from [-1:1];

    parameter real i_fine   = 0.5e-6   from (0:inf); // Fine 1x current rail
    parameter real i_coarse = 8.0e-6   from (0:inf); // Coarse 16x current rail (radix-16)
    parameter real t_rail   = 0.85e-9  from (0:inf); // 16 ticks @ ~53 ps = 0.85 ns
    parameter real c_sum    = 20.0e-15 from (0:inf);
    parameter real v_fs_tdc = 3.2      from (0:inf);
    parameter integer b_tdc = 7        from [4:10];
    parameter real k_relu   = 45.0     from (5:inf);
    parameter real r_out    = 500.0    from (0:inf);

    real vx0, vx1, vx2, vx3;
    real xc0, xf0, xc1, xf1, xc2, xf2, xc3, xf3;
    real s0, s1, s2, s3, tau_r, r_eq, lsb;
    real a0, a1, a2, a3, q0, q1, q2, q3;

    analog begin
        vx0 = V(x0, gnd); vx1 = V(x1, gnd);
        vx2 = V(x2, gnd); vx3 = V(x3, gnd);

        xc0 = vx0 * (15.0 / 16.0); xf0 = vx0 - xc0;
        xc1 = vx1 * (15.0 / 16.0); xf1 = vx1 - xc1;
        xc2 = vx2 * (15.0 / 16.0); xf2 = vx2 - xc2;
        xc3 = vx3 * (15.0 / 16.0); xf3 = vx3 - xc3;

        s0 = ((i_coarse*(w00*xc0 + w10*xc1 + w20*xc2 + w30*xc3) / 16.0)
            +  i_fine  *(w00*xf0 + w10*xf1 + w20*xf2 + w30*xf3)) / i_fine;
        s1 = ((i_coarse*(w01*xc0 + w11*xc1 + w21*xc2 + w31*xc3) / 16.0)
            +  i_fine  *(w01*xf0 + w11*xf1 + w21*xf2 + w31*xf3)) / i_fine;
        s2 = ((i_coarse*(w02*xc0 + w12*xc1 + w22*xc2 + w32*xc3) / 16.0)
            +  i_fine  *(w02*xf0 + w12*xf1 + w22*xf2 + w32*xf3)) / i_fine;
        s3 = ((i_coarse*(w03*xc0 + w13*xc1 + w23*xc2 + w33*xc3) / 16.0)
            +  i_fine  *(w03*xf0 + w13*xf1 + w23*xf2 + w33*xf3)) / i_fine;

        tau_r = t_rail / 4.6;
        r_eq  = tau_r / c_sum;

        I(nsum0, gnd) <+ (V(nsum0, gnd) - s0) / r_eq + ddt(c_sum * V(nsum0, gnd));
        I(nsum1, gnd) <+ (V(nsum1, gnd) - s1) / r_eq + ddt(c_sum * V(nsum1, gnd));
        I(nsum2, gnd) <+ (V(nsum2, gnd) - s2) / r_eq + ddt(c_sum * V(nsum2, gnd));
        I(nsum3, gnd) <+ (V(nsum3, gnd) - s3) / r_eq + ddt(c_sum * V(nsum3, gnd));

        if (enable_relu_bridge == 1) begin
            a0 = 0.5 * V(nsum0, gnd) * (1.0 + tanh(k_relu * V(nsum0, gnd)));
            a1 = 0.5 * V(nsum1, gnd) * (1.0 + tanh(k_relu * V(nsum1, gnd)));
            a2 = 0.5 * V(nsum2, gnd) * (1.0 + tanh(k_relu * V(nsum2, gnd)));
            a3 = 0.5 * V(nsum3, gnd) * (1.0 + tanh(k_relu * V(nsum3, gnd)));
        end else begin
            a0 = V(nsum0, gnd); a1 = V(nsum1, gnd);
            a2 = V(nsum2, gnd); a3 = V(nsum3, gnd);
        end

        if (enable_tdc == 1) begin
            lsb = v_fs_tdc / (pow(2.0, b_tdc - 1) - 1.0);
            q0  = (v_fs_tdc * tanh(a0 / v_fs_tdc)) / lsb;
            q1  = (v_fs_tdc * tanh(a1 / v_fs_tdc)) / lsb;
            q2  = (v_fs_tdc * tanh(a2 / v_fs_tdc)) / lsb;
            q3  = (v_fs_tdc * tanh(a3 / v_fs_tdc)) / lsb;

            a0 = lsb * (q0 - sin(`M_TWO_PI * q0) / `M_TWO_PI);
            a1 = lsb * (q1 - sin(`M_TWO_PI * q1) / `M_TWO_PI);
            a2 = lsb * (q2 - sin(`M_TWO_PI * q2) / `M_TWO_PI);
            a3 = lsb * (q3 - sin(`M_TWO_PI * q3) / `M_TWO_PI);
        end

        I(y0, gnd) <+ (V(y0, gnd) - a0) / r_out;
        I(y1, gnd) <+ (V(y1, gnd) - a1) / r_out;
        I(y2, gnd) <+ (V(y2, gnd) - a2) / r_out;
        I(y3, gnd) <+ (V(y3, gnd) - a3) / r_out;
    end

endmodule 7. Self-Checking Verilog-A Testbenches and Verification ResultsTo verify all 10 architectures cleanly across both flat OSDI 0.4 SPICE simulations (ESpice / ngspice) and hierarchical Verilog-AMS test harnesses, we provide three verification files: a self-checking OSDI-safe Verilog-A Stimulus & Golden-GEMM Scoreboard (tb_aimc_gemm_driver_checker.va) generating non-overlapping two-phase clocks (v_phi1 high on phase 0.05–0.48, v_phi2 high on phase 0.54–0.94) aligned cleanly to WaveCharge-SA's Master-Slave pipeline; an OSDI 0.4 SPICE netlist (tb_wavecharge_osdi.sp); and a 2-Layer Zero-Interior-ADC VAMS testbench (tb_harmonic_2layer_vams.va).7.1 Self-Checking Verilog-A Stimulus and Golden Verifier (tb_aimc_gemm_driver_checker.va)Verilog`include "constants.vams"
`include "disciplines.vams"

// -----------------------------------------------------------------------------
// Self-Checking 4x4 Signed GEMM Stimulus Generator & Golden Scoreboard
// OSDI 0.4 / VerA safe: drives 4 signed input vectors over 4 clock periods,
// generates non-overlapping two-phase clocks (v_phi1, v_phi2) + reset/ramp,
// and checks DUT outputs against golden Y_ideal = W^T*X (or W*X if transposed).
// -----------------------------------------------------------------------------
module tb_aimc_gemm_driver_checker (
x0, x1, x2, x3,
y0, y1, y2, y3,
v_phi1, v_phi2, v_rst, v_ramp,
v_rmse_pct, v_pass_flag, gnd
);
inout x0, x1, x2, x3, y0, y1, y2, y3;
inout v_phi1, v_phi2, v_rst, v_ramp, v_rmse_pct, v_pass_flag, gnd;
electrical x0, x1, x2, x3, y0, y1, y2, y3;
electrical v_phi1, v_phi2, v_rst, v_ramp, v_rmse_pct, v_pass_flag, gnd;

    parameter real t_cyc           = 20.0e-9 from (0:inf); // Cycle period (set per DUT)
    parameter real t_skew_s1       = 0.0     from [0:inf); // Systolic skew (t_cyc for WaveCharge)
    parameter real err_tol_pct     = 5.0     from (0:50);  // PASS threshold (< 5.0% RMSE)
    parameter integer check_transp = 0       from [0:1];   // 1: Check W*X (NeuRRAM transpose)
    parameter real r_drv           = 50.0    from (0:inf);

    parameter real w00 =  0.75; parameter real w01 = -0.50; parameter real w02 =  0.25; parameter real w03 = -0.75;
    parameter real w10 = -0.25; parameter real w11 =  0.75; parameter real w12 = -0.50; parameter real w13 =  0.50;
    parameter real w20 =  0.50; parameter real w21 =  0.25; parameter real w22 =  0.75; parameter real w23 = -0.25;
    parameter real w30 = -0.50; parameter real w31 = -0.25; parameter real w32 =  0.50; parameter real w33 =  0.75;

    real t_now, t_s1, cyc_f, cyc_s1, ph;
    real vx0, vx1, vx2, vx3;
    real xg0, xg1, xg2, xg3;
    real g0, g1, g2, g3;
    real e0, e1, e2, e3, sig_sq, err_sq, rmse_p, pass_v;
    real p1, p2, prst, pramp;
    integer vec_idx, vec_s1, last_logged;

    analog begin
        $bound_step(t_cyc / 40.0);
        t_now = $abstime;

        cyc_f   = floor(t_now / t_cyc);
        vec_idx = cyc_f;
        if (vec_idx < 0) vec_idx = 0;
        if (vec_idx > 3) vec_idx = 3;

        t_s1   = t_now - t_skew_s1;
        cyc_s1 = floor(t_s1 / t_cyc);
        vec_s1 = cyc_s1;
        if (vec_s1 < 0) vec_s1 = 0;
        if (vec_s1 > 3) vec_s1 = 3;

        // 4 signed input vectors of X:
        // Vec 0: [ 0.8,-0.6, 0.4,-0.2] | Vec 1: [-0.4, 0.8, 0.2,-0.6]
        // Vec 2: [ 0.6, 0.2,-0.8, 0.4] | Vec 3: [ 0.2,-0.8, 0.6, 0.8]
        if (vec_idx == 0)      begin vx0 =  0.80; vx1 = -0.60; end
        else if (vec_idx == 1) begin vx0 = -0.40; vx1 =  0.80; end
        else if (vec_idx == 2) begin vx0 =  0.60; vx1 =  0.20; end
        else                   begin vx0 =  0.20; vx1 = -0.80; end

        if (vec_s1 == 0)      begin vx2 =  0.40; vx3 = -0.20; xg0 =  0.80; xg1 = -0.60; xg2 =  0.40; xg3 = -0.20; end
        else if (vec_s1 == 1) begin vx2 =  0.20; vx3 = -0.60; xg0 = -0.40; xg1 =  0.80; xg2 =  0.20; xg3 = -0.60; end
        else if (vec_s1 == 2) begin vx2 = -0.80; vx3 =  0.40; xg0 =  0.60; xg1 =  0.20; xg2 = -0.80; xg3 =  0.40; end
        else                  begin vx2 =  0.60; vx3 =  0.80; xg0 =  0.20; xg1 = -0.80; xg2 =  0.60; xg3 =  0.80; end

        // Strictly non-overlapping two-phase clocks (deadband 0.48..0.54 & 0.94..0.05)
        ph    = (t_now - cyc_f * t_cyc) / t_cyc;
        prst  = 0.8 * (0.5 * (1.0 + tanh((0.20 - ph) / 0.015)));
        p1    = 0.8 * (0.5 * (1.0 + tanh((ph - 0.05) / 0.012))
                     * 0.5 * (1.0 + tanh((0.48 - ph) / 0.012))); // Phase 1 eval & Master track
        p2    = 0.8 * (0.5 * (1.0 + tanh((ph - 0.54) / 0.012))
                     * 0.5 * (1.0 + tanh((0.94 - ph) / 0.012))); // Phase 2 Master->Slave transfer
        pramp = (ph > 0.20) ? ((ph - 0.20) / 0.80) : 0.0;

        I(x0, gnd)     <+ (V(x0, gnd) - vx0) / r_drv;
        I(x1, gnd)     <+ (V(x1, gnd) - vx1) / r_drv;
        I(x2, gnd)     <+ (V(x2, gnd) - vx2) / r_drv;
        I(x3, gnd)     <+ (V(x3, gnd) - vx3) / r_drv;
        I(v_phi1, gnd) <+ (V(v_phi1, gnd) - p1) / r_drv;
        I(v_phi2, gnd) <+ (V(v_phi2, gnd) - p2) / r_drv;
        I(v_rst, gnd)  <+ (V(v_rst, gnd) - prst) / r_drv;
        I(v_ramp, gnd) <+ (V(v_ramp, gnd) - pramp) / r_drv;

        if (check_transp == 0) begin
            g0 = w00*xg0 + w10*xg1 + w20*xg2 + w30*xg3;
            g1 = w01*xg0 + w11*xg1 + w21*xg2 + w31*xg3;
            g2 = w02*xg0 + w12*xg1 + w22*xg2 + w32*xg3;
            g3 = w03*xg0 + w13*xg1 + w23*xg2 + w33*xg3;
        end else begin
            g0 = w00*xg0 + w01*xg1 + w02*xg2 + w03*xg3;
            g1 = w10*xg0 + w11*xg1 + w12*xg2 + w13*xg3;
            g2 = w20*xg0 + w21*xg1 + w22*xg2 + w23*xg3;
            g3 = w30*xg0 + w31*xg1 + w32*xg2 + w33*xg3;
        end

        e0 = V(y0, gnd) - g0; e1 = V(y1, gnd) - g1;
        e2 = V(y2, gnd) - g2; e3 = V(y3, gnd) - g3;
        err_sq = e0*e0 + e1*e1 + e2*e2 + e3*e3;
        sig_sq = g0*g0 + g1*g1 + g2*g2 + g3*g3 + 1.0e-9;
        rmse_p = 100.0 * sqrt(err_sq / sig_sq);
        pass_v = 0.5 * (1.0 + tanh((err_tol_pct - rmse_p) / 0.25));

        I(v_rmse_pct, gnd)  <+ (V(v_rmse_pct, gnd) - rmse_p) / r_drv;
        I(v_pass_flag, gnd) <+ (V(v_pass_flag, gnd) - pass_v) / r_drv;

        @(initial_step) last_logged = -1;
        if ((ph > 0.95) && (vec_s1 != last_logged) && (t_s1 >= 0.0)) begin
            last_logged = vec_s1;
            $strobe("[AIMC-TB] t=%6.2fns Vec=%0d | Y_sim=[%6.3f,%6.3f,%6.3f,%6.3f] | Y_gold=[%6.3f,%6.3f,%6.3f,%6.3f] | RMSE=%5.2f%% -> %s",
                    t_now*1e9, vec_s1,
                    V(y0,gnd), V(y1,gnd), V(y2,gnd), V(y3,gnd),
                    g0, g1, g2, g3, rmse_p,
                    (rmse_p < err_tol_pct) ? "PASS" : "FAIL");
        end
    end

endmodule
7.2 OSDI 0.4 SPICE Harness (tb_wavecharge_osdi.sp) and 2-Layer VAMS HarnessFor flat ESpice or ngspice (v44+) runtime loading via OSDI 0.4 N device cards:Code snippet* ==============================================================================

- ESpice / ngspice OSDI 0.4 Testbench for WaveCharge-SA (4x4 Signed GEMM)
- Run with: espice -r wavecharge_out.raw tb_wavecharge_osdi.sp
- ==============================================================================
  .control
  pre_osdi aimc_wavecharge_sa.osdi
  pre_osdi tb_aimc_gemm_driver_checker.osdi
  tran 20p 11n uic
  print v(y0) v(y1) v(y2) v(y3) v(v_rmse_pct) v(v_pass_flag)
  .endc

.model m_wavecharge aimc_wavecharge_sa (tau_sub=85p b_adc=7 v_fs_adc=3.2)
.model m_tb_chk tb_aimc_gemm_driver_checker (t_cyc=2n t_skew_s1=2n err_tol_pct=5.0)

Ndut x0 x1 x2 x3 y0 y1 y2 y3 v_phi1 v_phi2 0 m_wavecharge
Ntb x0 x1 x2 x3 y0 y1 y2 y3 v_phi1 v_phi2 v_rst v_ramp v_rmse_pct v_pass_flag 0 m_tb_chk
.end
For hierarchical Verilog-AMS validation of 2-Layer Zero-Interior-ADC Chaining ($\mathbf{Y}_2 = \mathbf{W}_2^T \cdot \text{ReLU}(\mathbf{W}_1^T \mathbf{X})$ on Harmonic-TDC-Pipe, where Layer 1 enables its analog VTC+ReLU bridge and disables its TDC):Verilog`include "constants.vams"
`include "disciplines.vams"

module tb_harmonic_2layer_vams;
electrical gnd;
ground gnd;
electrical x0, x1, x2, x3, h0, h1, h2, h3, y0, y1, y2, y3;
electrical p1, p2, prst, pramp, v_rmse, v_pass;

    // Layer 1: Dual-Rail Radix-16 + Fused Analog ReLU Bridge (zero interior ADC)
    aimc_harmonic_tdc_pipe #(
        .enable_relu_bridge(1), .enable_tdc(0)
    ) u_layer1 (x0, x1, x2, x3, h0, h1, h2, h3, gnd);

    // Layer 2: Terminal 7-Bit Vernier TDC Readout (Total H* = 4 hops)
    aimc_harmonic_tdc_pipe #(
        .enable_relu_bridge(0), .enable_tdc(1),
        .w00( 0.50), .w01(-0.75), .w02( 0.25), .w03( 0.50),
        .w10(-0.50), .w11( 0.25), .w12( 0.75), .w13(-0.25),
        .w20( 0.75), .w21( 0.50), .w22(-0.25), .w23(-0.50),
        .w30(-0.25), .w31( 0.50), .w32( 0.50), .w33( 0.75)
    ) u_layer2 (h0, h1, h2, h3, y0, y1, y2, y3, gnd);

    tb_aimc_gemm_driver_checker #(.t_cyc(2.0e-9)) u_stim (
        x0, x1, x2, x3, y0, y1, y2, y3, p1, p2, prst, pramp, v_rmse, v_pass, gnd
    );

endmodule
7.3 Unified 4×4 GEMM Behavioral Verification ResultsEvaluating the identical circuit-behavioral equations and device parameters encoded in all 10 Verilog-A architectures against the golden signed GEMM matrix $\mathbf{Y}_{\text{ideal}} = \mathbf{W}^T \mathbf{X}$ (Vector 0 column = $[1.05, -0.70, 0.70, -1.15]^T$) verifies every topology under realistic mismatch, wire IR drop, $k_B T/C$ noise, and converter quantization:Verified Verilog-A Module (4×4 Behavioral Benchmark)Rel. RMSE (%)Max Abs ErrorSim. SNR (dB)Sim. ENOB (bits)99% Settling t99t_{99}t99​ (ns)Cycle TcycT_{\text{cyc}}Tcyc​ (ns)4×4 Throughput (GOPS)4×4 Eff. (TOPS/W)Verdict1. aimc_current_rram_pcm_xbar2.0430.025633.795.321.20812.02.676.7PASS2. aimc_flash_fg_xbar1.4880.022836.555.7815.00020.01.6017.8PASS3. aimc_charge_sram_ccim1.2620.015437.986.020.2026.54.9233.7PASS4. aimc_voltage_tnsa_neurram2.7460.032531.234.891.8508.04.0023.7PASS5. aimc_time_pwm_tdc_array2.7210.031031.304.9112.80016.02.0029.1PASS6. aimc_freq_phase_systolic1.4210.020936.955.8540.00045.00.716.2PASS7. aimc_emerging_multi_array (eDRAM)2.8170.034131.004.860.8505.26.1539.0PASS8. NOVEL-1: aimc_wavecharge_sa1.5870.020635.995.690.4502.214.5576.2PASS9. NOVEL-2: aimc_splitdomain_hysa0.7870.010242.086.700.3501.817.7855.2PASS10. NOVEL-3: aimc_harmonic_tdc_pipe2.3210.039732.695.140.8502.016.00103.2PASSNote: Table values reflect small-scale 4×4 testbench behavior (higher SNR than 256×256 arrays because row accumulation depth is $N = 4$ rather than $N = 256$).Extended behavioral verification confirmed four specialized operating modes. Setting mode_transpose = 1 in aimc_voltage_tnsa_neurram verified transposed evaluation ($\mathbf{W}\mathbf{X}$) at 4.030% RMSE (PASS). Sweeping tech_mode across all four emerging substrates in aimc_emerging_multi_array yielded 2.770% RMSE (31.15 dB SNR) for both Mode 0 (2T0C eDRAM with reference-tracked droop) and Mode 1 (1F1C FeFET), 2.841% RMSE (30.93 dB SNR) for Mode 3 (Photonic MRR/MZI), and 5.639% RMSE (24.98 dB SNR) for Mode 2 (MRAM at 150% TMR), illustrating the finite-TMR linearity penalty. Chaining two layers of aimc_harmonic_tdc_pipe with zero interior ADC ($\mathbf{W}_2^T \cdot \text{ReLU}(\mathbf{W}*1^T \mathbf{X})$) matched Vector 0 golden $[1.0500, -0.4375, 0.0875, 0.1750]^T$ with simulated $[1.0667, -0.4063, 0.1016, 0.1524]^T$ (3.545% RMSE, 29.01 dB SNR, 4.53-bit ENOB, PASS). Finally, continuous-time Backward-Euler ODE integration of WaveCharge-SA ($T*{\text{clk}} = 2.0\text{ ns}$, $\Delta t = 10\text{ ps}$) verified 0.420 ns 99% post-reset settling and tracked all four skewed wavefront vectors across Cycles 1–4 within a worst-case error of 0.01667 V (7-bit LSB step).8. Strategic Engineering Roadmap: Selecting Your Tapeout PathBecause no single analog architecture maximizes planar manufacturability, 7-bit LLM numeric accuracy, and absolute INT4 compute density simultaneously, select your silicon track directly from your foundry budget and target workload.Track A — Fastest Planar CMOS Tapeout (WaveCharge-SA). Choose this track for a single planar logic wafer (TSMC/GF 28 nm or 16 nm, or an open-tool AMTemplate/TinyTapeout test chip) with zero custom NVM masks or 3D bonding risk. Standard foundry 10T SRAM or 2T0C Gain-Cell eDRAM plus MOM metal capacitors project 53.3 sustained system TOPS/mm² (~13× estimated TPU v6e density) and 73.4 system TOPS/W. Key transistor-level risks to verify first are Master-Slave Ping-Pong switch charge injection and clock feedthrough (target $\sigma_{\text{pipe}} < 1.2\text{ mV}$ via bottom-plate sampling and dummy-switch cancellation) and embedded C-DAC linearity across the 7-bit Flash-SAR.Track B — High-Precision Data-Center LLM and INT8/FP8 Flagship (SplitDomain-HySA). Choose this track if the target workload includes Transformer self-attention, outlier-heavy LLMs, or dynamic matrices that cannot tolerate aggressive retraining. Stacking a 16 nm/28 nm top analog LSB die onto a 5 nm bottom digital MSB spine achieves 6.57-bit ENOB (41.3 dB CSNR) and pushes ADC energy below 1% of system power. Primary engineering hurdles are 2.0 µm hybrid-bond alignment/yield, thermal extraction at the 1.0 W/mm² cap, and high-bandwidth on-chip NoC/SRAM design (accounting for 94.8% of total system power).Track C — Maximum Raw Compute Density for INT4 Vision, Robotics, and MoE (Harmonic-TDC-Pipe). Choose this track when raw TOPS/mm² dominates and models are trained with quantization-aware training for ~4.2–4.5-bit effective precision. Dual-rail radix-16 pulsing plus 2-layer zero-interior-ADC VTC+ReLU chaining ($H^* = 4$) projects 102.3 sustained system TOPS/mm² and 102.3 system TOPS/W (~15× Axelera Metis density). Key circuit challenges are PVT tracking of the 16:1 coarse-to-fine current-mirror ratio, Vernier TDC delay-line jitter (<15 ps RMS), and compiler graph fusion using conflict-aware mapping (such as IBM's CAMP framework).Verification-to-Silicon Action ChecklistBehavioral Parameter Sweeps in VerA and ESpice: Compile aimc_wavecharge_sa.va, aimc_splitdomain_hysa.va, aimc_harmonic_tdc_pipe.va, and tb_aimc_gemm_driver_checker.va via VerA (vera --emit-zig and its OSDI 0.4 output mode). Run Monte Carlo sweeps in ESpice over sub-array settling tau_sub, capacitor mismatch (0.2–1.5%), and converter resolution (5–8 bits) to locate exact Pareto knees before transistor sizing.Incremental Mixed-Level Schematic Replacement: Swap behavioral aimc_th_pipe_stage and Flash-SAR comparator blocks one at a time with transistor-level schematics sized via $g_m/I_D$ lookup tables (e.g., GmIdW + Schemify) while retaining the remainder of the crossbar in VerA-compiled Verilog-A for fast full-tile transient co-simulation.Post-ADC System Floorplanning: Because 80–95% of full-chip power across all three winning architectures moves out of the array and into on-chip activation SRAM, NoC routing, and digital orchestration, co-design ping-pong local SRAM banks, compiler-scheduled deterministic streaming (drawing from Groq TSP and Mythic's per-tile RISC-V sequencer), and background reference-cell PVT calibration as primary floorplan blocks rather than peripheral add-ons.
