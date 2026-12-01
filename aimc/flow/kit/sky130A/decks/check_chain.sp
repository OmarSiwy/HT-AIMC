* check: FO8 inverter chain, Wn 1 Wp 2
.option scale=1.0u
.lib "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice" tt
vpin pin 0 pulse(0 1.8 2n 20p 20p 9.98n 20n)
vdd vdd 0 1.8
.subckt inv_w in out vdd vss
xn out in vss vss sky130_fd_pr__nfet_01v8 w=1 l=0.15 nf=1 ad=0.265 pd=2.53 as=0.265 ps=2.53
xp out in vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15 nf=1 ad=0.53 pd=4.53 as=0.53 ps=4.53
.ends
xc0_0 pin n0 vdd 0 inv_w
xc1_0 n0 n1 vdd 0 inv_w
xc1_1 n0 n1 vdd 0 inv_w
xc1_2 n0 n1 vdd 0 inv_w
xc1_3 n0 n1 vdd 0 inv_w
xc1_4 n0 n1 vdd 0 inv_w
xc1_5 n0 n1 vdd 0 inv_w
xc1_6 n0 n1 vdd 0 inv_w
xc1_7 n0 n1 vdd 0 inv_w
xc2_0 n1 n2 vdd 0 inv_w
xc2_1 n1 n2 vdd 0 inv_w
xc2_2 n1 n2 vdd 0 inv_w
xc2_3 n1 n2 vdd 0 inv_w
xc2_4 n1 n2 vdd 0 inv_w
xc2_5 n1 n2 vdd 0 inv_w
xc2_6 n1 n2 vdd 0 inv_w
xc2_7 n1 n2 vdd 0 inv_w
xc2_8 n1 n2 vdd 0 inv_w
xc2_9 n1 n2 vdd 0 inv_w
xc2_10 n1 n2 vdd 0 inv_w
xc2_11 n1 n2 vdd 0 inv_w
xc2_12 n1 n2 vdd 0 inv_w
xc2_13 n1 n2 vdd 0 inv_w
xc2_14 n1 n2 vdd 0 inv_w
xc2_15 n1 n2 vdd 0 inv_w
xc2_16 n1 n2 vdd 0 inv_w
xc2_17 n1 n2 vdd 0 inv_w
xc2_18 n1 n2 vdd 0 inv_w
xc2_19 n1 n2 vdd 0 inv_w
xc2_20 n1 n2 vdd 0 inv_w
xc2_21 n1 n2 vdd 0 inv_w
xc2_22 n1 n2 vdd 0 inv_w
xc2_23 n1 n2 vdd 0 inv_w
xc2_24 n1 n2 vdd 0 inv_w
xc2_25 n1 n2 vdd 0 inv_w
xc2_26 n1 n2 vdd 0 inv_w
xc2_27 n1 n2 vdd 0 inv_w
xc2_28 n1 n2 vdd 0 inv_w
xc2_29 n1 n2 vdd 0 inv_w
xc2_30 n1 n2 vdd 0 inv_w
xc2_31 n1 n2 vdd 0 inv_w
xc2_32 n1 n2 vdd 0 inv_w
xc2_33 n1 n2 vdd 0 inv_w
xc2_34 n1 n2 vdd 0 inv_w
xc2_35 n1 n2 vdd 0 inv_w
xc2_36 n1 n2 vdd 0 inv_w
xc2_37 n1 n2 vdd 0 inv_w
xc2_38 n1 n2 vdd 0 inv_w
xc2_39 n1 n2 vdd 0 inv_w
xc2_40 n1 n2 vdd 0 inv_w
xc2_41 n1 n2 vdd 0 inv_w
xc2_42 n1 n2 vdd 0 inv_w
xc2_43 n1 n2 vdd 0 inv_w
xc2_44 n1 n2 vdd 0 inv_w
xc2_45 n1 n2 vdd 0 inv_w
xc2_46 n1 n2 vdd 0 inv_w
xc2_47 n1 n2 vdd 0 inv_w
xc2_48 n1 n2 vdd 0 inv_w
xc2_49 n1 n2 vdd 0 inv_w
xc2_50 n1 n2 vdd 0 inv_w
xc2_51 n1 n2 vdd 0 inv_w
xc2_52 n1 n2 vdd 0 inv_w
xc2_53 n1 n2 vdd 0 inv_w
xc2_54 n1 n2 vdd 0 inv_w
xc2_55 n1 n2 vdd 0 inv_w
xc2_56 n1 n2 vdd 0 inv_w
xc2_57 n1 n2 vdd 0 inv_w
xc2_58 n1 n2 vdd 0 inv_w
xc2_59 n1 n2 vdd 0 inv_w
xc2_60 n1 n2 vdd 0 inv_w
xc2_61 n1 n2 vdd 0 inv_w
xc2_62 n1 n2 vdd 0 inv_w
xc2_63 n1 n2 vdd 0 inv_w
.control
tran 1p 24n
write c.raw v(n0) v(n1)
.endc
.end
