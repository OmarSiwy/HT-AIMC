* cell_ff_125
.option scale=1.0u
.param mc_mm_switch=0
.param mc_pr_switch=0
* MOSFET
.include "$PDK_ROOT/sky130A/libs.tech/ngspice/corners/ff.spice"
* Resistor/Capacitor
.include "$PDK_ROOT/sky130A/libs.tech/ngspice/r+c/res_typical__cap_typical.spice"
.include "$PDK_ROOT/sky130A/libs.tech/ngspice/r+c/res_typical__cap_typical__lin.spice"
* Special cells
.include "$PDK_ROOT/sky130A/libs.tech/ngspice/corners/ff/specialized_cells.spice"

.temp 125
vc c 0 0.4
vr r 0 0.4
vg g 0 1.8
vm0 c d0 0
xa0 d0 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
vm1 c d1 0
xa1 d1 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
vm2 c d2 0
xa2 d2 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
vm3 c d3 0
xa3 d3 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
vm4 c d4 0
xa4 d4 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
.control
alter vg 1.62
dc vr 0.4 0.2 -0.01
write v1.62.raw i(vm0) i(vm1) i(vm2) i(vm3) i(vm4)
alter vg 1.8
dc vr 0.4 0.2 -0.01
write v1.8.raw i(vm0) i(vm1) i(vm2) i(vm3) i(vm4)
alter vg 1.95
dc vr 0.4 0.2 -0.01
write v1.95.raw i(vm0) i(vm1) i(vm2) i(vm3) i(vm4)
alter vg 1.98
dc vr 0.4 0.2 -0.01
write v1.98.raw i(vm0) i(vm1) i(vm2) i(vm3) i(vm4)
.endc
.end
