* poly resistors ll
.option scale=1.0u
.lib "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice" ll
vr0_0 r0_0 0 0.1
xr0_0 r0_0 0 0 sky130_fd_pr__res_xhigh_po_0p35 w=0.35 l=5.0
vr0_1 r0_1 0 0.1
xr0_1 r0_1 0 0 sky130_fd_pr__res_xhigh_po_0p35 w=0.35 l=20.0
vr1_0 r1_0 0 0.1
xr1_0 r1_0 0 0 sky130_fd_pr__res_xhigh_po_0p69 w=0.69 l=5.0
vr1_1 r1_1 0 0.1
xr1_1 r1_1 0 0 sky130_fd_pr__res_xhigh_po_0p69 w=0.69 l=20.0
vr2_0 r2_0 0 0.1
xr2_0 r2_0 0 0 sky130_fd_pr__res_high_po_0p35 w=0.35 l=5.0
vr2_1 r2_1 0 0.1
xr2_1 r2_1 0 0 sky130_fd_pr__res_high_po_0p35 w=0.35 l=20.0
vr3_0 r3_0 0 0.1
xr3_0 r3_0 0 0 sky130_fd_pr__res_high_po_0p69 w=0.69 l=5.0
vr3_1 r3_1 0 0.1
xr3_1 r3_1 0 0 sky130_fd_pr__res_high_po_0p69 w=0.69 l=20.0
vr4_0 r4_0 0 0.1
xr4_0 r4_0 0 0 sky130_fd_pr__res_high_po_1p41 w=1.41 l=5.0
vr4_1 r4_1 0 0.1
xr4_1 r4_1 0 0 sky130_fd_pr__res_high_po_1p41 w=1.41 l=20.0
.control
op
print i(vr0_0)
print i(vr0_1)
print i(vr1_0)
print i(vr1_1)
print i(vr2_0)
print i(vr2_1)
print i(vr3_0)
print i(vr3_1)
print i(vr4_0)
print i(vr4_1)
.endc
.end
