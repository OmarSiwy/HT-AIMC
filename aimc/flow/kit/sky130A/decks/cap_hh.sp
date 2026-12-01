* capacitors hh
.option scale=1.0u
.lib "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice" hh
vm0 c0 0 0 ac 1
xm0 c0 0 sky130_fd_pr__cap_mim_m3_1 w=5 l=5
vm1 c1 0 0 ac 1
xm1 c1 0 sky130_fd_pr__cap_mim_m3_1 w=10 l=10
vm2 c2 0 0 ac 1
xm2 c2 0 sky130_fd_pr__cap_mim_m3_2 w=5 l=5
vm3 c3 0 0 ac 1
xm3 c3 0 sky130_fd_pr__cap_mim_m3_2 w=10 l=10
vm4 c4 0 0 ac 1
xm4 c4 0 vb4 sky130_fd_pr__cap_vpp_02p7x06p1_m1m2m3m4_shieldl1_fingercap
vb4 vb4 0 0
vm5 c5 0 0 ac 1
xm5 c5 0 vb5 sky130_fd_pr__cap_vpp_04p4x04p6_m1m2m3_shieldl1
vb5 vb5 0 0
vm6 c6 0 0 ac 1
xm6 c6 0 vb6 sky130_fd_pr__cap_vpp_08p6x07p8_m1m2m3_shieldl1
vb6 vb6 0 0
vm7 c7 0 0 ac 1
xm7 c7 0 vb7 sky130_fd_pr__cap_vpp_11p5x11p7_m1m4_noshield
vb7 vb7 0 0
vm8 c8 0 0 ac 1
xm8 c8 0 vb8 0 sky130_fd_pr__cap_vpp_11p5x11p7_m1m2m3m4_shieldm5
vb8 vb8 0 0
vm9 c9 0 0 ac 1
xm9 c9 0 vb9 0 sky130_fd_pr__cap_vpp_11p5x11p7_l1m1m2m3m4_shieldm5
vb9 vb9 0 0
.control
save i(vm0) i(vm1) i(vm2) i(vm3) i(vm4) i(vb4) i(vm5) i(vb5) i(vm6) i(vb6) i(vm7) i(vb7) i(vm8) i(vb8) i(vm9) i(vb9)
ac lin 1 1meg 1meg
write cap.raw
.endc
.end
