> **Note (2026-12-01).** The projections below use typed, unmeasured constants (16 nm and 3 nm-class guesses). They are kept for their method. For measured or simulated numbers see `docs/architecture`.

# Compute density: TOPS/mm² against competitors

## Summary

- **Array against array**, our analog arrays are about **4x to 22x denser** than digital arrays at nominal assumptions,
  and **1.2x to 7x** at pessimistic ones, depending on which digital macro is the comparison.
  Against TSMC's newest measured macro (2 nm, VLSI 2026, 511.9 TOPS/mm²) the margin is **4.0x nominal and 1.2x pessimistic**.
- **Array against whole GPU chip** the ratio is hundreds, but that compares a bare array with a die that also holds caches,
  I/O, schedulers and register files. It is not a fair comparison. It shows only that the H100's whole peak rate fits in
  about 1 mm² of analog array (3 mm² pessimistic), before any of that surrounding logic.
- **With weights streamed from HBM the advantage reverses**: an analog array must be rewritten when its weights change,
  and at batch 64 it computes only 2 % of the time. Keeping pace with the memory took 112 mm² of analog
  array against 15 mm² of digital.
- **With weights resident, storage sets the area**: about 0.5 µm² per weight cell, so a 70B model needs about
  35,000 mm² (about 62 dies of 800 mm²). A denser resident cell (gain cell, flash,
  weights fixed in the mask) is the lever, not more arithmetic density.

## 1. Array level: one 4096 x 4096 layer

This study's projection (`sim/scale_codesign.py`), INT4 weights x 8-bit activations, converters included.
"Pessimistic" uses a 1.2 µm² cell, 800 µm² converters, 2x energy and a 1.5 ns issue interval.

| Array | TOPS/mm² | Pessimistic | Basis |
|---|---|---|---|
| Analog c03, log ramp | 2,876 | 838 | projected, this study |
| Analog c01, tall array | 2,024 | 613 | projected, this study |
| Analog c04, base + border | 1,993 | 603 | projected, this study |
| Analog c01, 2 slices for 8-bit weights | about 1,012 | about 306 | estimate: half of c01 |
| Digital INT4 x 8 b tree, 0.8 V, 2 GHz | 304 | | projected, this study |
| Digital INT8 x 8 b tree, 0.8 V, 2 GHz | 162 | | projected, this study |
| TSMC 2 nm digital CIM compiler (VLSI 2026) | 511.9 | | measured; precision not stated in the source found |
| TSMC 3 nm digital CIM, INT8 (VLSI 2025) | 90.2 | | measured, at 1.1 V |
| TSMC 3 nm digital CIM, INT12 (ISSCC 2024) | 55.0 | | measured |

Margins of analog c01:

| Against | Nominal | Pessimistic | Note |
|---|---|---|---|
| TSMC 2 nm macro, 511.9 | 4.0x | 1.2x | precision of the 2 nm figure unknown here |
| Our digital INT4 model, 304 | 6.7x | 2.0x | same precision |
| TSMC 3 nm INT8 macro, 90.2 | 22x | 6.8x | INT4 vs INT8 weights |
| TSMC 3 nm INT8 macro, with 2 slices for 8-bit weights | 11x | 3.4x | same weight precision |

The same TSMC 2 nm macro reports 234.4 TOPS/W, against this study's projected 1,940 TOPS/W for c01 (8.3x).

## 2. Whole chips (not comparable with section 1)

Dense peak divided by die area. GPU dies hold far more than arithmetic.

| Chip | Dense peak, TOPS | Die area, mm² | TOPS/mm² | c01 array / chip | c01 array area for the chip's whole peak |
|---|---|---|---|---|---|
| H100 SXM, FP8 dense | 1,979 | 814 | 2.43 | 832x | 0.98 mm² (3.2 pessimistic) |
| A100 SXM, INT8 dense | 624 | 826 | 0.76 | 2,679x | 0.31 mm² (1.0 pessimistic) |
| B200, FP8 dense | 4,500 | 1,600 | 2.81 | 720x | 2.22 mm² (7.3 pessimistic) |
| B200, FP4 dense | 9,000 | 1,600 | 5.62 | 360x | 4.45 mm² (14.7 pessimistic) |

B200 is two dies of roughly 800 mm² each; about 1,600 mm² in total is used here.

## 3. Why density is not the headline

- **Weights streamed** (Llama 2 70B shapes, batch 64, 8 TB/s): the arithmetic is far faster than the memory can feed. An
  analog array is rewritten for every weight load, so it computes 2 % of the time, and it takes
  112 mm² (6.6 arrays of 4096 x 4096) to keep pace, against 15 mm² for a digital tree that streams
  weights through. `sim/ml_bench.py`.
- **Weights resident**: area is set by how many weights the chip must hold, about 35,000 mm² for 70B
  weights at 0.5 µm² per 4-bit cell.

## Limits

- The analog figures are projections from first-order models with assumed areas (cell 0.5 µm², converter 400 µm²),
  not layout or silicon. The pessimistic column shows how much they can move.
- The analog and digital-model figures are array-level: no SRAM buffers, clocking, control or I/O.
- The 2 nm TSMC figure is from the VLSI 2026 figure caption; its operand precision and voltage were not in the source found.

## Sources

- TSMC 2 nm DCIM compiler, VLSI 2026 paper C8.1, Fujiwara et al.: https://www.vlsisymposium.org/wp-content/uploads/2026/04/C8.1-images-with-captins.docx
- TSMC 3 nm INT8/FP16 DCIM compiler, VLSI 2025 paper C1-1 (124.6 TOPS/W at 0.5 V, 90.2 TOPS/mm²): https://www.vlsisymposium.org/wp-content/uploads/VLSI2025_Advanceprogram0425.pdf
- TSMC 3 nm INT12 DCIM macro, ISSCC 2024 paper 34.4 (55.0 TOPS/mm²): https://ieeexplore.ieee.org/document/10454556
- H100 SXM FP8 dense 1,979 TFLOPS: https://inferencex.semianalysis.com/chips/h100
- GH100 die 814 mm²: https://techpowerup.com/gpu-specs/nvidia-gh100.g1011
- A100 INT8 624 TOPS dense: https://www.nvidia.com/en-us/data-center/a100/ ; GA100 die 826 mm²: https://www.anandtech.com/show/16792
- B200 dense 4,500 FP8 / 9,000 FP4 TFLOPS: https://inferencex.semianalysis.com/chips/b200
- B200 about 1,600 mm² across two dies: https://www.electronicdesign.com/technologies/embedded/article/21284968/electronic-design-nvidias-blackwell-gpu-driving-the-future-of-ai
- This study's projections: `sim/scale_codesign.py`, `sim/ml_bench.py`, results in `sim/results/`.
