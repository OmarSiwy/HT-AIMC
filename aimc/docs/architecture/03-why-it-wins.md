# 3. Why it wins: six ideas, with the evidence and the limits

![evolution](figures/evolution.svg)
Each section: the intuition, what was measured, and **where it stops working**.

## 1. Count passes before circuits
**Intuition.** Halving the passes is worth as much as halving the cycle and costs no speed. **Measured.** c01 (two passes) 7,600 TOPS in 100 mm2, c01p (one pass, same line) 12,200; the pair of 32: one pass gives 30,000, two passes 18,500 [model]. **Why accuracy survives.** One conversion of a whole word does not multiply the high digit's error. **Stops.** The level bus: 31 levels need a settling error under about 0.5 % of full scale and the two row wires must match to about 0.25 %.

## 2. Use both inputs of the converter for signal
**Intuition.** A single-ended line needs a reference; the usual one is a dummy line that only adds noise and area. A second signal line of opposite sign is a reference that carries half the answer. **Measured.** c01p to the pair: 12,200 to 30,000 to 38,600 as the pair grows. **Stops.** The two lines must match (gain error above about 1.5 % costs more than it returns).

## 3. Rows per line and rows per conversion are two different numbers
**Intuition.** Rows per line set how far one product moves the line; rows per conversion set the converter count. Make them independent and you can buy converters with line length. **Measured.** Pairs of 16, 32, 64 and 128 rows give 16,700, 30,000, 38,600 and 27,200. **Stops.** Past 128 rows per conversion the noise allowance stops growing while the line capacitor keeps growing. The optimum on ASAP7 is a pair of 64 (128 rows per conversion).

## 4. Let the capacitor be cheap, then size for noise
**Intuition.** kT/C noise only cares about capacitance. Where the capacitor is dense (a MOS gate, 45 fF/um2 against a few for metal), the area of a converter stops mattering and the architecture can have few, big, accurate ones. **Measured.** at 22 fF/um2 the tile loses 43 % of its TOPS in 100 mm2 and falls below digital [sim for density, model for the rest]. **Stops.** Swing: a MOS capacitor is flat only in a 0.20 to 0.25 V window, so the signal is small and the capacitor has to grow as 1 / swing squared. The row levels must be pre-distorted; without it the tile fails ([05](05-combine.md)).

## 5. Count every sampled node
**Intuition.** A converter that samples a line onto its own capacitor leaves kT/C behind every time, on every node. **Measured.** On ASAP7 the sampling term is the largest (1.5 of the 2.0 units; line 0.75, comparator 1.1) [model]. Earlier designs of this cell that ignored it failed by 3 dB. **Stops.** Nothing: it is arithmetic. It is also why shorter lines and bigger hold capacitors trade against each other.

## 6. Sum where the signal is strongest, and only once
**Intuition.** Every copy of a partial sum (a hop, a buffer, a hold) adds noise, gain error and power. Charge on the line is free to add; stages are not. **Measured.** A chain of active hold stages needs large hold capacitors, 3 % gain error costs 2 dB, and a follower at the line level is hard to build; the pair does the same job with no stage. **Stops.** The pair cannot add more than two lines per converter without extra comparator cores or levels. `quad 32x4` (two cores) is within 7 % of the winner, and is worth a look.
