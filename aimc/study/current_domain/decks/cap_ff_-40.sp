* cap_ff_-40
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

.temp -40
vg g 0 1.8
vr r 0 dc 0.4 pulse(0.4 0.2 1n 20p 20p 60n 120n)
va0 p0 0 dc 0.4 ac 1
xon0 p0 g s 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
vb0 q0 0 dc 0.4 ac 1
xof0 q0 0 s 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
vc0 c0 0 0.4
xst0 c0 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
va1 p1 0 dc 0.4 ac 1
xon1 p1 g s 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
vb1 q1 0 dc 0.4 ac 1
xof1 q1 0 s 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
vc1 c1 0 0.4
xst1 c1 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
va2 p2 0 dc 0.4 ac 1
xon2 p2 g s 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
vb2 q2 0 dc 0.4 ac 1
xof2 q2 0 s 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
vc2 c2 0 0.4
xst2 c2 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
va3 p3 0 dc 0.4 ac 1
xon3 p3 g s 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
vb3 q3 0 dc 0.4 ac 1
xof3 q3 0 s 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
vc3 c3 0 0.4
xst3 c3 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
va4 p4 0 dc 0.4 ac 1
xon4 p4 g s 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
vb4 q4 0 dc 0.4 ac 1
xof4 q4 0 s 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
vc4 c4 0 0.4
xst4 c4 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
vs s 0 0.4
.control
alter vg 1.62
ac lin 1 1meg 1meg
write a1.62.raw i(va0) i(vb0) i(va1) i(vb1) i(va2) i(vb2) i(va3) i(vb3) i(va4) i(vb4)
tran 2p 40n 0 2p
write t1.62.raw i(vc0) i(vc1) i(vc2) i(vc3) i(vc4)
alter vg 1.8
ac lin 1 1meg 1meg
write a1.8.raw i(va0) i(vb0) i(va1) i(vb1) i(va2) i(vb2) i(va3) i(vb3) i(va4) i(vb4)
tran 2p 40n 0 2p
write t1.8.raw i(vc0) i(vc1) i(vc2) i(vc3) i(vc4)
alter vg 1.95
ac lin 1 1meg 1meg
write a1.95.raw i(va0) i(vb0) i(va1) i(vb1) i(va2) i(vb2) i(va3) i(vb3) i(va4) i(vb4)
tran 2p 40n 0 2p
write t1.95.raw i(vc0) i(vc1) i(vc2) i(vc3) i(vc4)
alter vg 1.98
ac lin 1 1meg 1meg
write a1.98.raw i(va0) i(vb0) i(va1) i(vb1) i(va2) i(vb2) i(va3) i(vb3) i(va4) i(vb4)
tran 2p 40n 0 2p
write t1.98.raw i(vc0) i(vc1) i(vc2) i(vc3) i(vc4)
.endc
.end
