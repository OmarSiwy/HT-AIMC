* capacitors tt
.option scale=1.0u
.lib "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice" tt
vm0 c0 0 0 ac 1
xm0 c0 0 sky130_fd_pr__cap_mim_m3_1 w=1 l=1
vm1 c1 0 0 ac 1
xm1 c1 0 sky130_fd_pr__cap_mim_m3_1 w=2 l=2
vm2 c2 0 0 ac 1
xm2 c2 0 sky130_fd_pr__cap_mim_m3_1 w=5 l=5
vm3 c3 0 0 ac 1
xm3 c3 0 sky130_fd_pr__cap_mim_m3_1 w=10 l=10
vm4 c4 0 0 ac 1
xm4 c4 0 sky130_fd_pr__cap_mim_m3_1 w=20 l=20
vm5 c5 0 0 ac 1
xm5 c5 0 sky130_fd_pr__cap_mim_m3_2 w=1 l=1
vm6 c6 0 0 ac 1
xm6 c6 0 sky130_fd_pr__cap_mim_m3_2 w=2 l=2
vm7 c7 0 0 ac 1
xm7 c7 0 sky130_fd_pr__cap_mim_m3_2 w=5 l=5
vm8 c8 0 0 ac 1
xm8 c8 0 sky130_fd_pr__cap_mim_m3_2 w=10 l=10
vm9 c9 0 0 ac 1
xm9 c9 0 sky130_fd_pr__cap_mim_m3_2 w=20 l=20
vm10 c10 0 0 ac 1
xm10 c10 0 vb10 sky130_fd_pr__cap_vpp_02p7x06p1_m1m2m3m4_shieldl1_fingercap
vb10 vb10 0 0
vm11 c11 0 0 ac 1
xm11 c11 0 vb11 sky130_fd_pr__cap_vpp_04p4x04p6_m1m2m3_shieldl1
vb11 vb11 0 0
vm12 c12 0 0 ac 1
xm12 c12 0 vb12 sky130_fd_pr__cap_vpp_08p6x07p8_m1m2m3_shieldl1
vb12 vb12 0 0
vm13 c13 0 0 ac 1
xm13 c13 0 vb13 sky130_fd_pr__cap_vpp_11p5x11p7_m1m4_noshield
vb13 vb13 0 0
vm14 c14 0 0 ac 1
xm14 c14 0 vb14 0 sky130_fd_pr__cap_vpp_11p5x11p7_m1m2m3m4_shieldm5
vb14 vb14 0 0
vm15 c15 0 0 ac 1
xm15 c15 0 vb15 0 sky130_fd_pr__cap_vpp_11p5x11p7_l1m1m2m3m4_shieldm5
vb15 vb15 0 0
.control
save i(vm0) i(vm1) i(vm2) i(vm3) i(vm4) i(vm5) i(vm6) i(vm7) i(vm8) i(vm9) i(vm10) i(vb10) i(vm11) i(vb11) i(vm12) i(vb12) i(vm13) i(vb13) i(vm14) i(vb14) i(vm15) i(vb15)
ac lin 1 1meg 1meg
write cap.raw
.endc
.end
