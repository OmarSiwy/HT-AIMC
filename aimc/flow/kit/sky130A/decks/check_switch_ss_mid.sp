* check: nfet switch settles a capacitor
.option scale=1.0u
.lib "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice" ss
.temp -40
vg g 0 1.62
vb s 0 pulse(0.6 0.65 1n 1p 1p 400n 800n)
x1 d g s 0 sky130_fd_pr__nfet_01v8 w=2 l=0.15 nf=1 ad=0.53 pd=4.53 as=0.53 ps=4.53
c1 d 0 1e-13
.control
tran 1p 60n
write s.raw v(d)
.endc
.end
