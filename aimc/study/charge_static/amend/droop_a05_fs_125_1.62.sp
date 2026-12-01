* hold
.option scale=1.0u reltol=1e-5 vntol=1e-9 abstol=1e-14 gmin=1e-15 chgtol=1e-18
.param mc_mm_switch=0
.param mc_pr_switch=0
* MOSFET
.include "/nix/store/53z0486rs3vp90aw7i6xf06xhjynaymv-sky130A/sky130A/libs.tech/ngspice/corners/fs.spice"
* Resistor/Capacitor
.include "/nix/store/53z0486rs3vp90aw7i6xf06xhjynaymv-sky130A/sky130A/libs.tech/ngspice/r+c/res_typical__cap_typical.spice"
.include "/nix/store/53z0486rs3vp90aw7i6xf06xhjynaymv-sky130A/sky130A/libs.tech/ngspice/r+c/res_typical__cap_typical__lin.spice"
* Special cells
.include "/nix/store/53z0486rs3vp90aw7i6xf06xhjynaymv-sky130A/sky130A/libs.tech/ngspice/corners/fs/specialized_cells.spice"

.temp 125
vdd vdd 0 1.62
vr vr 0 1.4580000000000002
vg g 0 pwl(0 0 1.06297e-09 0 1.08297e-09 1.62 1.49624e-09 1.62 1.51624e-09 0)
vs s 0 pwl(0 0 1.43624e-09 0 1.45624e-09 1.62)
voff off 0 1.62
vb0 b0 0 pwl(0 0 1.09297e-09 0 1.11297e-09 0 1.47624e-09 0 1.49624e-09 0)
cb0 b0 l0 3.92731e-14
cl0 l0 0 3.92731e-14
vgr0 g gr0 0
vgs0 s gs0 0
xr0_0 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_1 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs0_0 d0 gs0 l0 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs0_1 d0 gs0 l0 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs0_2 d0 gs0 l0 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs0_3 d0 gs0 l0 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
cd0 d0 0 4.14213e-14
vb1 b1 0 pwl(0 0 1.09297e-09 0 1.11297e-09 -1.15499 1.47624e-09 -1.15499 1.49624e-09 0)
cb1 b1 l1 3.92731e-14
cl1 l1 0 3.92731e-14
vgr1 g gr1 0
vgs1 s gs1 0
xr1_0 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_1 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs1_0 d1 gs1 l1 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs1_1 d1 gs1 l1 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs1_2 d1 gs1 l1 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs1_3 d1 gs1 l1 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
cd1 d1 0 4.14213e-14
vb2 b2 0 pwl(0 0 1.09297e-09 0 1.11297e-09 -0.577494 1.47624e-09 -0.577494 1.49624e-09 0)
cb2 b2 l2 3.92731e-14
cl2 l2 0 3.92731e-14
vgr2 g gr2 0
vgs2 s gs2 0
xr2_0 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_1 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs2_0 d2 gs2 l2 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs2_1 d2 gs2 l2 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs2_2 d2 gs2 l2 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs2_3 d2 gs2 l2 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
cd2 d2 0 4.14213e-14
vb3 b3 0 pwl(0 0 1.09297e-09 0 1.11297e-09 -0.288747 1.47624e-09 -0.288747 1.49624e-09 0)
cb3 b3 l3 3.92731e-14
cl3 l3 0 3.92731e-14
vgr3 g gr3 0
vgs3 s gs3 0
xr3_0 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_1 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs3_0 d3 gs3 l3 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs3_1 d3 gs3 l3 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs3_2 d3 gs3 l3 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs3_3 d3 gs3 l3 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
cd3 d3 0 4.14213e-14
vb4 b4 0 pwl(0 0 1.09297e-09 0 1.11297e-09 0.288747 1.47624e-09 0.288747 1.49624e-09 0)
cb4 b4 l4 3.92731e-14
cl4 l4 0 3.92731e-14
vgr4 g gr4 0
vgs4 s gs4 0
xr4_0 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_1 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs4_0 d4 gs4 l4 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs4_1 d4 gs4 l4 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs4_2 d4 gs4 l4 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs4_3 d4 gs4 l4 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
cd4 d4 0 4.14213e-14
vb5 b5 0 pwl(0 0 1.09297e-09 0 1.11297e-09 0.577494 1.47624e-09 0.577494 1.49624e-09 0)
cb5 b5 l5 3.92731e-14
cl5 l5 0 3.92731e-14
vgr5 g gr5 0
vgs5 s gs5 0
xr5_0 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_1 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs5_0 d5 gs5 l5 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs5_1 d5 gs5 l5 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs5_2 d5 gs5 l5 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs5_3 d5 gs5 l5 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
cd5 d5 0 4.14213e-14
vb6 b6 0 pwl(0 0 1.09297e-09 0 1.11297e-09 1.15499 1.47624e-09 1.15499 1.49624e-09 0)
cb6 b6 l6 3.92731e-14
cl6 l6 0 3.92731e-14
vgr6 g gr6 0
vgs6 s gs6 0
xr6_0 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_1 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs6_0 d6 gs6 l6 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs6_1 d6 gs6 l6 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs6_2 d6 gs6 l6 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs6_3 d6 gs6 l6 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
cd6 d6 0 4.14213e-14
vb7 b7 0 pwl(0 0 1.09297e-09 0 1.11297e-09 0 1.47624e-09 0 1.49624e-09 0)
cb7 b7 l7 3.92731e-14
cl7 l7 0 3.92731e-14
vgr7 g gr7 0.00444396
vgs7 s gs7 0
xr7_0 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_1 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs7_0 d7 gs7 l7 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs7_1 d7 gs7 l7 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs7_2 d7 gs7 l7 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs7_3 d7 gs7 l7 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
cd7 d7 0 4.14213e-14
vb8 b8 0 pwl(0 0 1.09297e-09 0 1.11297e-09 0 1.47624e-09 0 1.49624e-09 0)
cb8 b8 l8 3.92731e-14
cl8 l8 0 3.92731e-14
vgr8 g gr8 0
vgs8 s gs8 0.00314236
xr8_0 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_1 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs8_0 d8 gs8 l8 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs8_1 d8 gs8 l8 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs8_2 d8 gs8 l8 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs8_3 d8 gs8 l8 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
cd8 d8 0 4.14213e-14
.control
set noaskquit
set num_threads=1
tran 10p 1.74354e-08 0 20p
wrdata out.txt v(l0) v(d0) v(l1) v(d1) v(l2) v(d2) v(l3) v(d3) v(l4) v(d4) v(l5) v(d5) v(l6) v(d6) v(l7) v(d7) v(l8) v(d8)
quit
.endc
.end
