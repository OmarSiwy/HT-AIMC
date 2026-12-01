# Application: 3D hybrid bonding (saved at the user's request, 2026-12-01)

User: "Is how we apply it, however, it is not involved in the design. Save that because thats a very interesting application piece."
So this is a way to deploy the tile, not a design input: no architecture choice, area, TOPS or Verilog-A in this project depends on it.

![3D hybrid bond](application_3d_hybrid_bond.png)

What the picture shows: a top die with the analog LSB charge array; hybrid-bond vias; a bottom die with the digital MSB spine and a block labelled 5-bit Flash-SAR + adder.
Source: the SplitDomain-HySA proposal in `GEMINI.md` section 3.2 (AI-written). Its figures (16 nm analog on 5 nm digital, 2.0 um via pitch, 34.2 system TOPS/mm2, 6.57-bit ENOB) are that document's projections. Nobody here has checked them.

What would have to be true to use it (open, not studied):
- The tile splits each weight into a digital MSB part and an analog LSB part. The tile chosen here may not: c01 keeps the whole 4-bit weight in the analog array.
  Without that split, the same bonding still applies as "analog array above, converters and digital logic below".
- Bond pitch against column pitch, via capacitance on the line (it adds to C_line and so costs signal), heat through the stack, and a process that offers it. sky130A and ASAP7 do not.
- Our own hybrid views (n04, n08: digital MSB, analog LSB, one planar die) lost on TOPS in 100 mm2 on sky130 because the digital part was 53 to 67 % of the tile. Moving that part to another die is what this picture would change.
