* comp_tt_125_0.85_6
.option scale=1.0u
.param mc_mm_switch=0
.param mc_pr_switch=0
* MOSFET
.include "$PDK_ROOT/sky130A/libs.tech/ngspice/corners/tt.spice"
* Resistor/Capacitor
.include "$PDK_ROOT/sky130A/libs.tech/ngspice/r+c/res_typical__cap_typical.spice"
.include "$PDK_ROOT/sky130A/libs.tech/ngspice/r+c/res_typical__cap_typical__lin.spice"
* Special cells
.include "$PDK_ROOT/sky130A/libs.tech/ngspice/corners/tt/specialized_cells.spice"

.temp 125
.option reltol=1e-6 vntol=1e-10 abstol=1e-15
vdd vdd 0 1.8
vck ck 0 pulse(0 1.8 2n 20p 20p 30n 80n)
vp0 ip0 0 1
vn0 in0 0 1
xt0 s0 ck 0 0 sky130_fd_pr__nfet_01v8_lvt w=8 l=0.15 nf=1 ad=2.1200 as=2.1200 pd=16.530 ps=16.530
xi10 x0 ip0 s0 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xi20 y0 in0 s0 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xn10 om0 op0 x0 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xn20 op0 om0 y0 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xp10 om0 op0 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
xp20 op0 om0 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
xr00 om0 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xr10 op0 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xr20 x0 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xr30 y0 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xlnom0 qom0 om0 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15 nf=1 ad=0.2650 as=0.2650 pd=2.530 ps=2.530
xlpom0 qom0 om0 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
xlnop0 qop0 op0 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15 nf=1 ad=0.2650 as=0.2650 pd=2.530 ps=2.530
xlpop0 qop0 op0 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
vp1 ip1 0 1
vn1 in1 0 1
xt1 s1 ck 0 0 sky130_fd_pr__nfet_01v8_lvt w=8 l=0.15 nf=1 ad=2.1200 as=2.1200 pd=16.530 ps=16.530
xi11 x1 ip1 s1 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xi21 y1 in1 s1 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xn11 om1 op1 x1 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xn21 op1 om1 y1 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xp11 om1 op1 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
xp21 op1 om1 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
xr01 om1 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xr11 op1 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xr21 x1 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xr31 y1 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xlnom1 qom1 om1 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15 nf=1 ad=0.2650 as=0.2650 pd=2.530 ps=2.530
xlpom1 qom1 om1 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
xlnop1 qop1 op1 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15 nf=1 ad=0.2650 as=0.2650 pd=2.530 ps=2.530
xlpop1 qop1 op1 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
vp2 ip2 0 1
vn2 in2 0 1
xt2 s2 ck 0 0 sky130_fd_pr__nfet_01v8_lvt w=8 l=0.15 nf=1 ad=2.1200 as=2.1200 pd=16.530 ps=16.530
xi12 x2 ip2 s2 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xi22 y2 in2 s2 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xn12 om2 op2 x2 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xn22 op2 om2 y2 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xp12 om2 op2 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
xp22 op2 om2 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
xr02 om2 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xr12 op2 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xr22 x2 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xr32 y2 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xlnom2 qom2 om2 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15 nf=1 ad=0.2650 as=0.2650 pd=2.530 ps=2.530
xlpom2 qom2 om2 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
xlnop2 qop2 op2 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15 nf=1 ad=0.2650 as=0.2650 pd=2.530 ps=2.530
xlpop2 qop2 op2 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
vp3 ip3 0 1
vn3 in3 0 1
xt3 s3 ck 0 0 sky130_fd_pr__nfet_01v8_lvt w=8 l=0.15 nf=1 ad=2.1200 as=2.1200 pd=16.530 ps=16.530
xi13 x3 ip3 s3 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xi23 y3 in3 s3 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xn13 om3 op3 x3 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xn23 op3 om3 y3 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xp13 om3 op3 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
xp23 op3 om3 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
xr03 om3 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xr13 op3 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xr23 x3 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xr33 y3 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xlnom3 qom3 om3 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15 nf=1 ad=0.2650 as=0.2650 pd=2.530 ps=2.530
xlpom3 qom3 om3 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
xlnop3 qop3 op3 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15 nf=1 ad=0.2650 as=0.2650 pd=2.530 ps=2.530
xlpop3 qop3 op3 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
vp4 ip4 0 1
vn4 in4 0 1
xt4 s4 ck 0 0 sky130_fd_pr__nfet_01v8_lvt w=8 l=0.15 nf=1 ad=2.1200 as=2.1200 pd=16.530 ps=16.530
xi14 x4 ip4 s4 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xi24 y4 in4 s4 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xn14 om4 op4 x4 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xn24 op4 om4 y4 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xp14 om4 op4 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
xp24 op4 om4 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
xr04 om4 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xr14 op4 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xr24 x4 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xr34 y4 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xlnom4 qom4 om4 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15 nf=1 ad=0.2650 as=0.2650 pd=2.530 ps=2.530
xlpom4 qom4 om4 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
xlnop4 qop4 op4 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15 nf=1 ad=0.2650 as=0.2650 pd=2.530 ps=2.530
xlpop4 qop4 op4 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
vp5 ip5 0 1
vn5 in5 0 1
xt5 s5 ck 0 0 sky130_fd_pr__nfet_01v8_lvt w=8 l=0.15 nf=1 ad=2.1200 as=2.1200 pd=16.530 ps=16.530
xi15 x5 ip5 s5 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xi25 y5 in5 s5 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xn15 om5 op5 x5 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xn25 op5 om5 y5 0 sky130_fd_pr__nfet_01v8_lvt w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
xp15 om5 op5 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
xp25 op5 om5 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
xr05 om5 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xr15 op5 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xr25 x5 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xr35 y5 ck vdd vdd sky130_fd_pr__pfet_01v8 w=6 l=0.15 nf=1 ad=1.5900 as=1.5900 pd=12.530 ps=12.530
xlnom5 qom5 om5 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15 nf=1 ad=0.2650 as=0.2650 pd=2.530 ps=2.530
xlpom5 qom5 om5 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
xlnop5 qop5 op5 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15 nf=1 ad=0.2650 as=0.2650 pd=2.530 ps=2.530
xlpop5 qop5 op5 vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
.control
alter vdd 1.62
alter @vck[pulse] = [ 0 1.62 2n 20p 20p 30n 80n ]
alter vp0 1.387000000
alter vn0 1.367000000
alter vp1 1.378000000
alter vn1 1.376000000
alter vp2 1.377100000
alter vn2 1.376900000
alter vp3 1.377010000
alter vn3 1.376990000
alter vp4 1.377001000
alter vn4 1.376999000
alter vp5 1.377000100
alter vn5 1.376999900
tran 5p 45n 0 5p
write v1.62.raw v(ck) i(vdd) v(om0) v(op0) v(om1) v(op1) v(om2) v(op2) v(om3) v(op3) v(om4) v(op4) v(om5) v(op5)
alter vdd 1.8
alter @vck[pulse] = [ 0 1.8 2n 20p 20p 30n 80n ]
alter vp0 1.540000000
alter vn0 1.520000000
alter vp1 1.531000000
alter vn1 1.529000000
alter vp2 1.530100000
alter vn2 1.529900000
alter vp3 1.530010000
alter vn3 1.529990000
alter vp4 1.530001000
alter vn4 1.529999000
alter vp5 1.530000100
alter vn5 1.529999900
tran 5p 45n 0 5p
write v1.8.raw v(ck) i(vdd) v(om0) v(op0) v(om1) v(op1) v(om2) v(op2) v(om3) v(op3) v(om4) v(op4) v(om5) v(op5)
alter vdd 1.95
alter @vck[pulse] = [ 0 1.95 2n 20p 20p 30n 80n ]
alter vp0 1.667500000
alter vn0 1.647500000
alter vp1 1.658500000
alter vn1 1.656500000
alter vp2 1.657600000
alter vn2 1.657400000
alter vp3 1.657510000
alter vn3 1.657490000
alter vp4 1.657501000
alter vn4 1.657499000
alter vp5 1.657500100
alter vn5 1.657499900
tran 5p 45n 0 5p
write v1.95.raw v(ck) i(vdd) v(om0) v(op0) v(om1) v(op1) v(om2) v(op2) v(om3) v(op3) v(om4) v(op4) v(om5) v(op5)
alter vdd 1.98
alter @vck[pulse] = [ 0 1.98 2n 20p 20p 30n 80n ]
alter vp0 1.693000000
alter vn0 1.673000000
alter vp1 1.684000000
alter vn1 1.682000000
alter vp2 1.683100000
alter vn2 1.682900000
alter vp3 1.683010000
alter vn3 1.682990000
alter vp4 1.683001000
alter vn4 1.682999000
alter vp5 1.683000100
alter vn5 1.682999900
tran 5p 45n 0 5p
write v1.98.raw v(ck) i(vdd) v(om0) v(op0) v(om1) v(op1) v(om2) v(op2) v(om3) v(op3) v(om4) v(op4) v(om5) v(op5)
.endc
.end
