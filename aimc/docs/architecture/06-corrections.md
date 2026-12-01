# 6. What we got wrong, and how it was found

Kept because these are the mistakes a later architect will repeat. Each was once quoted as a result. Items are in [`docs/log/ASK.md`](../log/ASK.md).

| Claim that was wrong | Truth | How it was found |
|---|---|---|
| c01 passes accuracy (27 dB) | 24.0 dB once the converter node's own kT/C is counted | an agent asked where a converter's noise enters; ngspice `.noise`, numpy time domain and first principles agree; every earlier model had left it out (item 32) |
| one pass per word is better than c01 on accuracy | it is 0.3 to 0.4 dB worse: its level range had been 10 % too large (and so had ours) | its own author checked the level scale (item 31, 33) |
| c01's reference power is 7.5 W | 48.9 W with a follower bus that settles | transistor simulation of the bus (item 31) |
| n01 leads digital by 1.5x at equal area | inclusive area puts it at 46 against 42; NR 16 is behind it | recounting pass recombination, adders, spacing rule (item 13) |
| MIM plates 0.84 um apart | 1.2 um when separately driven; cells +38 % | reading the KLayout deck (item 11). The kit card still lacks the rule |
| digital native_fast 97.9 TOPS | the path between two column registers was never a timing endpoint; resized it recovers to 98 but the first netlists were invalid | its author, while redoing area (items 11, 18) |
| a10 is a digital bar | its 2-pass rows need a bias constant that is not in its area: D 0.0726 | a power-of-two LSB test (item 10) |
| at ASAP7 digital beats c01 by 5 to 16 times | capacitors were assumed metal; MOS capacitors are 45 fF/um2, which leaves it open | the user's MOSCAP question (items 28, 29) |
| c01's capacitors need 300 pF per tile at 0.7 V | 152 pF by arithmetic; 200 to 300 pF with the real flat window | recomputed the same hour (items 28, 30) |
| the flat window of every MOS capacitor is the typical-corner value | worst of nine corners: 0.20 V (nmos), 0.25 V (pmos_slvt) | recomputed from saved data (item 30) |
| c05's accuracy is 28.1 dB | 27.4 dB: same level-scale mistake | the author of the one-pass study (item 33) |
| the Gemini survey's tiles beat c01 | none does; its three projections cite a source that reads `unknown_url` | reading its works cited (item 26) |
| droop is unmeasured for c01 | it was simulated at 10 of 12 corners and is small except at hot fast-PMOS; the sampling switch mismatch is not | reading the saved files of an agent stopped before reporting (this documentation, 2026-12-01) |

## Process lessons
- **Re-hash what an agent delivers when you commit, not when you read it.** A kit card was committed beside a different script (items 8).
- **Read the log of the whole run, not its tail.** A search's passing designs were mis-stated from three lines (item 20).
- **A check written by the author of the thing it checks is not a check.** The sampling noise, the area recounts and the timing endpoint were all found by a second program or a second agent.
- **Never commit a directory another agent is writing.** It happened twice.
- **`floor.py`'s `best` ignores the per-layer row.** Read `mappings`.
