# 3. Why it wins: seven ideas, with the evidence and the limits

Each section says the intuition first, then what was measured, then **where the idea stops working**. The last part is the one to keep when you design something new.

![evolution](figures/evolution.svg)

## 1. Count passes before circuits
**Intuition.** TOPS = (multiplies per pass) / (time per pass x number of passes). Halving the passes buys as much as halving the cycle time, and costs no speed.
**Measured.** c01 needs 2 passes for a 6-bit word (3 + 3 magnitude bits); the same cells with a 31-level row DAC need 1. A x2.0 and B x1.67 at all five corners [sim, 2nd].
**Why it does not cost accuracy.** A multi-pass word multiplies the high digit's error by its weight; one conversion of the whole word does not. Both reach the same signal per LSB on the line.
**Where it stops.** The level bus. 31 levels need a follower per level and a settling error under about 0.5 % of full scale; the two row wires must match to 0.25 %. A bit-serial row DAC does not have this problem.

## 2. Sum where the signal is strongest, and only once
**Intuition.** Every time a partial sum is copied (a hop, a buffer, a sample-and-hold) it picks up noise, offset and gain error. Sum in charge on the line; copy it as few times as possible.
**Measured.** A chain of active hold stages needs a follower that works at the line level. The simulated one works from 0.54 to 0.82 V while c01's lines sit at 1.30 to 1.67 V, and its gain error (3 % costs 2.2 to 2.5 dB) and 5 mW each make it lose [sim].
**Where it stops.** If the capacitors were large enough (5.9 pF per hold for a tenth of an LSB) and gain tracked to 0.5 %, a hop chain works. n01 uses this family and loses on area instead.

## 3. Rows per line and rows per conversion are two different numbers
**Intuition.** Rows per line set how far one product moves the line (volts per unit = 1 / rows). Rows per conversion set how many converters you need. Tie them together and you must choose between signal and area. Untie them and you can have both: short lines, summed at the converter.
**Measured.** sota-wave's rule: noise of one conversion in product units at most 1.64, 1.93, 1.87 for 64, 128, 256 rows per conversion [model]; a 64-row line against a dummy misses it (2.36), c05's two 32-row lines meet it (1.41). Combined by wiring the two lines to the two comparator inputs, with **no** added stage.
**Where it stops.** The swing: half the rows per line doubles each line's excursion per unit. 32 rows already exceed the headroom at the largest range on sky130 ([02](02-winner-c05.md#what-is-not-known)).

## 4. A dummy line is wasted signal
**Intuition.** A single-ended line needs a reference, and the usual one is a copy with no signal (a dummy), which adds noise and area and carries nothing. A second *signal* line with the opposite sign is a reference that carries half of the answer.
**Measured.** c05 removes the dummy at no extra converter. Same converter count as c01 (8192 for 256 x 256) with half the line length.
**Where it stops.** It needs the two lines to match: gain error above about 1.5 % costs more than it returns.

## 5. Count every sampled node
**Intuition.** Opening a switch leaves `kT / C` on the capacitor it was connected to. A converter that samples a line onto its own 107 fF does so every time, twice (A and B). 310 uV is about four times the line's own kT/C (85 uV).
**Measured.** c01: 27.1 dB without it, **24.0 dB with it** [2nd: sota-wave in ngspice and numpy, the orchestrator from first principles and in its own model]. A bigger CDAC does not fix it: it loads the line and lowers the signal (500 fF: 24.2 dB).
**Where it stops.** It is why the pair (two nodes against two 32-row lines, unit doubled) beats everything with the same nodes. It was also the project's most expensive miss: every model before sota-wave's left it out.

## 6. Quantise by powers of two, and design the converter for the worst layer
**Intuition.** Multipliers and real-valued ranges are area. A power-of-two range is a shift.
**Measured.** A power-of-two output range passes at 27 to 29 dB; one fixed scale passes for c01 with 0.5 dB of margin [model, 2nd, without sampling noise]; a 7-bit converter fails (25.5 dB, D 0.051) [model]. The network has 13 layers and 11 of them have 64 rows, so the worst layer, not the average, decides.
**Where it stops.** Layers with fewer rows than one conversion gain nothing from a larger block.

## 7. Let the digital part be small
**Intuition.** In 130 nm, digital is the loser on area and energy per operation, so any analog tile that leaves the digital bookkeeping small wins.
**Measured.** Hybrid tiles (digital MSBs, n04 and n08) lose because their digital part is 53 to 67 % of the tile; c05 has only a shift and adders [derived].
**Where it stops.** At 7 nm this argument reverses. Logic shrinks about a hundredfold per operation and gets ten times faster; capacitors and noise do not. See [07](07-asap7.md).
