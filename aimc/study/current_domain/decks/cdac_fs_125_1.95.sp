* cdac_fs_125_1.95
.option scale=1.0u
.param mc_mm_switch=0
.param mc_pr_switch=0
* MOSFET
.include "$PDK_ROOT/sky130A/libs.tech/ngspice/corners/fs.spice"
* Resistor/Capacitor
.include "$PDK_ROOT/sky130A/libs.tech/ngspice/r+c/res_typical__cap_typical.spice"
.include "$PDK_ROOT/sky130A/libs.tech/ngspice/r+c/res_typical__cap_typical__lin.spice"
* Special cells
.include "$PDK_ROOT/sky130A/libs.tech/ngspice/corners/fs/specialized_cells.spice"

.temp 125
vdd vdd 0 1.95
vgn gn 0 pulse(0 1.95 1n 20p 20p 30n 60n)
vgp gp 0 pulse(1.95 0 1n 20p 20p 30n 60n)
xn dn gn 0 0 sky130_fd_pr__nfet_01v8 w=2 l=0.15 nf=1 ad=0.5300 as=0.5300 pd=4.530 ps=4.530
cn dn 0 4.2276e-14 ic=1.95
xp dp gp vdd vdd sky130_fd_pr__pfet_01v8 w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
cp dp 0 4.2276e-14 ic=0
.control
tran 1p 25n 0 1p uic
write o.raw v(dn) v(dp)
.endc
.end
