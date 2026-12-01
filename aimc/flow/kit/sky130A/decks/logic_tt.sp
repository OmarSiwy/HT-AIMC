* inverter FO2/FO4 chains, Cin, latches, tt
.option scale=1.0u
.lib "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice" tt
.model swm sw vt=0.5 vh=0.1 ron=1 roff=1e12
.param dummy=1
vpin pin 0 pulse(0 1 2n 20p 20p 9.98n 20n)
vdd vdd 0 1.8
bdrv din 0 v=v(pin)*v(vdd)
.subckt inv_svt in out vdd vss
xn out in vss vss sky130_fd_pr__nfet_01v8 w=0.42 l=0.15 nf=1 ad=0.1113 pd=1.37 as=0.1113 ps=1.37
xp out in vdd vdd sky130_fd_pr__pfet_01v8 w=0.84 l=0.15 nf=1 ad=0.2226 pd=2.21 as=0.2226 ps=2.21
.ends
xsvt4_0_0 din nsvt4_0 vdd 0 inv_svt
xsvt4_1_0 nsvt4_0 nsvt4_1 vdd 0 inv_svt
xsvt4_1_1 nsvt4_0 nsvt4_1 vdd 0 inv_svt
xsvt4_1_2 nsvt4_0 nsvt4_1 vdd 0 inv_svt
xsvt4_1_3 nsvt4_0 nsvt4_1 vdd 0 inv_svt
vd2_svt4 vdd2_svt4 0 1.8
xsvt4_2_0 nsvt4_1 nsvt4_2 vdd2_svt4 0 inv_svt
xsvt4_2_1 nsvt4_1 nsvt4_2 vdd2_svt4 0 inv_svt
xsvt4_2_2 nsvt4_1 nsvt4_2 vdd2_svt4 0 inv_svt
xsvt4_2_3 nsvt4_1 nsvt4_2 vdd2_svt4 0 inv_svt
xsvt4_2_4 nsvt4_1 nsvt4_2 vdd2_svt4 0 inv_svt
xsvt4_2_5 nsvt4_1 nsvt4_2 vdd2_svt4 0 inv_svt
xsvt4_2_6 nsvt4_1 nsvt4_2 vdd2_svt4 0 inv_svt
xsvt4_2_7 nsvt4_1 nsvt4_2 vdd2_svt4 0 inv_svt
xsvt4_2_8 nsvt4_1 nsvt4_2 vdd2_svt4 0 inv_svt
xsvt4_2_9 nsvt4_1 nsvt4_2 vdd2_svt4 0 inv_svt
xsvt4_2_10 nsvt4_1 nsvt4_2 vdd2_svt4 0 inv_svt
xsvt4_2_11 nsvt4_1 nsvt4_2 vdd2_svt4 0 inv_svt
xsvt4_2_12 nsvt4_1 nsvt4_2 vdd2_svt4 0 inv_svt
xsvt4_2_13 nsvt4_1 nsvt4_2 vdd2_svt4 0 inv_svt
xsvt4_2_14 nsvt4_1 nsvt4_2 vdd2_svt4 0 inv_svt
xsvt4_2_15 nsvt4_1 nsvt4_2 vdd2_svt4 0 inv_svt
xsvt4_3_0 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_1 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_2 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_3 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_4 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_5 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_6 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_7 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_8 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_9 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_10 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_11 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_12 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_13 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_14 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_15 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_16 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_17 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_18 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_19 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_20 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_21 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_22 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_23 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_24 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_25 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_26 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_27 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_28 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_29 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_30 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_31 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_32 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_33 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_34 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_35 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_36 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_37 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_38 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_39 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_40 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_41 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_42 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_43 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_44 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_45 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_46 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_47 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_48 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_49 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_50 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_51 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_52 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_53 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_54 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_55 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_56 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_57 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_58 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_59 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_60 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_61 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_62 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt4_3_63 nsvt4_2 nsvt4_3 vdd 0 inv_svt
xsvt2_0_0 din nsvt2_0 vdd 0 inv_svt
xsvt2_1_0 nsvt2_0 nsvt2_1 vdd 0 inv_svt
xsvt2_1_1 nsvt2_0 nsvt2_1 vdd 0 inv_svt
vd2_svt2 vdd2_svt2 0 1.8
xsvt2_2_0 nsvt2_1 nsvt2_2 vdd2_svt2 0 inv_svt
xsvt2_2_1 nsvt2_1 nsvt2_2 vdd2_svt2 0 inv_svt
xsvt2_2_2 nsvt2_1 nsvt2_2 vdd2_svt2 0 inv_svt
xsvt2_2_3 nsvt2_1 nsvt2_2 vdd2_svt2 0 inv_svt
xsvt2_3_0 nsvt2_2 nsvt2_3 vdd 0 inv_svt
xsvt2_3_1 nsvt2_2 nsvt2_3 vdd 0 inv_svt
xsvt2_3_2 nsvt2_2 nsvt2_3 vdd 0 inv_svt
xsvt2_3_3 nsvt2_2 nsvt2_3 vdd 0 inv_svt
xsvt2_3_4 nsvt2_2 nsvt2_3 vdd 0 inv_svt
xsvt2_3_5 nsvt2_2 nsvt2_3 vdd 0 inv_svt
xsvt2_3_6 nsvt2_2 nsvt2_3 vdd 0 inv_svt
xsvt2_3_7 nsvt2_2 nsvt2_3 vdd 0 inv_svt
vci_svt din ci_svt 0
xci_svt ci_svt co_svt vdd 0 inv_svt
xcl_svt_0 co_svt cl_svt vdd 0 inv_svt
xcl_svt_1 co_svt cl_svt vdd 0 inv_svt
xcl_svt_2 co_svt cl_svt vdd 0 inv_svt
xcl_svt_3 co_svt cl_svt vdd 0 inv_svt
.subckt inv_hd in out vdd vss
xn out in vss vss sky130_fd_pr__nfet_01v8 w=0.42 l=0.15 nf=1 ad=0.1113 pd=1.37 as=0.1113 ps=1.37
xp out in vdd vdd sky130_fd_pr__pfet_01v8_hvt w=0.84 l=0.15 nf=1 ad=0.2226 pd=2.21 as=0.2226 ps=2.21
.ends
xhd4_0_0 din nhd4_0 vdd 0 inv_hd
xhd4_1_0 nhd4_0 nhd4_1 vdd 0 inv_hd
xhd4_1_1 nhd4_0 nhd4_1 vdd 0 inv_hd
xhd4_1_2 nhd4_0 nhd4_1 vdd 0 inv_hd
xhd4_1_3 nhd4_0 nhd4_1 vdd 0 inv_hd
vd2_hd4 vdd2_hd4 0 1.8
xhd4_2_0 nhd4_1 nhd4_2 vdd2_hd4 0 inv_hd
xhd4_2_1 nhd4_1 nhd4_2 vdd2_hd4 0 inv_hd
xhd4_2_2 nhd4_1 nhd4_2 vdd2_hd4 0 inv_hd
xhd4_2_3 nhd4_1 nhd4_2 vdd2_hd4 0 inv_hd
xhd4_2_4 nhd4_1 nhd4_2 vdd2_hd4 0 inv_hd
xhd4_2_5 nhd4_1 nhd4_2 vdd2_hd4 0 inv_hd
xhd4_2_6 nhd4_1 nhd4_2 vdd2_hd4 0 inv_hd
xhd4_2_7 nhd4_1 nhd4_2 vdd2_hd4 0 inv_hd
xhd4_2_8 nhd4_1 nhd4_2 vdd2_hd4 0 inv_hd
xhd4_2_9 nhd4_1 nhd4_2 vdd2_hd4 0 inv_hd
xhd4_2_10 nhd4_1 nhd4_2 vdd2_hd4 0 inv_hd
xhd4_2_11 nhd4_1 nhd4_2 vdd2_hd4 0 inv_hd
xhd4_2_12 nhd4_1 nhd4_2 vdd2_hd4 0 inv_hd
xhd4_2_13 nhd4_1 nhd4_2 vdd2_hd4 0 inv_hd
xhd4_2_14 nhd4_1 nhd4_2 vdd2_hd4 0 inv_hd
xhd4_2_15 nhd4_1 nhd4_2 vdd2_hd4 0 inv_hd
xhd4_3_0 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_1 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_2 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_3 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_4 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_5 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_6 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_7 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_8 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_9 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_10 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_11 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_12 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_13 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_14 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_15 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_16 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_17 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_18 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_19 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_20 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_21 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_22 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_23 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_24 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_25 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_26 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_27 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_28 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_29 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_30 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_31 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_32 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_33 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_34 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_35 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_36 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_37 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_38 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_39 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_40 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_41 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_42 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_43 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_44 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_45 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_46 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_47 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_48 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_49 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_50 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_51 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_52 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_53 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_54 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_55 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_56 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_57 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_58 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_59 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_60 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_61 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_62 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd4_3_63 nhd4_2 nhd4_3 vdd 0 inv_hd
xhd2_0_0 din nhd2_0 vdd 0 inv_hd
xhd2_1_0 nhd2_0 nhd2_1 vdd 0 inv_hd
xhd2_1_1 nhd2_0 nhd2_1 vdd 0 inv_hd
vd2_hd2 vdd2_hd2 0 1.8
xhd2_2_0 nhd2_1 nhd2_2 vdd2_hd2 0 inv_hd
xhd2_2_1 nhd2_1 nhd2_2 vdd2_hd2 0 inv_hd
xhd2_2_2 nhd2_1 nhd2_2 vdd2_hd2 0 inv_hd
xhd2_2_3 nhd2_1 nhd2_2 vdd2_hd2 0 inv_hd
xhd2_3_0 nhd2_2 nhd2_3 vdd 0 inv_hd
xhd2_3_1 nhd2_2 nhd2_3 vdd 0 inv_hd
xhd2_3_2 nhd2_2 nhd2_3 vdd 0 inv_hd
xhd2_3_3 nhd2_2 nhd2_3 vdd 0 inv_hd
xhd2_3_4 nhd2_2 nhd2_3 vdd 0 inv_hd
xhd2_3_5 nhd2_2 nhd2_3 vdd 0 inv_hd
xhd2_3_6 nhd2_2 nhd2_3 vdd 0 inv_hd
xhd2_3_7 nhd2_2 nhd2_3 vdd 0 inv_hd
vci_hd din ci_hd 0
xci_hd ci_hd co_hd vdd 0 inv_hd
xcl_hd_0 co_hd cl_hd vdd 0 inv_hd
xcl_hd_1 co_hd cl_hd vdd 0 inv_hd
xcl_hd_2 co_hd cl_hd vdd 0 inv_hd
xcl_hd_3 co_hd cl_hd vdd 0 inv_hd
.subckt inv_lvt in out vdd vss
xn out in vss vss sky130_fd_pr__nfet_01v8_lvt w=0.42 l=0.15 nf=1 ad=0.1113 pd=1.37 as=0.1113 ps=1.37
xp out in vdd vdd sky130_fd_pr__pfet_01v8 w=0.84 l=0.15 nf=1 ad=0.2226 pd=2.21 as=0.2226 ps=2.21
.ends
xlvt4_0_0 din nlvt4_0 vdd 0 inv_lvt
xlvt4_1_0 nlvt4_0 nlvt4_1 vdd 0 inv_lvt
xlvt4_1_1 nlvt4_0 nlvt4_1 vdd 0 inv_lvt
xlvt4_1_2 nlvt4_0 nlvt4_1 vdd 0 inv_lvt
xlvt4_1_3 nlvt4_0 nlvt4_1 vdd 0 inv_lvt
vd2_lvt4 vdd2_lvt4 0 1.8
xlvt4_2_0 nlvt4_1 nlvt4_2 vdd2_lvt4 0 inv_lvt
xlvt4_2_1 nlvt4_1 nlvt4_2 vdd2_lvt4 0 inv_lvt
xlvt4_2_2 nlvt4_1 nlvt4_2 vdd2_lvt4 0 inv_lvt
xlvt4_2_3 nlvt4_1 nlvt4_2 vdd2_lvt4 0 inv_lvt
xlvt4_2_4 nlvt4_1 nlvt4_2 vdd2_lvt4 0 inv_lvt
xlvt4_2_5 nlvt4_1 nlvt4_2 vdd2_lvt4 0 inv_lvt
xlvt4_2_6 nlvt4_1 nlvt4_2 vdd2_lvt4 0 inv_lvt
xlvt4_2_7 nlvt4_1 nlvt4_2 vdd2_lvt4 0 inv_lvt
xlvt4_2_8 nlvt4_1 nlvt4_2 vdd2_lvt4 0 inv_lvt
xlvt4_2_9 nlvt4_1 nlvt4_2 vdd2_lvt4 0 inv_lvt
xlvt4_2_10 nlvt4_1 nlvt4_2 vdd2_lvt4 0 inv_lvt
xlvt4_2_11 nlvt4_1 nlvt4_2 vdd2_lvt4 0 inv_lvt
xlvt4_2_12 nlvt4_1 nlvt4_2 vdd2_lvt4 0 inv_lvt
xlvt4_2_13 nlvt4_1 nlvt4_2 vdd2_lvt4 0 inv_lvt
xlvt4_2_14 nlvt4_1 nlvt4_2 vdd2_lvt4 0 inv_lvt
xlvt4_2_15 nlvt4_1 nlvt4_2 vdd2_lvt4 0 inv_lvt
xlvt4_3_0 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_1 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_2 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_3 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_4 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_5 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_6 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_7 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_8 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_9 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_10 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_11 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_12 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_13 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_14 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_15 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_16 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_17 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_18 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_19 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_20 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_21 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_22 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_23 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_24 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_25 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_26 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_27 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_28 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_29 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_30 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_31 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_32 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_33 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_34 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_35 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_36 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_37 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_38 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_39 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_40 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_41 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_42 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_43 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_44 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_45 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_46 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_47 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_48 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_49 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_50 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_51 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_52 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_53 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_54 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_55 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_56 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_57 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_58 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_59 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_60 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_61 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_62 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt4_3_63 nlvt4_2 nlvt4_3 vdd 0 inv_lvt
xlvt2_0_0 din nlvt2_0 vdd 0 inv_lvt
xlvt2_1_0 nlvt2_0 nlvt2_1 vdd 0 inv_lvt
xlvt2_1_1 nlvt2_0 nlvt2_1 vdd 0 inv_lvt
vd2_lvt2 vdd2_lvt2 0 1.8
xlvt2_2_0 nlvt2_1 nlvt2_2 vdd2_lvt2 0 inv_lvt
xlvt2_2_1 nlvt2_1 nlvt2_2 vdd2_lvt2 0 inv_lvt
xlvt2_2_2 nlvt2_1 nlvt2_2 vdd2_lvt2 0 inv_lvt
xlvt2_2_3 nlvt2_1 nlvt2_2 vdd2_lvt2 0 inv_lvt
xlvt2_3_0 nlvt2_2 nlvt2_3 vdd 0 inv_lvt
xlvt2_3_1 nlvt2_2 nlvt2_3 vdd 0 inv_lvt
xlvt2_3_2 nlvt2_2 nlvt2_3 vdd 0 inv_lvt
xlvt2_3_3 nlvt2_2 nlvt2_3 vdd 0 inv_lvt
xlvt2_3_4 nlvt2_2 nlvt2_3 vdd 0 inv_lvt
xlvt2_3_5 nlvt2_2 nlvt2_3 vdd 0 inv_lvt
xlvt2_3_6 nlvt2_2 nlvt2_3 vdd 0 inv_lvt
xlvt2_3_7 nlvt2_2 nlvt2_3 vdd 0 inv_lvt
vci_lvt din ci_lvt 0
xci_lvt ci_lvt co_lvt vdd 0 inv_lvt
xcl_lvt_0 co_lvt cl_lvt vdd 0 inv_lvt
xcl_lvt_1 co_lvt cl_lvt vdd 0 inv_lvt
xcl_lvt_2 co_lvt cl_lvt vdd 0 inv_lvt
xcl_lvt_3 co_lvt cl_lvt vdd 0 inv_lvt
.control
save all
option temp=-40
alter vdd dc=1.62
alter vd2_svt4 dc=1.62
alter vd2_svt2 dc=1.62
alter vd2_hd4 dc=1.62
alter vd2_hd2 dc=1.62
alter vd2_lvt4 dc=1.62
alter vd2_lvt2 dc=1.62
tran 2p 24n
write tr_m40_1.62.raw nsvt4_1 nsvt4_2 i(vd2_svt4) nsvt2_1 nsvt2_2 i(vd2_svt2) i(vci_svt) co_svt nhd4_1 nhd4_2 i(vd2_hd4) nhd2_1 nhd2_2 i(vd2_hd2) i(vci_hd) co_hd nlvt4_1 nlvt4_2 i(vd2_lvt4) nlvt2_1 nlvt2_2 i(vd2_lvt2) i(vci_lvt) co_lvt
option temp=-40
alter vdd dc=1.8
alter vd2_svt4 dc=1.8
alter vd2_svt2 dc=1.8
alter vd2_hd4 dc=1.8
alter vd2_hd2 dc=1.8
alter vd2_lvt4 dc=1.8
alter vd2_lvt2 dc=1.8
tran 2p 24n
write tr_m40_1.8.raw nsvt4_1 nsvt4_2 i(vd2_svt4) nsvt2_1 nsvt2_2 i(vd2_svt2) i(vci_svt) co_svt nhd4_1 nhd4_2 i(vd2_hd4) nhd2_1 nhd2_2 i(vd2_hd2) i(vci_hd) co_hd nlvt4_1 nlvt4_2 i(vd2_lvt4) nlvt2_1 nlvt2_2 i(vd2_lvt2) i(vci_lvt) co_lvt
option temp=-40
alter vdd dc=1.98
alter vd2_svt4 dc=1.98
alter vd2_svt2 dc=1.98
alter vd2_hd4 dc=1.98
alter vd2_hd2 dc=1.98
alter vd2_lvt4 dc=1.98
alter vd2_lvt2 dc=1.98
tran 2p 24n
write tr_m40_1.98.raw nsvt4_1 nsvt4_2 i(vd2_svt4) nsvt2_1 nsvt2_2 i(vd2_svt2) i(vci_svt) co_svt nhd4_1 nhd4_2 i(vd2_hd4) nhd2_1 nhd2_2 i(vd2_hd2) i(vci_hd) co_hd nlvt4_1 nlvt4_2 i(vd2_lvt4) nlvt2_1 nlvt2_2 i(vd2_lvt2) i(vci_lvt) co_lvt
option temp=27
alter vdd dc=1.62
alter vd2_svt4 dc=1.62
alter vd2_svt2 dc=1.62
alter vd2_hd4 dc=1.62
alter vd2_hd2 dc=1.62
alter vd2_lvt4 dc=1.62
alter vd2_lvt2 dc=1.62
tran 2p 24n
write tr_27_1.62.raw nsvt4_1 nsvt4_2 i(vd2_svt4) nsvt2_1 nsvt2_2 i(vd2_svt2) i(vci_svt) co_svt nhd4_1 nhd4_2 i(vd2_hd4) nhd2_1 nhd2_2 i(vd2_hd2) i(vci_hd) co_hd nlvt4_1 nlvt4_2 i(vd2_lvt4) nlvt2_1 nlvt2_2 i(vd2_lvt2) i(vci_lvt) co_lvt
option temp=27
alter vdd dc=1.8
alter vd2_svt4 dc=1.8
alter vd2_svt2 dc=1.8
alter vd2_hd4 dc=1.8
alter vd2_hd2 dc=1.8
alter vd2_lvt4 dc=1.8
alter vd2_lvt2 dc=1.8
tran 2p 24n
write tr_27_1.8.raw nsvt4_1 nsvt4_2 i(vd2_svt4) nsvt2_1 nsvt2_2 i(vd2_svt2) i(vci_svt) co_svt nhd4_1 nhd4_2 i(vd2_hd4) nhd2_1 nhd2_2 i(vd2_hd2) i(vci_hd) co_hd nlvt4_1 nlvt4_2 i(vd2_lvt4) nlvt2_1 nlvt2_2 i(vd2_lvt2) i(vci_lvt) co_lvt
option temp=27
alter vdd dc=1.98
alter vd2_svt4 dc=1.98
alter vd2_svt2 dc=1.98
alter vd2_hd4 dc=1.98
alter vd2_hd2 dc=1.98
alter vd2_lvt4 dc=1.98
alter vd2_lvt2 dc=1.98
tran 2p 24n
write tr_27_1.98.raw nsvt4_1 nsvt4_2 i(vd2_svt4) nsvt2_1 nsvt2_2 i(vd2_svt2) i(vci_svt) co_svt nhd4_1 nhd4_2 i(vd2_hd4) nhd2_1 nhd2_2 i(vd2_hd2) i(vci_hd) co_hd nlvt4_1 nlvt4_2 i(vd2_lvt4) nlvt2_1 nlvt2_2 i(vd2_lvt2) i(vci_lvt) co_lvt
option temp=125
alter vdd dc=1.62
alter vd2_svt4 dc=1.62
alter vd2_svt2 dc=1.62
alter vd2_hd4 dc=1.62
alter vd2_hd2 dc=1.62
alter vd2_lvt4 dc=1.62
alter vd2_lvt2 dc=1.62
tran 2p 24n
write tr_125_1.62.raw nsvt4_1 nsvt4_2 i(vd2_svt4) nsvt2_1 nsvt2_2 i(vd2_svt2) i(vci_svt) co_svt nhd4_1 nhd4_2 i(vd2_hd4) nhd2_1 nhd2_2 i(vd2_hd2) i(vci_hd) co_hd nlvt4_1 nlvt4_2 i(vd2_lvt4) nlvt2_1 nlvt2_2 i(vd2_lvt2) i(vci_lvt) co_lvt
option temp=125
alter vdd dc=1.8
alter vd2_svt4 dc=1.8
alter vd2_svt2 dc=1.8
alter vd2_hd4 dc=1.8
alter vd2_hd2 dc=1.8
alter vd2_lvt4 dc=1.8
alter vd2_lvt2 dc=1.8
tran 2p 24n
write tr_125_1.8.raw nsvt4_1 nsvt4_2 i(vd2_svt4) nsvt2_1 nsvt2_2 i(vd2_svt2) i(vci_svt) co_svt nhd4_1 nhd4_2 i(vd2_hd4) nhd2_1 nhd2_2 i(vd2_hd2) i(vci_hd) co_hd nlvt4_1 nlvt4_2 i(vd2_lvt4) nlvt2_1 nlvt2_2 i(vd2_lvt2) i(vci_lvt) co_lvt
option temp=125
alter vdd dc=1.98
alter vd2_svt4 dc=1.98
alter vd2_svt2 dc=1.98
alter vd2_hd4 dc=1.98
alter vd2_hd2 dc=1.98
alter vd2_lvt4 dc=1.98
alter vd2_lvt2 dc=1.98
tran 2p 24n
write tr_125_1.98.raw nsvt4_1 nsvt4_2 i(vd2_svt4) nsvt2_1 nsvt2_2 i(vd2_svt2) i(vci_svt) co_svt nhd4_1 nhd4_2 i(vd2_hd4) nhd2_1 nhd2_2 i(vd2_hd2) i(vci_hd) co_hd nlvt4_1 nlvt4_2 i(vd2_lvt4) nlvt2_1 nlvt2_2 i(vd2_lvt2) i(vci_lvt) co_lvt
.endc
.end
