# Notes

**3D hybrid bonding is an application, not a design input.** The winner keeps the whole weight in the analog array; bonding it to a digital die would put converters and adders underneath. Open questions: bond pitch against column pitch, via capacitance on the line, heat through the stack. ![3D bond](architecture/figures/3d_hybrid_bond.png)

**Earlier projections (typed constants, not measured):** the analog array was 4 to 22 times denser than digital at nominal assumptions and 1.2 to 7 times at pessimistic ones; with weights streamed from memory the advantage reverses (the array computes 2 % of the time at batch 64), and with weights resident, storage sets the area (about 0.5 um2 per weight). Use them for the shape of the argument only.
