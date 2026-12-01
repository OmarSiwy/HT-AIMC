* cross-coupled latches, fs
.option scale=1.0u
.lib "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice" fs
.model swm sw vt=0.5 vh=0.1 ron=1 roff=1e9
vctl ctl 0 pulse(1 0 2n 1p 1p 80n 160n)
vddl vddl 0 1.8
.subckt inv_svt in out vdd vss
xn out in vss vss sky130_fd_pr__nfet_01v8 w=0.42 l=0.15 nf=1 ad=0.1113 pd=1.37 as=0.1113 ps=1.37
xp out in vdd vdd sky130_fd_pr__pfet_01v8 w=0.84 l=0.15 nf=1 ad=0.2226 pd=2.21 as=0.2226 ps=2.21
.ends
xla_svt_0 a_svt_0 b_svt_0 vddl 0 inv_svt
xlb_svt_0 b_svt_0 a_svt_0 vddl 0 inv_svt
sl_svt_0 a_svt_0 n_svt_0 ctl 0 swm
vk_svt_0 n_svt_0 b_svt_0 0.2m
xla_svt_2 a_svt_2 b_svt_2 vddl 0 inv_svt
xlb_svt_2 b_svt_2 a_svt_2 vddl 0 inv_svt
sl_svt_2 a_svt_2 n_svt_2 ctl 0 swm
vk_svt_2 n_svt_2 b_svt_2 0.2m
cla_svt_2 a_svt_2 0 2f
clb_svt_2 b_svt_2 0 2f
.subckt inv_hd in out vdd vss
xn out in vss vss sky130_fd_pr__nfet_01v8 w=0.42 l=0.15 nf=1 ad=0.1113 pd=1.37 as=0.1113 ps=1.37
xp out in vdd vdd sky130_fd_pr__pfet_01v8_hvt w=0.84 l=0.15 nf=1 ad=0.2226 pd=2.21 as=0.2226 ps=2.21
.ends
xla_hd_0 a_hd_0 b_hd_0 vddl 0 inv_hd
xlb_hd_0 b_hd_0 a_hd_0 vddl 0 inv_hd
sl_hd_0 a_hd_0 n_hd_0 ctl 0 swm
vk_hd_0 n_hd_0 b_hd_0 0.2m
xla_hd_2 a_hd_2 b_hd_2 vddl 0 inv_hd
xlb_hd_2 b_hd_2 a_hd_2 vddl 0 inv_hd
sl_hd_2 a_hd_2 n_hd_2 ctl 0 swm
vk_hd_2 n_hd_2 b_hd_2 0.2m
cla_hd_2 a_hd_2 0 2f
clb_hd_2 b_hd_2 0 2f
.subckt inv_lvt in out vdd vss
xn out in vss vss sky130_fd_pr__nfet_01v8_lvt w=0.42 l=0.15 nf=1 ad=0.1113 pd=1.37 as=0.1113 ps=1.37
xp out in vdd vdd sky130_fd_pr__pfet_01v8 w=0.84 l=0.15 nf=1 ad=0.2226 pd=2.21 as=0.2226 ps=2.21
.ends
xla_lvt_0 a_lvt_0 b_lvt_0 vddl 0 inv_lvt
xlb_lvt_0 b_lvt_0 a_lvt_0 vddl 0 inv_lvt
sl_lvt_0 a_lvt_0 n_lvt_0 ctl 0 swm
vk_lvt_0 n_lvt_0 b_lvt_0 0.2m
xla_lvt_2 a_lvt_2 b_lvt_2 vddl 0 inv_lvt
xlb_lvt_2 b_lvt_2 a_lvt_2 vddl 0 inv_lvt
sl_lvt_2 a_lvt_2 n_lvt_2 ctl 0 swm
vk_lvt_2 n_lvt_2 b_lvt_2 0.2m
cla_lvt_2 a_lvt_2 0 2f
clb_lvt_2 b_lvt_2 0 2f
.control
save v(a_svt_0) v(b_svt_0) v(a_svt_2) v(b_svt_2) v(a_hd_0) v(b_hd_0) v(a_hd_2) v(b_hd_2) v(a_lvt_0) v(b_lvt_0) v(a_lvt_2) v(b_lvt_2)
option temp=-40
alter vddl dc=1.62
tran 2p 4e-08
write la_m40_1.62.raw v(a_svt_0) v(b_svt_0) v(a_svt_2) v(b_svt_2) v(a_hd_0) v(b_hd_0) v(a_hd_2) v(b_hd_2) v(a_lvt_0) v(b_lvt_0) v(a_lvt_2) v(b_lvt_2)
option temp=-40
alter vddl dc=1.8
tran 2p 4e-08
write la_m40_1.8.raw v(a_svt_0) v(b_svt_0) v(a_svt_2) v(b_svt_2) v(a_hd_0) v(b_hd_0) v(a_hd_2) v(b_hd_2) v(a_lvt_0) v(b_lvt_0) v(a_lvt_2) v(b_lvt_2)
option temp=-40
alter vddl dc=1.98
tran 2p 4e-08
write la_m40_1.98.raw v(a_svt_0) v(b_svt_0) v(a_svt_2) v(b_svt_2) v(a_hd_0) v(b_hd_0) v(a_hd_2) v(b_hd_2) v(a_lvt_0) v(b_lvt_0) v(a_lvt_2) v(b_lvt_2)
option temp=27
alter vddl dc=1.62
tran 2p 4e-08
write la_27_1.62.raw v(a_svt_0) v(b_svt_0) v(a_svt_2) v(b_svt_2) v(a_hd_0) v(b_hd_0) v(a_hd_2) v(b_hd_2) v(a_lvt_0) v(b_lvt_0) v(a_lvt_2) v(b_lvt_2)
option temp=27
alter vddl dc=1.8
tran 2p 4e-08
write la_27_1.8.raw v(a_svt_0) v(b_svt_0) v(a_svt_2) v(b_svt_2) v(a_hd_0) v(b_hd_0) v(a_hd_2) v(b_hd_2) v(a_lvt_0) v(b_lvt_0) v(a_lvt_2) v(b_lvt_2)
option temp=27
alter vddl dc=1.98
tran 2p 4e-08
write la_27_1.98.raw v(a_svt_0) v(b_svt_0) v(a_svt_2) v(b_svt_2) v(a_hd_0) v(b_hd_0) v(a_hd_2) v(b_hd_2) v(a_lvt_0) v(b_lvt_0) v(a_lvt_2) v(b_lvt_2)
option temp=125
alter vddl dc=1.62
tran 2p 4e-08
write la_125_1.62.raw v(a_svt_0) v(b_svt_0) v(a_svt_2) v(b_svt_2) v(a_hd_0) v(b_hd_0) v(a_hd_2) v(b_hd_2) v(a_lvt_0) v(b_lvt_0) v(a_lvt_2) v(b_lvt_2)
option temp=125
alter vddl dc=1.8
tran 2p 4e-08
write la_125_1.8.raw v(a_svt_0) v(b_svt_0) v(a_svt_2) v(b_svt_2) v(a_hd_0) v(b_hd_0) v(a_hd_2) v(b_hd_2) v(a_lvt_0) v(b_lvt_0) v(a_lvt_2) v(b_lvt_2)
option temp=125
alter vddl dc=1.98
tran 2p 4e-08
write la_125_1.98.raw v(a_svt_0) v(b_svt_0) v(a_svt_2) v(b_svt_2) v(a_hd_0) v(b_hd_0) v(a_hd_2) v(b_hd_2) v(a_lvt_0) v(b_lvt_0) v(a_lvt_2) v(b_lvt_2)
.endc
.end
