# 6. What we got wrong, and how it was found

Each was once quoted as a result.

| Claim that was wrong | Truth | How it was found |
|---|---|---|
| a tall charge line passes accuracy | it failed by 3 dB once the converter node's own kT/C was counted; every earlier model had left it out | asking where a converter's noise enters, in three independent ways |
| one pass per word is more accurate | it is slightly worse: its level range had been set 10 % too high (and so had our own model) | the author checked the scale |
| digital beats this cell by 5 to 16 times at 7 nm | capacitors were assumed metal; MOS gate capacitors are 45 fF/um2 and reverse it | the question "why not MOS capacitors?" |
| a pair of lines counts one sampled node | four lines into one converter need four sampled nodes and two comparator cores | rereading the model before the first ASAP7 ranking |
| the digital tile we synthesised is the bar | it was not timing-driven: 280 ps per stage whatever the pipelining. A carry-save generator scaled from an earlier study is a third faster per area | the sweep showed no change |
| the winner is at `n = 2.25` (40,400 TOPS in 100 mm2) | 2.0: the first calibration used 96 sequences and 2 draws; at 192 x 4 the margin was gone | running the full budget |
| the winner loses at the slow corner | the model added the latch's regeneration to a decision time that already contained it; simulated, the slow corner is 20 % ahead | simulating the comparator at the winner's own capacitance and corners |
| flat windows of MOS capacitors | the typical corner's window is not the worst; nine corners give 0.20 to 0.25 V | recomputing from the data |

**Process lessons.** A second program that shares none of the first one's code finds what review does not. Calibrate at full budget before ranking. Check every figure in a document against the file it came from before publishing it: several numbers on these pages were wrong in draft.
