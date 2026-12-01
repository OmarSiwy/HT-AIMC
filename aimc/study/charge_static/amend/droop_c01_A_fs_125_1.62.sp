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
vg g 0 pwl(0 0 1.30002e-09 0 1.32002e-09 1.62 2.6594e-09 1.62 2.6794e-09 0)
vs s 0 pwl(0 0 2.5994e-09 0 2.6194e-09 1.62)
voff off 0 1.62
vb0 b0 0 pwl(0 0 1.33002e-09 0 1.35002e-09 0 2.6394e-09 0 2.6594e-09 0)
cb0 b0 l0 6.85677e-13
cl0 l0 0 6.85677e-13
vgr0 g gr0 0
vgs0 s gs0 0
xr0_0 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_1 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_2 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_3 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_4 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_5 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_6 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_7 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_8 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_9 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_10 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_11 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_12 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_13 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_14 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_15 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_16 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_17 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_18 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_19 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_20 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_21 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_22 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_23 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_24 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_25 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_26 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_27 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_28 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_29 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_30 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr0_31 l0 gr0 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs0_0 d0 gs0 l0 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
cd0 d0 0 1.07106e-13
xo0_0 o0 off l0 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo0_1 o0 off l0 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo0_2 o0 off l0 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo0_3 o0 off l0 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo0_4 o0 off l0 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo0_5 o0 off l0 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo0_6 o0 off l0 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
co0 o0 0 7.49744e-13
.ic v(o0)=1.4580000000000002
vb1 b1 0 pwl(0 0 1.33002e-09 0 1.35002e-09 -0.272502 2.6394e-09 -0.272502 2.6594e-09 0)
cb1 b1 l1 6.85677e-13
cl1 l1 0 6.85677e-13
vgr1 g gr1 0
vgs1 s gs1 0
xr1_0 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_1 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_2 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_3 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_4 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_5 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_6 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_7 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_8 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_9 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_10 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_11 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_12 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_13 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_14 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_15 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_16 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_17 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_18 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_19 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_20 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_21 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_22 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_23 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_24 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_25 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_26 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_27 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_28 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_29 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_30 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr1_31 l1 gr1 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs1_0 d1 gs1 l1 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
cd1 d1 0 1.07106e-13
xo1_0 o1 off l1 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo1_1 o1 off l1 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo1_2 o1 off l1 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo1_3 o1 off l1 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo1_4 o1 off l1 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo1_5 o1 off l1 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo1_6 o1 off l1 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
co1 o1 0 7.49744e-13
.ic v(o1)=1.4580000000000002
vb2 b2 0 pwl(0 0 1.33002e-09 0 1.35002e-09 -0.136251 2.6394e-09 -0.136251 2.6594e-09 0)
cb2 b2 l2 6.85677e-13
cl2 l2 0 6.85677e-13
vgr2 g gr2 0
vgs2 s gs2 0
xr2_0 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_1 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_2 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_3 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_4 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_5 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_6 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_7 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_8 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_9 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_10 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_11 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_12 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_13 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_14 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_15 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_16 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_17 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_18 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_19 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_20 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_21 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_22 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_23 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_24 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_25 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_26 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_27 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_28 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_29 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_30 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr2_31 l2 gr2 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs2_0 d2 gs2 l2 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
cd2 d2 0 1.07106e-13
xo2_0 o2 off l2 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo2_1 o2 off l2 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo2_2 o2 off l2 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo2_3 o2 off l2 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo2_4 o2 off l2 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo2_5 o2 off l2 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo2_6 o2 off l2 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
co2 o2 0 7.49744e-13
.ic v(o2)=1.4580000000000002
vb3 b3 0 pwl(0 0 1.33002e-09 0 1.35002e-09 -0.0681254 2.6394e-09 -0.0681254 2.6594e-09 0)
cb3 b3 l3 6.85677e-13
cl3 l3 0 6.85677e-13
vgr3 g gr3 0
vgs3 s gs3 0
xr3_0 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_1 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_2 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_3 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_4 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_5 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_6 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_7 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_8 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_9 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_10 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_11 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_12 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_13 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_14 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_15 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_16 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_17 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_18 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_19 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_20 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_21 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_22 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_23 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_24 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_25 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_26 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_27 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_28 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_29 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_30 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr3_31 l3 gr3 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs3_0 d3 gs3 l3 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
cd3 d3 0 1.07106e-13
xo3_0 o3 off l3 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo3_1 o3 off l3 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo3_2 o3 off l3 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo3_3 o3 off l3 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo3_4 o3 off l3 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo3_5 o3 off l3 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo3_6 o3 off l3 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
co3 o3 0 7.49744e-13
.ic v(o3)=1.4580000000000002
vb4 b4 0 pwl(0 0 1.33002e-09 0 1.35002e-09 0.0681254 2.6394e-09 0.0681254 2.6594e-09 0)
cb4 b4 l4 6.85677e-13
cl4 l4 0 6.85677e-13
vgr4 g gr4 0
vgs4 s gs4 0
xr4_0 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_1 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_2 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_3 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_4 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_5 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_6 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_7 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_8 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_9 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_10 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_11 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_12 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_13 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_14 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_15 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_16 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_17 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_18 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_19 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_20 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_21 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_22 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_23 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_24 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_25 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_26 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_27 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_28 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_29 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_30 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr4_31 l4 gr4 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs4_0 d4 gs4 l4 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
cd4 d4 0 1.07106e-13
xo4_0 o4 off l4 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo4_1 o4 off l4 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo4_2 o4 off l4 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo4_3 o4 off l4 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo4_4 o4 off l4 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo4_5 o4 off l4 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo4_6 o4 off l4 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
co4 o4 0 7.49744e-13
.ic v(o4)=1.4580000000000002
vb5 b5 0 pwl(0 0 1.33002e-09 0 1.35002e-09 0.136251 2.6394e-09 0.136251 2.6594e-09 0)
cb5 b5 l5 6.85677e-13
cl5 l5 0 6.85677e-13
vgr5 g gr5 0
vgs5 s gs5 0
xr5_0 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_1 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_2 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_3 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_4 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_5 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_6 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_7 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_8 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_9 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_10 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_11 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_12 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_13 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_14 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_15 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_16 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_17 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_18 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_19 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_20 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_21 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_22 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_23 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_24 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_25 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_26 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_27 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_28 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_29 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_30 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr5_31 l5 gr5 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs5_0 d5 gs5 l5 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
cd5 d5 0 1.07106e-13
xo5_0 o5 off l5 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo5_1 o5 off l5 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo5_2 o5 off l5 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo5_3 o5 off l5 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo5_4 o5 off l5 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo5_5 o5 off l5 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo5_6 o5 off l5 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
co5 o5 0 7.49744e-13
.ic v(o5)=1.4580000000000002
vb6 b6 0 pwl(0 0 1.33002e-09 0 1.35002e-09 0.272502 2.6394e-09 0.272502 2.6594e-09 0)
cb6 b6 l6 6.85677e-13
cl6 l6 0 6.85677e-13
vgr6 g gr6 0
vgs6 s gs6 0
xr6_0 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_1 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_2 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_3 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_4 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_5 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_6 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_7 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_8 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_9 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_10 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_11 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_12 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_13 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_14 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_15 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_16 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_17 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_18 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_19 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_20 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_21 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_22 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_23 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_24 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_25 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_26 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_27 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_28 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_29 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_30 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr6_31 l6 gr6 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs6_0 d6 gs6 l6 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
cd6 d6 0 1.07106e-13
xo6_0 o6 off l6 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo6_1 o6 off l6 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo6_2 o6 off l6 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo6_3 o6 off l6 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo6_4 o6 off l6 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo6_5 o6 off l6 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo6_6 o6 off l6 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
co6 o6 0 7.49744e-13
.ic v(o6)=1.4580000000000002
vb7 b7 0 pwl(0 0 1.33002e-09 0 1.35002e-09 0 2.6394e-09 0 2.6594e-09 0)
cb7 b7 l7 6.85677e-13
cl7 l7 0 6.85677e-13
vgr7 g gr7 0.00111099
vgs7 s gs7 0
xr7_0 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_1 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_2 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_3 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_4 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_5 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_6 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_7 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_8 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_9 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_10 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_11 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_12 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_13 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_14 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_15 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_16 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_17 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_18 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_19 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_20 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_21 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_22 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_23 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_24 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_25 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_26 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_27 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_28 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_29 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_30 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr7_31 l7 gr7 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs7_0 d7 gs7 l7 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
cd7 d7 0 1.07106e-13
xo7_0 o7 off l7 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo7_1 o7 off l7 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo7_2 o7 off l7 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo7_3 o7 off l7 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo7_4 o7 off l7 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo7_5 o7 off l7 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo7_6 o7 off l7 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
co7 o7 0 7.49744e-13
.ic v(o7)=1.4580000000000002
vb8 b8 0 pwl(0 0 1.33002e-09 0 1.35002e-09 0 2.6394e-09 0 2.6594e-09 0)
cb8 b8 l8 6.85677e-13
cl8 l8 0 6.85677e-13
vgr8 g gr8 0
vgs8 s gs8 0.00628471
xr8_0 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_1 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_2 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_3 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_4 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_5 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_6 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_7 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_8 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_9 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_10 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_11 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_12 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_13 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_14 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_15 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_16 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_17 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_18 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_19 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_20 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_21 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_22 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_23 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_24 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_25 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_26 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_27 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_28 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_29 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_30 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xr8_31 l8 gr8 vr vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xs8_0 d8 gs8 l8 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
cd8 d8 0 1.07106e-13
xo8_0 o8 off l8 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo8_1 o8 off l8 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo8_2 o8 off l8 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo8_3 o8 off l8 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo8_4 o8 off l8 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo8_5 o8 off l8 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
xo8_6 o8 off l8 vdd sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1 ad=1.325 pd=10.53 as=1.325 ps=10.53
co8 o8 0 7.49744e-13
.ic v(o8)=1.4580000000000002
.control
set noaskquit
set num_threads=1
tran 10p 2.00754e-08 0 20p
wrdata out.txt v(l0) v(d0) v(l1) v(d1) v(l2) v(d2) v(l3) v(d3) v(l4) v(d4) v(l5) v(d5) v(l6) v(d6) v(l7) v(d7) v(l8) v(d8)
quit
.endc
.end
