* switch R and device capacitances, ff
.option scale=1.0u
.lib "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice" ff
* shared nodes: s signal node, g gate, b bulk; each device has its own 1 mV drain source (small against kT/q, so weak inversion is not distorted)
vs s 0 0
vgn gn 0 1.8
vgp gp 0 0
vbp bp 0 1.8
vd_nfet_01v8_1 d_nfet_01v8_1 s 0.001
x_nfet_01v8_1 d_nfet_01v8_1 gn s 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15 nf=1
vd_nfet_01v8_0p42 d_nfet_01v8_0p42 s 0.001
x_nfet_01v8_0p42 d_nfet_01v8_0p42 gn s 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.15 nf=1
vd_nfet_01v8_5 d_nfet_01v8_5 s 0.001
x_nfet_01v8_5 d_nfet_01v8_5 gn s 0 sky130_fd_pr__nfet_01v8 w=5 l=0.15 nf=1
vl_nfet_01v8 dl_nfet_01v8 0 1.8
xl_nfet_01v8 dl_nfet_01v8 0 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15 nf=1
vd_pfet_01v8_1 d_pfet_01v8_1 s 0.001
x_pfet_01v8_1 d_pfet_01v8_1 gp s bp sky130_fd_pr__pfet_01v8 w=1 l=0.15 nf=1
vd_pfet_01v8_0p42 d_pfet_01v8_0p42 s 0.001
x_pfet_01v8_0p42 d_pfet_01v8_0p42 gp s bp sky130_fd_pr__pfet_01v8 w=0.42 l=0.15 nf=1
vd_pfet_01v8_5 d_pfet_01v8_5 s 0.001
x_pfet_01v8_5 d_pfet_01v8_5 gp s bp sky130_fd_pr__pfet_01v8 w=5 l=0.15 nf=1
vl_pfet_01v8 dl_pfet_01v8 bp -1.8
xl_pfet_01v8 dl_pfet_01v8 bp bp bp sky130_fd_pr__pfet_01v8 w=1 l=0.15 nf=1
vd_nfet_01v8_lvt_1 d_nfet_01v8_lvt_1 s 0.001
x_nfet_01v8_lvt_1 d_nfet_01v8_lvt_1 gn s 0 sky130_fd_pr__nfet_01v8_lvt w=1 l=0.15 nf=1
vd_nfet_01v8_lvt_0p42 d_nfet_01v8_lvt_0p42 s 0.001
x_nfet_01v8_lvt_0p42 d_nfet_01v8_lvt_0p42 gn s 0 sky130_fd_pr__nfet_01v8_lvt w=0.42 l=0.15 nf=1
vd_nfet_01v8_lvt_5 d_nfet_01v8_lvt_5 s 0.001
x_nfet_01v8_lvt_5 d_nfet_01v8_lvt_5 gn s 0 sky130_fd_pr__nfet_01v8_lvt w=5 l=0.15 nf=1
vl_nfet_01v8_lvt dl_nfet_01v8_lvt 0 1.8
xl_nfet_01v8_lvt dl_nfet_01v8_lvt 0 0 0 sky130_fd_pr__nfet_01v8_lvt w=1 l=0.15 nf=1
vd_pfet_01v8_lvt_1 d_pfet_01v8_lvt_1 s 0.001
x_pfet_01v8_lvt_1 d_pfet_01v8_lvt_1 gp s bp sky130_fd_pr__pfet_01v8_lvt w=1 l=0.35 nf=1
vd_pfet_01v8_lvt_0p42 d_pfet_01v8_lvt_0p42 s 0.001
x_pfet_01v8_lvt_0p42 d_pfet_01v8_lvt_0p42 gp s bp sky130_fd_pr__pfet_01v8_lvt w=0.42 l=0.35 nf=1
vd_pfet_01v8_lvt_5 d_pfet_01v8_lvt_5 s 0.001
x_pfet_01v8_lvt_5 d_pfet_01v8_lvt_5 gp s bp sky130_fd_pr__pfet_01v8_lvt w=5 l=0.35 nf=1
vl_pfet_01v8_lvt dl_pfet_01v8_lvt bp -1.8
xl_pfet_01v8_lvt dl_pfet_01v8_lvt bp bp bp sky130_fd_pr__pfet_01v8_lvt w=1 l=0.35 nf=1
vd_pfet_01v8_hvt_1 d_pfet_01v8_hvt_1 s 0.001
x_pfet_01v8_hvt_1 d_pfet_01v8_hvt_1 gp s bp sky130_fd_pr__pfet_01v8_hvt w=1 l=0.15 nf=1
vd_pfet_01v8_hvt_0p42 d_pfet_01v8_hvt_0p42 s 0.001
x_pfet_01v8_hvt_0p42 d_pfet_01v8_hvt_0p42 gp s bp sky130_fd_pr__pfet_01v8_hvt w=0.42 l=0.15 nf=1
vd_pfet_01v8_hvt_5 d_pfet_01v8_hvt_5 s 0.001
x_pfet_01v8_hvt_5 d_pfet_01v8_hvt_5 gp s bp sky130_fd_pr__pfet_01v8_hvt w=5 l=0.15 nf=1
vl_pfet_01v8_hvt dl_pfet_01v8_hvt bp -1.8
xl_pfet_01v8_hvt dl_pfet_01v8_hvt bp bp bp sky130_fd_pr__pfet_01v8_hvt w=1 l=0.15 nf=1
vgxn gxn 0 1.8
vgxp gxp 0 -1.8
vxn xn 0 0
vxp xp 0 0
vgon_nfet_01v8 gon_nfet_01v8 gxn 0 ac 1
xgon_nfet_01v8 0 gon_nfet_01v8 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15 nf=1
vgoff_nfet_01v8 goff_nfet_01v8 0 0 ac 1
xgoff_nfet_01v8 0 goff_nfet_01v8 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15 nf=1
vdd0_nfet_01v8 dd0_nfet_01v8 xn 0 ac 1
xd0_nfet_01v8 dd0_nfet_01v8 gd0_nfet_01v8 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15 nf=1 ad=0.3 pd=2.6 as=0.3 ps=2.6
vgd0_nfet_01v8 gd0_nfet_01v8 0 0
vdd1_nfet_01v8 dd1_nfet_01v8 xn 0 ac 1
xd1_nfet_01v8 dd1_nfet_01v8 gd1_nfet_01v8 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15 nf=1 ad=0.6 pd=2.6 as=0.6 ps=2.6
vgd1_nfet_01v8 gd1_nfet_01v8 0 0
vdd2_nfet_01v8 dd2_nfet_01v8 xn 0 ac 1
xd2_nfet_01v8 dd2_nfet_01v8 gd2_nfet_01v8 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15 nf=1 ad=0.3 pd=3.2 as=0.3 ps=3.2
vgd2_nfet_01v8 gd2_nfet_01v8 0 0
vgon_pfet_01v8 gon_pfet_01v8 gxp 0 ac 1
xgon_pfet_01v8 0 gon_pfet_01v8 0 0 sky130_fd_pr__pfet_01v8 w=1 l=0.15 nf=1
vgoff_pfet_01v8 goff_pfet_01v8 0 0 ac 1
xgoff_pfet_01v8 0 goff_pfet_01v8 0 0 sky130_fd_pr__pfet_01v8 w=1 l=0.15 nf=1
vdd0_pfet_01v8 dd0_pfet_01v8 xp 0 ac 1
xd0_pfet_01v8 dd0_pfet_01v8 gd0_pfet_01v8 0 0 sky130_fd_pr__pfet_01v8 w=1 l=0.15 nf=1 ad=0.3 pd=2.6 as=0.3 ps=2.6
vgd0_pfet_01v8 gd0_pfet_01v8 0 0
vdd1_pfet_01v8 dd1_pfet_01v8 xp 0 ac 1
xd1_pfet_01v8 dd1_pfet_01v8 gd1_pfet_01v8 0 0 sky130_fd_pr__pfet_01v8 w=1 l=0.15 nf=1 ad=0.6 pd=2.6 as=0.6 ps=2.6
vgd1_pfet_01v8 gd1_pfet_01v8 0 0
vdd2_pfet_01v8 dd2_pfet_01v8 xp 0 ac 1
xd2_pfet_01v8 dd2_pfet_01v8 gd2_pfet_01v8 0 0 sky130_fd_pr__pfet_01v8 w=1 l=0.15 nf=1 ad=0.3 pd=3.2 as=0.3 ps=3.2
vgd2_pfet_01v8 gd2_pfet_01v8 0 0
vgon_nfet_01v8_lvt gon_nfet_01v8_lvt gxn 0 ac 1
xgon_nfet_01v8_lvt 0 gon_nfet_01v8_lvt 0 0 sky130_fd_pr__nfet_01v8_lvt w=1 l=0.15 nf=1
vgoff_nfet_01v8_lvt goff_nfet_01v8_lvt 0 0 ac 1
xgoff_nfet_01v8_lvt 0 goff_nfet_01v8_lvt 0 0 sky130_fd_pr__nfet_01v8_lvt w=1 l=0.15 nf=1
vdd0_nfet_01v8_lvt dd0_nfet_01v8_lvt xn 0 ac 1
xd0_nfet_01v8_lvt dd0_nfet_01v8_lvt gd0_nfet_01v8_lvt 0 0 sky130_fd_pr__nfet_01v8_lvt w=1 l=0.15 nf=1 ad=0.3 pd=2.6 as=0.3 ps=2.6
vgd0_nfet_01v8_lvt gd0_nfet_01v8_lvt 0 0
vdd1_nfet_01v8_lvt dd1_nfet_01v8_lvt xn 0 ac 1
xd1_nfet_01v8_lvt dd1_nfet_01v8_lvt gd1_nfet_01v8_lvt 0 0 sky130_fd_pr__nfet_01v8_lvt w=1 l=0.15 nf=1 ad=0.6 pd=2.6 as=0.6 ps=2.6
vgd1_nfet_01v8_lvt gd1_nfet_01v8_lvt 0 0
vdd2_nfet_01v8_lvt dd2_nfet_01v8_lvt xn 0 ac 1
xd2_nfet_01v8_lvt dd2_nfet_01v8_lvt gd2_nfet_01v8_lvt 0 0 sky130_fd_pr__nfet_01v8_lvt w=1 l=0.15 nf=1 ad=0.3 pd=3.2 as=0.3 ps=3.2
vgd2_nfet_01v8_lvt gd2_nfet_01v8_lvt 0 0
vgon_pfet_01v8_lvt gon_pfet_01v8_lvt gxp 0 ac 1
xgon_pfet_01v8_lvt 0 gon_pfet_01v8_lvt 0 0 sky130_fd_pr__pfet_01v8_lvt w=1 l=0.35 nf=1
vgoff_pfet_01v8_lvt goff_pfet_01v8_lvt 0 0 ac 1
xgoff_pfet_01v8_lvt 0 goff_pfet_01v8_lvt 0 0 sky130_fd_pr__pfet_01v8_lvt w=1 l=0.35 nf=1
vdd0_pfet_01v8_lvt dd0_pfet_01v8_lvt xp 0 ac 1
xd0_pfet_01v8_lvt dd0_pfet_01v8_lvt gd0_pfet_01v8_lvt 0 0 sky130_fd_pr__pfet_01v8_lvt w=1 l=0.35 nf=1 ad=0.3 pd=2.6 as=0.3 ps=2.6
vgd0_pfet_01v8_lvt gd0_pfet_01v8_lvt 0 0
vdd1_pfet_01v8_lvt dd1_pfet_01v8_lvt xp 0 ac 1
xd1_pfet_01v8_lvt dd1_pfet_01v8_lvt gd1_pfet_01v8_lvt 0 0 sky130_fd_pr__pfet_01v8_lvt w=1 l=0.35 nf=1 ad=0.6 pd=2.6 as=0.6 ps=2.6
vgd1_pfet_01v8_lvt gd1_pfet_01v8_lvt 0 0
vdd2_pfet_01v8_lvt dd2_pfet_01v8_lvt xp 0 ac 1
xd2_pfet_01v8_lvt dd2_pfet_01v8_lvt gd2_pfet_01v8_lvt 0 0 sky130_fd_pr__pfet_01v8_lvt w=1 l=0.35 nf=1 ad=0.3 pd=3.2 as=0.3 ps=3.2
vgd2_pfet_01v8_lvt gd2_pfet_01v8_lvt 0 0
vgon_pfet_01v8_hvt gon_pfet_01v8_hvt gxp 0 ac 1
xgon_pfet_01v8_hvt 0 gon_pfet_01v8_hvt 0 0 sky130_fd_pr__pfet_01v8_hvt w=1 l=0.15 nf=1
vgoff_pfet_01v8_hvt goff_pfet_01v8_hvt 0 0 ac 1
xgoff_pfet_01v8_hvt 0 goff_pfet_01v8_hvt 0 0 sky130_fd_pr__pfet_01v8_hvt w=1 l=0.15 nf=1
vdd0_pfet_01v8_hvt dd0_pfet_01v8_hvt xp 0 ac 1
xd0_pfet_01v8_hvt dd0_pfet_01v8_hvt gd0_pfet_01v8_hvt 0 0 sky130_fd_pr__pfet_01v8_hvt w=1 l=0.15 nf=1 ad=0.3 pd=2.6 as=0.3 ps=2.6
vgd0_pfet_01v8_hvt gd0_pfet_01v8_hvt 0 0
vdd1_pfet_01v8_hvt dd1_pfet_01v8_hvt xp 0 ac 1
xd1_pfet_01v8_hvt dd1_pfet_01v8_hvt gd1_pfet_01v8_hvt 0 0 sky130_fd_pr__pfet_01v8_hvt w=1 l=0.15 nf=1 ad=0.6 pd=2.6 as=0.6 ps=2.6
vgd1_pfet_01v8_hvt gd1_pfet_01v8_hvt 0 0
vdd2_pfet_01v8_hvt dd2_pfet_01v8_hvt xp 0 ac 1
xd2_pfet_01v8_hvt dd2_pfet_01v8_hvt gd2_pfet_01v8_hvt 0 0 sky130_fd_pr__pfet_01v8_hvt w=1 l=0.15 nf=1 ad=0.3 pd=3.2 as=0.3 ps=3.2
vgd2_pfet_01v8_hvt gd2_pfet_01v8_hvt 0 0
.control
save all @m.xgon_nfet_01v8.msky130_fd_pr__nfet_01v8[cgg] @m.xgon_pfet_01v8.msky130_fd_pr__pfet_01v8[cgg] @m.xgon_nfet_01v8_lvt.msky130_fd_pr__nfet_01v8_lvt[cgg] @m.xgon_pfet_01v8_lvt.msky130_fd_pr__pfet_01v8_lvt[cgg] @m.xgon_pfet_01v8_hvt.msky130_fd_pr__pfet_01v8_hvt[cgg]
option temp=-40
alter vgn dc=1.62
alter vbp dc=1.62
dc vs 0 1.62 0.0225
write sw_m40_1.62.raw i(vd_nfet_01v8_1) i(vd_nfet_01v8_0p42) i(vd_nfet_01v8_5) i(vd_pfet_01v8_1) i(vd_pfet_01v8_0p42) i(vd_pfet_01v8_5) i(vd_nfet_01v8_lvt_1) i(vd_nfet_01v8_lvt_0p42) i(vd_nfet_01v8_lvt_5) i(vd_pfet_01v8_lvt_1) i(vd_pfet_01v8_lvt_0p42) i(vd_pfet_01v8_lvt_5) i(vd_pfet_01v8_hvt_1) i(vd_pfet_01v8_hvt_0p42) i(vd_pfet_01v8_hvt_5)
alter vl_nfet_01v8 dc=1.62
alter vl_pfet_01v8 dc=-1.62
alter vl_nfet_01v8_lvt dc=1.62
alter vl_pfet_01v8_lvt dc=-1.62
alter vl_pfet_01v8_hvt dc=-1.62
op
write leak_m40_1.62.raw i(vl_nfet_01v8) i(vl_pfet_01v8) i(vl_nfet_01v8_lvt) i(vl_pfet_01v8_lvt) i(vl_pfet_01v8_hvt)
option temp=-40
alter vgn dc=1.8
alter vbp dc=1.8
dc vs 0 1.8 0.025
write sw_m40_1.8.raw i(vd_nfet_01v8_1) i(vd_nfet_01v8_0p42) i(vd_nfet_01v8_5) i(vd_pfet_01v8_1) i(vd_pfet_01v8_0p42) i(vd_pfet_01v8_5) i(vd_nfet_01v8_lvt_1) i(vd_nfet_01v8_lvt_0p42) i(vd_nfet_01v8_lvt_5) i(vd_pfet_01v8_lvt_1) i(vd_pfet_01v8_lvt_0p42) i(vd_pfet_01v8_lvt_5) i(vd_pfet_01v8_hvt_1) i(vd_pfet_01v8_hvt_0p42) i(vd_pfet_01v8_hvt_5)
alter vl_nfet_01v8 dc=1.8
alter vl_pfet_01v8 dc=-1.8
alter vl_nfet_01v8_lvt dc=1.8
alter vl_pfet_01v8_lvt dc=-1.8
alter vl_pfet_01v8_hvt dc=-1.8
op
write leak_m40_1.8.raw i(vl_nfet_01v8) i(vl_pfet_01v8) i(vl_nfet_01v8_lvt) i(vl_pfet_01v8_lvt) i(vl_pfet_01v8_hvt)
option temp=-40
alter vgn dc=1.98
alter vbp dc=1.98
dc vs 0 1.98 0.0275
write sw_m40_1.98.raw i(vd_nfet_01v8_1) i(vd_nfet_01v8_0p42) i(vd_nfet_01v8_5) i(vd_pfet_01v8_1) i(vd_pfet_01v8_0p42) i(vd_pfet_01v8_5) i(vd_nfet_01v8_lvt_1) i(vd_nfet_01v8_lvt_0p42) i(vd_nfet_01v8_lvt_5) i(vd_pfet_01v8_lvt_1) i(vd_pfet_01v8_lvt_0p42) i(vd_pfet_01v8_lvt_5) i(vd_pfet_01v8_hvt_1) i(vd_pfet_01v8_hvt_0p42) i(vd_pfet_01v8_hvt_5)
alter vl_nfet_01v8 dc=1.98
alter vl_pfet_01v8 dc=-1.98
alter vl_nfet_01v8_lvt dc=1.98
alter vl_pfet_01v8_lvt dc=-1.98
alter vl_pfet_01v8_hvt dc=-1.98
op
write leak_m40_1.98.raw i(vl_nfet_01v8) i(vl_pfet_01v8) i(vl_nfet_01v8_lvt) i(vl_pfet_01v8_lvt) i(vl_pfet_01v8_hvt)
option temp=27
alter vgn dc=1.62
alter vbp dc=1.62
dc vs 0 1.62 0.0225
write sw_27_1.62.raw i(vd_nfet_01v8_1) i(vd_nfet_01v8_0p42) i(vd_nfet_01v8_5) i(vd_pfet_01v8_1) i(vd_pfet_01v8_0p42) i(vd_pfet_01v8_5) i(vd_nfet_01v8_lvt_1) i(vd_nfet_01v8_lvt_0p42) i(vd_nfet_01v8_lvt_5) i(vd_pfet_01v8_lvt_1) i(vd_pfet_01v8_lvt_0p42) i(vd_pfet_01v8_lvt_5) i(vd_pfet_01v8_hvt_1) i(vd_pfet_01v8_hvt_0p42) i(vd_pfet_01v8_hvt_5)
alter vl_nfet_01v8 dc=1.62
alter vl_pfet_01v8 dc=-1.62
alter vl_nfet_01v8_lvt dc=1.62
alter vl_pfet_01v8_lvt dc=-1.62
alter vl_pfet_01v8_hvt dc=-1.62
op
write leak_27_1.62.raw i(vl_nfet_01v8) i(vl_pfet_01v8) i(vl_nfet_01v8_lvt) i(vl_pfet_01v8_lvt) i(vl_pfet_01v8_hvt)
option temp=27
alter vgn dc=1.8
alter vbp dc=1.8
dc vs 0 1.8 0.025
write sw_27_1.8.raw i(vd_nfet_01v8_1) i(vd_nfet_01v8_0p42) i(vd_nfet_01v8_5) i(vd_pfet_01v8_1) i(vd_pfet_01v8_0p42) i(vd_pfet_01v8_5) i(vd_nfet_01v8_lvt_1) i(vd_nfet_01v8_lvt_0p42) i(vd_nfet_01v8_lvt_5) i(vd_pfet_01v8_lvt_1) i(vd_pfet_01v8_lvt_0p42) i(vd_pfet_01v8_lvt_5) i(vd_pfet_01v8_hvt_1) i(vd_pfet_01v8_hvt_0p42) i(vd_pfet_01v8_hvt_5)
alter vl_nfet_01v8 dc=1.8
alter vl_pfet_01v8 dc=-1.8
alter vl_nfet_01v8_lvt dc=1.8
alter vl_pfet_01v8_lvt dc=-1.8
alter vl_pfet_01v8_hvt dc=-1.8
op
write leak_27_1.8.raw i(vl_nfet_01v8) i(vl_pfet_01v8) i(vl_nfet_01v8_lvt) i(vl_pfet_01v8_lvt) i(vl_pfet_01v8_hvt)
option temp=27
alter vgn dc=1.98
alter vbp dc=1.98
dc vs 0 1.98 0.0275
write sw_27_1.98.raw i(vd_nfet_01v8_1) i(vd_nfet_01v8_0p42) i(vd_nfet_01v8_5) i(vd_pfet_01v8_1) i(vd_pfet_01v8_0p42) i(vd_pfet_01v8_5) i(vd_nfet_01v8_lvt_1) i(vd_nfet_01v8_lvt_0p42) i(vd_nfet_01v8_lvt_5) i(vd_pfet_01v8_lvt_1) i(vd_pfet_01v8_lvt_0p42) i(vd_pfet_01v8_lvt_5) i(vd_pfet_01v8_hvt_1) i(vd_pfet_01v8_hvt_0p42) i(vd_pfet_01v8_hvt_5)
alter vl_nfet_01v8 dc=1.98
alter vl_pfet_01v8 dc=-1.98
alter vl_nfet_01v8_lvt dc=1.98
alter vl_pfet_01v8_lvt dc=-1.98
alter vl_pfet_01v8_hvt dc=-1.98
op
write leak_27_1.98.raw i(vl_nfet_01v8) i(vl_pfet_01v8) i(vl_nfet_01v8_lvt) i(vl_pfet_01v8_lvt) i(vl_pfet_01v8_hvt)
option temp=125
alter vgn dc=1.62
alter vbp dc=1.62
dc vs 0 1.62 0.0225
write sw_125_1.62.raw i(vd_nfet_01v8_1) i(vd_nfet_01v8_0p42) i(vd_nfet_01v8_5) i(vd_pfet_01v8_1) i(vd_pfet_01v8_0p42) i(vd_pfet_01v8_5) i(vd_nfet_01v8_lvt_1) i(vd_nfet_01v8_lvt_0p42) i(vd_nfet_01v8_lvt_5) i(vd_pfet_01v8_lvt_1) i(vd_pfet_01v8_lvt_0p42) i(vd_pfet_01v8_lvt_5) i(vd_pfet_01v8_hvt_1) i(vd_pfet_01v8_hvt_0p42) i(vd_pfet_01v8_hvt_5)
alter vl_nfet_01v8 dc=1.62
alter vl_pfet_01v8 dc=-1.62
alter vl_nfet_01v8_lvt dc=1.62
alter vl_pfet_01v8_lvt dc=-1.62
alter vl_pfet_01v8_hvt dc=-1.62
op
write leak_125_1.62.raw i(vl_nfet_01v8) i(vl_pfet_01v8) i(vl_nfet_01v8_lvt) i(vl_pfet_01v8_lvt) i(vl_pfet_01v8_hvt)
option temp=125
alter vgn dc=1.8
alter vbp dc=1.8
dc vs 0 1.8 0.025
write sw_125_1.8.raw i(vd_nfet_01v8_1) i(vd_nfet_01v8_0p42) i(vd_nfet_01v8_5) i(vd_pfet_01v8_1) i(vd_pfet_01v8_0p42) i(vd_pfet_01v8_5) i(vd_nfet_01v8_lvt_1) i(vd_nfet_01v8_lvt_0p42) i(vd_nfet_01v8_lvt_5) i(vd_pfet_01v8_lvt_1) i(vd_pfet_01v8_lvt_0p42) i(vd_pfet_01v8_lvt_5) i(vd_pfet_01v8_hvt_1) i(vd_pfet_01v8_hvt_0p42) i(vd_pfet_01v8_hvt_5)
alter vl_nfet_01v8 dc=1.8
alter vl_pfet_01v8 dc=-1.8
alter vl_nfet_01v8_lvt dc=1.8
alter vl_pfet_01v8_lvt dc=-1.8
alter vl_pfet_01v8_hvt dc=-1.8
op
write leak_125_1.8.raw i(vl_nfet_01v8) i(vl_pfet_01v8) i(vl_nfet_01v8_lvt) i(vl_pfet_01v8_lvt) i(vl_pfet_01v8_hvt)
option temp=125
alter vgn dc=1.98
alter vbp dc=1.98
dc vs 0 1.98 0.0275
write sw_125_1.98.raw i(vd_nfet_01v8_1) i(vd_nfet_01v8_0p42) i(vd_nfet_01v8_5) i(vd_pfet_01v8_1) i(vd_pfet_01v8_0p42) i(vd_pfet_01v8_5) i(vd_nfet_01v8_lvt_1) i(vd_nfet_01v8_lvt_0p42) i(vd_nfet_01v8_lvt_5) i(vd_pfet_01v8_lvt_1) i(vd_pfet_01v8_lvt_0p42) i(vd_pfet_01v8_lvt_5) i(vd_pfet_01v8_hvt_1) i(vd_pfet_01v8_hvt_0p42) i(vd_pfet_01v8_hvt_5)
alter vl_nfet_01v8 dc=1.98
alter vl_pfet_01v8 dc=-1.98
alter vl_nfet_01v8_lvt dc=1.98
alter vl_pfet_01v8_lvt dc=-1.98
alter vl_pfet_01v8_hvt dc=-1.98
op
write leak_125_1.98.raw i(vl_nfet_01v8) i(vl_pfet_01v8) i(vl_nfet_01v8_lvt) i(vl_pfet_01v8_lvt) i(vl_pfet_01v8_hvt)
option temp=27
alter vbp dc=1.8
op
print @m.xgon_nfet_01v8.msky130_fd_pr__nfet_01v8[cgg]
print @m.xgon_pfet_01v8.msky130_fd_pr__pfet_01v8[cgg]
print @m.xgon_nfet_01v8_lvt.msky130_fd_pr__nfet_01v8_lvt[cgg]
print @m.xgon_pfet_01v8_lvt.msky130_fd_pr__pfet_01v8_lvt[cgg]
print @m.xgon_pfet_01v8_hvt.msky130_fd_pr__pfet_01v8_hvt[cgg]
alter vxn dc=0.0
alter vxp dc=-0.0
ac lin 1 1meg 1meg
write ac_0.raw i(vgon_nfet_01v8) i(vgoff_nfet_01v8) i(vdd0_nfet_01v8) i(vgd0_nfet_01v8) i(vdd1_nfet_01v8) i(vgd1_nfet_01v8) i(vdd2_nfet_01v8) i(vgd2_nfet_01v8) i(vgon_pfet_01v8) i(vgoff_pfet_01v8) i(vdd0_pfet_01v8) i(vgd0_pfet_01v8) i(vdd1_pfet_01v8) i(vgd1_pfet_01v8) i(vdd2_pfet_01v8) i(vgd2_pfet_01v8) i(vgon_nfet_01v8_lvt) i(vgoff_nfet_01v8_lvt) i(vdd0_nfet_01v8_lvt) i(vgd0_nfet_01v8_lvt) i(vdd1_nfet_01v8_lvt) i(vgd1_nfet_01v8_lvt) i(vdd2_nfet_01v8_lvt) i(vgd2_nfet_01v8_lvt) i(vgon_pfet_01v8_lvt) i(vgoff_pfet_01v8_lvt) i(vdd0_pfet_01v8_lvt) i(vgd0_pfet_01v8_lvt) i(vdd1_pfet_01v8_lvt) i(vgd1_pfet_01v8_lvt) i(vdd2_pfet_01v8_lvt) i(vgd2_pfet_01v8_lvt) i(vgon_pfet_01v8_hvt) i(vgoff_pfet_01v8_hvt) i(vdd0_pfet_01v8_hvt) i(vgd0_pfet_01v8_hvt) i(vdd1_pfet_01v8_hvt) i(vgd1_pfet_01v8_hvt) i(vdd2_pfet_01v8_hvt) i(vgd2_pfet_01v8_hvt)
alter vxn dc=0.9
alter vxp dc=-0.9
ac lin 1 1meg 1meg
write ac_0.9.raw i(vgon_nfet_01v8) i(vgoff_nfet_01v8) i(vdd0_nfet_01v8) i(vgd0_nfet_01v8) i(vdd1_nfet_01v8) i(vgd1_nfet_01v8) i(vdd2_nfet_01v8) i(vgd2_nfet_01v8) i(vgon_pfet_01v8) i(vgoff_pfet_01v8) i(vdd0_pfet_01v8) i(vgd0_pfet_01v8) i(vdd1_pfet_01v8) i(vgd1_pfet_01v8) i(vdd2_pfet_01v8) i(vgd2_pfet_01v8) i(vgon_nfet_01v8_lvt) i(vgoff_nfet_01v8_lvt) i(vdd0_nfet_01v8_lvt) i(vgd0_nfet_01v8_lvt) i(vdd1_nfet_01v8_lvt) i(vgd1_nfet_01v8_lvt) i(vdd2_nfet_01v8_lvt) i(vgd2_nfet_01v8_lvt) i(vgon_pfet_01v8_lvt) i(vgoff_pfet_01v8_lvt) i(vdd0_pfet_01v8_lvt) i(vgd0_pfet_01v8_lvt) i(vdd1_pfet_01v8_lvt) i(vgd1_pfet_01v8_lvt) i(vdd2_pfet_01v8_lvt) i(vgd2_pfet_01v8_lvt) i(vgon_pfet_01v8_hvt) i(vgoff_pfet_01v8_hvt) i(vdd0_pfet_01v8_hvt) i(vgd0_pfet_01v8_hvt) i(vdd1_pfet_01v8_hvt) i(vgd1_pfet_01v8_hvt) i(vdd2_pfet_01v8_hvt) i(vgd2_pfet_01v8_hvt)
alter vxn dc=1.8
alter vxp dc=-1.8
ac lin 1 1meg 1meg
write ac_1.8.raw i(vgon_nfet_01v8) i(vgoff_nfet_01v8) i(vdd0_nfet_01v8) i(vgd0_nfet_01v8) i(vdd1_nfet_01v8) i(vgd1_nfet_01v8) i(vdd2_nfet_01v8) i(vgd2_nfet_01v8) i(vgon_pfet_01v8) i(vgoff_pfet_01v8) i(vdd0_pfet_01v8) i(vgd0_pfet_01v8) i(vdd1_pfet_01v8) i(vgd1_pfet_01v8) i(vdd2_pfet_01v8) i(vgd2_pfet_01v8) i(vgon_nfet_01v8_lvt) i(vgoff_nfet_01v8_lvt) i(vdd0_nfet_01v8_lvt) i(vgd0_nfet_01v8_lvt) i(vdd1_nfet_01v8_lvt) i(vgd1_nfet_01v8_lvt) i(vdd2_nfet_01v8_lvt) i(vgd2_nfet_01v8_lvt) i(vgon_pfet_01v8_lvt) i(vgoff_pfet_01v8_lvt) i(vdd0_pfet_01v8_lvt) i(vgd0_pfet_01v8_lvt) i(vdd1_pfet_01v8_lvt) i(vgd1_pfet_01v8_lvt) i(vdd2_pfet_01v8_lvt) i(vgd2_pfet_01v8_lvt) i(vgon_pfet_01v8_hvt) i(vgoff_pfet_01v8_hvt) i(vdd0_pfet_01v8_hvt) i(vgd0_pfet_01v8_hvt) i(vdd1_pfet_01v8_hvt) i(vgd1_pfet_01v8_hvt) i(vdd2_pfet_01v8_hvt) i(vgd2_pfet_01v8_hvt)
.endc
.end
