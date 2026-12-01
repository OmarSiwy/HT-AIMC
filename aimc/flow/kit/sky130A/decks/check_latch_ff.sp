* check: latch regeneration, W 2/4 um, 5 fF
.option scale=1.0u
.lib "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice" ff
.temp 125
.model swm sw vt=0.5 vh=0.1 ron=1 roff=1e9
vctl ctl 0 pulse(1 0 2n 1p 1p 40n 80n)
vdd vdd 0 1.98
.subckt inv_big in out vdd vss
xn out in vss vss sky130_fd_pr__nfet_01v8 w=2 l=0.15 nf=1 ad=0.53 pd=4.53 as=0.53 ps=4.53
xp out in vdd vdd sky130_fd_pr__pfet_01v8 w=4 l=0.15 nf=1 ad=1.06 pd=8.53 as=1.06 ps=8.53
.ends
xla_c a_c b_c vdd 0 inv_big
xlb_c b_c a_c vdd 0 inv_big
sl_c a_c n_c ctl 0 swm
vk_c n_c b_c 1m
cla_c a_c 0 5f
clb_c b_c 0 5f
.control
tran 1p 12n
write l.raw v(a_c) v(b_c)
.endc
.end
