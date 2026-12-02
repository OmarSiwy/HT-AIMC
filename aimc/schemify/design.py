"""One place for the corrected Free tile's parameters. Every block, bench and the scorecard read them.
Correction to the proposal: row wires rest at VDD/2 and step to VDD (bit of a positive x) or 0 (negative x); A_i and B_i move oppositely,
so a cell computes signed products (the proposal's 0 -> VDD wires lose every negative product: sign_* benches)."""
K = 3.5                      # every capacitor (cell sub-caps, C_h, C_int, CDAC) x K against the proposal: the signal per unit halves, noise must fall by ~1.9x (n <= 1.3 at SS 125 C)
CMIN = 77.42e-18*K           # smallest MOM sub-cap
CH = 280e-15*K               # hold capacitor per side
CINT = 210e-15*K             # fine comparator integration cap per side
KCMP = K                     # fine comparator stage-1 width scale (keeps integration time)
ROWS_PER_LINE = 32           # line A: rows 0..31, line B: rows 32..63 (B's rows have A_i/B_i swapped), one conversion of A - B per 64 rows
SEGS = 16                    # row driver segments per 256-column row
NCH = 6                      # interleaved SAR channels per 64-row block
MOM_DENS = 5.0               # fF/um2, M2-M7 stacked (proposal, assumed)
MOS_DENS = 45.0              # fF/um2 (assumed, 22 pessimistic)
CORNERS = {'tt27': ('tt', 27, 0.70, 0.375), 'ssm40': ('ss', -40, 0.63, 0.345), 'ss125': ('ss', 125, 0.63, 0.315), 'ff125': ('ff', 125, 0.77, 0.295)}   # model, T, VDD, V_cm
BAR = {'tt27': (880, 25500), 'ssm40': (714, 20700), 'ss125': (714, 20700), 'ff125': (983, 28500)}   # digital: TOPS at 256 x 256, TOPS in 100 mm2
