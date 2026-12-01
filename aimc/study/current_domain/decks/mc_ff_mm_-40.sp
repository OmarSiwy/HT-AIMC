* mc_ff_mm_-40
.option seed=1
.option scale=1.0u
.param mc_mm_switch=1
.param mc_pr_switch=0
* MOSFET
.include "$PDK_ROOT/sky130A/libs.tech/ngspice/corners/ff.spice"
* Resistor/Capacitor
.include "$PDK_ROOT/sky130A/libs.tech/ngspice/r+c/res_typical__cap_typical.spice"
.include "$PDK_ROOT/sky130A/libs.tech/ngspice/r+c/res_typical__cap_typical__lin.spice"
* Special cells
.include "$PDK_ROOT/sky130A/libs.tech/ngspice/corners/ff/specialized_cells.spice"

.temp -40
vc c 0 0.4
vr r 0 0.30000000000000004
vg g 0 1.62
v0_0 c d0_0 0
xm0_0 d0_0 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_1 c d0_1 0
xm0_1 d0_1 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_2 c d0_2 0
xm0_2 d0_2 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_3 c d0_3 0
xm0_3 d0_3 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_4 c d0_4 0
xm0_4 d0_4 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_5 c d0_5 0
xm0_5 d0_5 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_6 c d0_6 0
xm0_6 d0_6 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_7 c d0_7 0
xm0_7 d0_7 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_8 c d0_8 0
xm0_8 d0_8 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_9 c d0_9 0
xm0_9 d0_9 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_10 c d0_10 0
xm0_10 d0_10 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_11 c d0_11 0
xm0_11 d0_11 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_12 c d0_12 0
xm0_12 d0_12 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_13 c d0_13 0
xm0_13 d0_13 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_14 c d0_14 0
xm0_14 d0_14 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_15 c d0_15 0
xm0_15 d0_15 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_16 c d0_16 0
xm0_16 d0_16 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_17 c d0_17 0
xm0_17 d0_17 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_18 c d0_18 0
xm0_18 d0_18 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_19 c d0_19 0
xm0_19 d0_19 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_20 c d0_20 0
xm0_20 d0_20 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_21 c d0_21 0
xm0_21 d0_21 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_22 c d0_22 0
xm0_22 d0_22 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_23 c d0_23 0
xm0_23 d0_23 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_24 c d0_24 0
xm0_24 d0_24 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_25 c d0_25 0
xm0_25 d0_25 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_26 c d0_26 0
xm0_26 d0_26 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_27 c d0_27 0
xm0_27 d0_27 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_28 c d0_28 0
xm0_28 d0_28 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_29 c d0_29 0
xm0_29 d0_29 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_30 c d0_30 0
xm0_30 d0_30 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_31 c d0_31 0
xm0_31 d0_31 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_32 c d0_32 0
xm0_32 d0_32 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_33 c d0_33 0
xm0_33 d0_33 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_34 c d0_34 0
xm0_34 d0_34 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_35 c d0_35 0
xm0_35 d0_35 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_36 c d0_36 0
xm0_36 d0_36 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_37 c d0_37 0
xm0_37 d0_37 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_38 c d0_38 0
xm0_38 d0_38 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_39 c d0_39 0
xm0_39 d0_39 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_40 c d0_40 0
xm0_40 d0_40 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_41 c d0_41 0
xm0_41 d0_41 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_42 c d0_42 0
xm0_42 d0_42 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_43 c d0_43 0
xm0_43 d0_43 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_44 c d0_44 0
xm0_44 d0_44 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_45 c d0_45 0
xm0_45 d0_45 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_46 c d0_46 0
xm0_46 d0_46 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_47 c d0_47 0
xm0_47 d0_47 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_48 c d0_48 0
xm0_48 d0_48 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_49 c d0_49 0
xm0_49 d0_49 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_50 c d0_50 0
xm0_50 d0_50 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_51 c d0_51 0
xm0_51 d0_51 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_52 c d0_52 0
xm0_52 d0_52 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_53 c d0_53 0
xm0_53 d0_53 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_54 c d0_54 0
xm0_54 d0_54 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_55 c d0_55 0
xm0_55 d0_55 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_56 c d0_56 0
xm0_56 d0_56 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_57 c d0_57 0
xm0_57 d0_57 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_58 c d0_58 0
xm0_58 d0_58 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_59 c d0_59 0
xm0_59 d0_59 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_60 c d0_60 0
xm0_60 d0_60 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_61 c d0_61 0
xm0_61 d0_61 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_62 c d0_62 0
xm0_62 d0_62 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_63 c d0_63 0
xm0_63 d0_63 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_64 c d0_64 0
xm0_64 d0_64 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_65 c d0_65 0
xm0_65 d0_65 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_66 c d0_66 0
xm0_66 d0_66 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_67 c d0_67 0
xm0_67 d0_67 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_68 c d0_68 0
xm0_68 d0_68 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_69 c d0_69 0
xm0_69 d0_69 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_70 c d0_70 0
xm0_70 d0_70 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_71 c d0_71 0
xm0_71 d0_71 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_72 c d0_72 0
xm0_72 d0_72 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_73 c d0_73 0
xm0_73 d0_73 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_74 c d0_74 0
xm0_74 d0_74 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_75 c d0_75 0
xm0_75 d0_75 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_76 c d0_76 0
xm0_76 d0_76 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_77 c d0_77 0
xm0_77 d0_77 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_78 c d0_78 0
xm0_78 d0_78 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_79 c d0_79 0
xm0_79 d0_79 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_80 c d0_80 0
xm0_80 d0_80 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_81 c d0_81 0
xm0_81 d0_81 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_82 c d0_82 0
xm0_82 d0_82 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_83 c d0_83 0
xm0_83 d0_83 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_84 c d0_84 0
xm0_84 d0_84 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_85 c d0_85 0
xm0_85 d0_85 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_86 c d0_86 0
xm0_86 d0_86 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_87 c d0_87 0
xm0_87 d0_87 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_88 c d0_88 0
xm0_88 d0_88 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_89 c d0_89 0
xm0_89 d0_89 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_90 c d0_90 0
xm0_90 d0_90 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_91 c d0_91 0
xm0_91 d0_91 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_92 c d0_92 0
xm0_92 d0_92 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_93 c d0_93 0
xm0_93 d0_93 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_94 c d0_94 0
xm0_94 d0_94 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_95 c d0_95 0
xm0_95 d0_95 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_96 c d0_96 0
xm0_96 d0_96 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_97 c d0_97 0
xm0_97 d0_97 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_98 c d0_98 0
xm0_98 d0_98 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_99 c d0_99 0
xm0_99 d0_99 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_100 c d0_100 0
xm0_100 d0_100 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_101 c d0_101 0
xm0_101 d0_101 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_102 c d0_102 0
xm0_102 d0_102 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_103 c d0_103 0
xm0_103 d0_103 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_104 c d0_104 0
xm0_104 d0_104 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_105 c d0_105 0
xm0_105 d0_105 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_106 c d0_106 0
xm0_106 d0_106 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_107 c d0_107 0
xm0_107 d0_107 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_108 c d0_108 0
xm0_108 d0_108 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_109 c d0_109 0
xm0_109 d0_109 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_110 c d0_110 0
xm0_110 d0_110 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_111 c d0_111 0
xm0_111 d0_111 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_112 c d0_112 0
xm0_112 d0_112 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_113 c d0_113 0
xm0_113 d0_113 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_114 c d0_114 0
xm0_114 d0_114 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_115 c d0_115 0
xm0_115 d0_115 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_116 c d0_116 0
xm0_116 d0_116 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_117 c d0_117 0
xm0_117 d0_117 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_118 c d0_118 0
xm0_118 d0_118 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_119 c d0_119 0
xm0_119 d0_119 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_120 c d0_120 0
xm0_120 d0_120 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_121 c d0_121 0
xm0_121 d0_121 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_122 c d0_122 0
xm0_122 d0_122 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_123 c d0_123 0
xm0_123 d0_123 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_124 c d0_124 0
xm0_124 d0_124 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_125 c d0_125 0
xm0_125 d0_125 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_126 c d0_126 0
xm0_126 d0_126 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_127 c d0_127 0
xm0_127 d0_127 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_128 c d0_128 0
xm0_128 d0_128 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_129 c d0_129 0
xm0_129 d0_129 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_130 c d0_130 0
xm0_130 d0_130 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_131 c d0_131 0
xm0_131 d0_131 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_132 c d0_132 0
xm0_132 d0_132 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_133 c d0_133 0
xm0_133 d0_133 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_134 c d0_134 0
xm0_134 d0_134 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_135 c d0_135 0
xm0_135 d0_135 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_136 c d0_136 0
xm0_136 d0_136 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_137 c d0_137 0
xm0_137 d0_137 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_138 c d0_138 0
xm0_138 d0_138 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_139 c d0_139 0
xm0_139 d0_139 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_140 c d0_140 0
xm0_140 d0_140 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_141 c d0_141 0
xm0_141 d0_141 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_142 c d0_142 0
xm0_142 d0_142 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_143 c d0_143 0
xm0_143 d0_143 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_144 c d0_144 0
xm0_144 d0_144 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_145 c d0_145 0
xm0_145 d0_145 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_146 c d0_146 0
xm0_146 d0_146 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_147 c d0_147 0
xm0_147 d0_147 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_148 c d0_148 0
xm0_148 d0_148 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_149 c d0_149 0
xm0_149 d0_149 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_150 c d0_150 0
xm0_150 d0_150 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_151 c d0_151 0
xm0_151 d0_151 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_152 c d0_152 0
xm0_152 d0_152 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_153 c d0_153 0
xm0_153 d0_153 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_154 c d0_154 0
xm0_154 d0_154 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_155 c d0_155 0
xm0_155 d0_155 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_156 c d0_156 0
xm0_156 d0_156 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_157 c d0_157 0
xm0_157 d0_157 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_158 c d0_158 0
xm0_158 d0_158 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_159 c d0_159 0
xm0_159 d0_159 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_160 c d0_160 0
xm0_160 d0_160 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_161 c d0_161 0
xm0_161 d0_161 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_162 c d0_162 0
xm0_162 d0_162 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_163 c d0_163 0
xm0_163 d0_163 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_164 c d0_164 0
xm0_164 d0_164 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_165 c d0_165 0
xm0_165 d0_165 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_166 c d0_166 0
xm0_166 d0_166 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_167 c d0_167 0
xm0_167 d0_167 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_168 c d0_168 0
xm0_168 d0_168 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_169 c d0_169 0
xm0_169 d0_169 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_170 c d0_170 0
xm0_170 d0_170 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_171 c d0_171 0
xm0_171 d0_171 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_172 c d0_172 0
xm0_172 d0_172 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_173 c d0_173 0
xm0_173 d0_173 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_174 c d0_174 0
xm0_174 d0_174 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_175 c d0_175 0
xm0_175 d0_175 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_176 c d0_176 0
xm0_176 d0_176 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_177 c d0_177 0
xm0_177 d0_177 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_178 c d0_178 0
xm0_178 d0_178 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_179 c d0_179 0
xm0_179 d0_179 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_180 c d0_180 0
xm0_180 d0_180 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_181 c d0_181 0
xm0_181 d0_181 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_182 c d0_182 0
xm0_182 d0_182 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_183 c d0_183 0
xm0_183 d0_183 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_184 c d0_184 0
xm0_184 d0_184 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_185 c d0_185 0
xm0_185 d0_185 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_186 c d0_186 0
xm0_186 d0_186 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_187 c d0_187 0
xm0_187 d0_187 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_188 c d0_188 0
xm0_188 d0_188 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_189 c d0_189 0
xm0_189 d0_189 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_190 c d0_190 0
xm0_190 d0_190 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_191 c d0_191 0
xm0_191 d0_191 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_192 c d0_192 0
xm0_192 d0_192 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_193 c d0_193 0
xm0_193 d0_193 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_194 c d0_194 0
xm0_194 d0_194 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_195 c d0_195 0
xm0_195 d0_195 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_196 c d0_196 0
xm0_196 d0_196 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_197 c d0_197 0
xm0_197 d0_197 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_198 c d0_198 0
xm0_198 d0_198 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v0_199 c d0_199 0
xm0_199 d0_199 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_0 c d1_0 0
xm1_0 d1_0 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_1 c d1_1 0
xm1_1 d1_1 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_2 c d1_2 0
xm1_2 d1_2 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_3 c d1_3 0
xm1_3 d1_3 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_4 c d1_4 0
xm1_4 d1_4 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_5 c d1_5 0
xm1_5 d1_5 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_6 c d1_6 0
xm1_6 d1_6 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_7 c d1_7 0
xm1_7 d1_7 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_8 c d1_8 0
xm1_8 d1_8 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_9 c d1_9 0
xm1_9 d1_9 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_10 c d1_10 0
xm1_10 d1_10 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_11 c d1_11 0
xm1_11 d1_11 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_12 c d1_12 0
xm1_12 d1_12 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_13 c d1_13 0
xm1_13 d1_13 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_14 c d1_14 0
xm1_14 d1_14 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_15 c d1_15 0
xm1_15 d1_15 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_16 c d1_16 0
xm1_16 d1_16 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_17 c d1_17 0
xm1_17 d1_17 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_18 c d1_18 0
xm1_18 d1_18 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_19 c d1_19 0
xm1_19 d1_19 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_20 c d1_20 0
xm1_20 d1_20 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_21 c d1_21 0
xm1_21 d1_21 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_22 c d1_22 0
xm1_22 d1_22 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_23 c d1_23 0
xm1_23 d1_23 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_24 c d1_24 0
xm1_24 d1_24 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_25 c d1_25 0
xm1_25 d1_25 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_26 c d1_26 0
xm1_26 d1_26 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_27 c d1_27 0
xm1_27 d1_27 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_28 c d1_28 0
xm1_28 d1_28 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_29 c d1_29 0
xm1_29 d1_29 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_30 c d1_30 0
xm1_30 d1_30 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_31 c d1_31 0
xm1_31 d1_31 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_32 c d1_32 0
xm1_32 d1_32 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_33 c d1_33 0
xm1_33 d1_33 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_34 c d1_34 0
xm1_34 d1_34 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_35 c d1_35 0
xm1_35 d1_35 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_36 c d1_36 0
xm1_36 d1_36 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_37 c d1_37 0
xm1_37 d1_37 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_38 c d1_38 0
xm1_38 d1_38 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_39 c d1_39 0
xm1_39 d1_39 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_40 c d1_40 0
xm1_40 d1_40 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_41 c d1_41 0
xm1_41 d1_41 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_42 c d1_42 0
xm1_42 d1_42 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_43 c d1_43 0
xm1_43 d1_43 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_44 c d1_44 0
xm1_44 d1_44 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_45 c d1_45 0
xm1_45 d1_45 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_46 c d1_46 0
xm1_46 d1_46 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_47 c d1_47 0
xm1_47 d1_47 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_48 c d1_48 0
xm1_48 d1_48 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_49 c d1_49 0
xm1_49 d1_49 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_50 c d1_50 0
xm1_50 d1_50 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_51 c d1_51 0
xm1_51 d1_51 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_52 c d1_52 0
xm1_52 d1_52 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_53 c d1_53 0
xm1_53 d1_53 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_54 c d1_54 0
xm1_54 d1_54 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_55 c d1_55 0
xm1_55 d1_55 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_56 c d1_56 0
xm1_56 d1_56 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_57 c d1_57 0
xm1_57 d1_57 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_58 c d1_58 0
xm1_58 d1_58 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_59 c d1_59 0
xm1_59 d1_59 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_60 c d1_60 0
xm1_60 d1_60 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_61 c d1_61 0
xm1_61 d1_61 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_62 c d1_62 0
xm1_62 d1_62 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_63 c d1_63 0
xm1_63 d1_63 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_64 c d1_64 0
xm1_64 d1_64 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_65 c d1_65 0
xm1_65 d1_65 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_66 c d1_66 0
xm1_66 d1_66 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_67 c d1_67 0
xm1_67 d1_67 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_68 c d1_68 0
xm1_68 d1_68 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_69 c d1_69 0
xm1_69 d1_69 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_70 c d1_70 0
xm1_70 d1_70 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_71 c d1_71 0
xm1_71 d1_71 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_72 c d1_72 0
xm1_72 d1_72 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_73 c d1_73 0
xm1_73 d1_73 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_74 c d1_74 0
xm1_74 d1_74 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_75 c d1_75 0
xm1_75 d1_75 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_76 c d1_76 0
xm1_76 d1_76 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_77 c d1_77 0
xm1_77 d1_77 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_78 c d1_78 0
xm1_78 d1_78 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_79 c d1_79 0
xm1_79 d1_79 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_80 c d1_80 0
xm1_80 d1_80 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_81 c d1_81 0
xm1_81 d1_81 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_82 c d1_82 0
xm1_82 d1_82 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_83 c d1_83 0
xm1_83 d1_83 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_84 c d1_84 0
xm1_84 d1_84 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_85 c d1_85 0
xm1_85 d1_85 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_86 c d1_86 0
xm1_86 d1_86 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_87 c d1_87 0
xm1_87 d1_87 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_88 c d1_88 0
xm1_88 d1_88 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_89 c d1_89 0
xm1_89 d1_89 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_90 c d1_90 0
xm1_90 d1_90 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_91 c d1_91 0
xm1_91 d1_91 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_92 c d1_92 0
xm1_92 d1_92 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_93 c d1_93 0
xm1_93 d1_93 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_94 c d1_94 0
xm1_94 d1_94 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_95 c d1_95 0
xm1_95 d1_95 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_96 c d1_96 0
xm1_96 d1_96 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_97 c d1_97 0
xm1_97 d1_97 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_98 c d1_98 0
xm1_98 d1_98 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_99 c d1_99 0
xm1_99 d1_99 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_100 c d1_100 0
xm1_100 d1_100 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_101 c d1_101 0
xm1_101 d1_101 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_102 c d1_102 0
xm1_102 d1_102 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_103 c d1_103 0
xm1_103 d1_103 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_104 c d1_104 0
xm1_104 d1_104 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_105 c d1_105 0
xm1_105 d1_105 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_106 c d1_106 0
xm1_106 d1_106 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_107 c d1_107 0
xm1_107 d1_107 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_108 c d1_108 0
xm1_108 d1_108 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_109 c d1_109 0
xm1_109 d1_109 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_110 c d1_110 0
xm1_110 d1_110 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_111 c d1_111 0
xm1_111 d1_111 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_112 c d1_112 0
xm1_112 d1_112 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_113 c d1_113 0
xm1_113 d1_113 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_114 c d1_114 0
xm1_114 d1_114 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_115 c d1_115 0
xm1_115 d1_115 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_116 c d1_116 0
xm1_116 d1_116 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_117 c d1_117 0
xm1_117 d1_117 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_118 c d1_118 0
xm1_118 d1_118 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_119 c d1_119 0
xm1_119 d1_119 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_120 c d1_120 0
xm1_120 d1_120 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_121 c d1_121 0
xm1_121 d1_121 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_122 c d1_122 0
xm1_122 d1_122 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_123 c d1_123 0
xm1_123 d1_123 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_124 c d1_124 0
xm1_124 d1_124 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_125 c d1_125 0
xm1_125 d1_125 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_126 c d1_126 0
xm1_126 d1_126 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_127 c d1_127 0
xm1_127 d1_127 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_128 c d1_128 0
xm1_128 d1_128 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_129 c d1_129 0
xm1_129 d1_129 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_130 c d1_130 0
xm1_130 d1_130 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_131 c d1_131 0
xm1_131 d1_131 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_132 c d1_132 0
xm1_132 d1_132 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_133 c d1_133 0
xm1_133 d1_133 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_134 c d1_134 0
xm1_134 d1_134 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_135 c d1_135 0
xm1_135 d1_135 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_136 c d1_136 0
xm1_136 d1_136 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_137 c d1_137 0
xm1_137 d1_137 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_138 c d1_138 0
xm1_138 d1_138 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_139 c d1_139 0
xm1_139 d1_139 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_140 c d1_140 0
xm1_140 d1_140 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_141 c d1_141 0
xm1_141 d1_141 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_142 c d1_142 0
xm1_142 d1_142 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_143 c d1_143 0
xm1_143 d1_143 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_144 c d1_144 0
xm1_144 d1_144 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_145 c d1_145 0
xm1_145 d1_145 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_146 c d1_146 0
xm1_146 d1_146 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_147 c d1_147 0
xm1_147 d1_147 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_148 c d1_148 0
xm1_148 d1_148 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_149 c d1_149 0
xm1_149 d1_149 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_150 c d1_150 0
xm1_150 d1_150 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_151 c d1_151 0
xm1_151 d1_151 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_152 c d1_152 0
xm1_152 d1_152 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_153 c d1_153 0
xm1_153 d1_153 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_154 c d1_154 0
xm1_154 d1_154 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_155 c d1_155 0
xm1_155 d1_155 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_156 c d1_156 0
xm1_156 d1_156 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_157 c d1_157 0
xm1_157 d1_157 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_158 c d1_158 0
xm1_158 d1_158 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_159 c d1_159 0
xm1_159 d1_159 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_160 c d1_160 0
xm1_160 d1_160 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_161 c d1_161 0
xm1_161 d1_161 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_162 c d1_162 0
xm1_162 d1_162 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_163 c d1_163 0
xm1_163 d1_163 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_164 c d1_164 0
xm1_164 d1_164 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_165 c d1_165 0
xm1_165 d1_165 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_166 c d1_166 0
xm1_166 d1_166 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_167 c d1_167 0
xm1_167 d1_167 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_168 c d1_168 0
xm1_168 d1_168 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_169 c d1_169 0
xm1_169 d1_169 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_170 c d1_170 0
xm1_170 d1_170 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_171 c d1_171 0
xm1_171 d1_171 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_172 c d1_172 0
xm1_172 d1_172 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_173 c d1_173 0
xm1_173 d1_173 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_174 c d1_174 0
xm1_174 d1_174 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_175 c d1_175 0
xm1_175 d1_175 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_176 c d1_176 0
xm1_176 d1_176 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_177 c d1_177 0
xm1_177 d1_177 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_178 c d1_178 0
xm1_178 d1_178 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_179 c d1_179 0
xm1_179 d1_179 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_180 c d1_180 0
xm1_180 d1_180 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_181 c d1_181 0
xm1_181 d1_181 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_182 c d1_182 0
xm1_182 d1_182 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_183 c d1_183 0
xm1_183 d1_183 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_184 c d1_184 0
xm1_184 d1_184 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_185 c d1_185 0
xm1_185 d1_185 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_186 c d1_186 0
xm1_186 d1_186 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_187 c d1_187 0
xm1_187 d1_187 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_188 c d1_188 0
xm1_188 d1_188 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_189 c d1_189 0
xm1_189 d1_189 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_190 c d1_190 0
xm1_190 d1_190 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_191 c d1_191 0
xm1_191 d1_191 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_192 c d1_192 0
xm1_192 d1_192 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_193 c d1_193 0
xm1_193 d1_193 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_194 c d1_194 0
xm1_194 d1_194 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_195 c d1_195 0
xm1_195 d1_195 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_196 c d1_196 0
xm1_196 d1_196 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_197 c d1_197 0
xm1_197 d1_197 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_198 c d1_198 0
xm1_198 d1_198 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v1_199 c d1_199 0
xm1_199 d1_199 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=1.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_0 c d2_0 0
xm2_0 d2_0 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_1 c d2_1 0
xm2_1 d2_1 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_2 c d2_2 0
xm2_2 d2_2 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_3 c d2_3 0
xm2_3 d2_3 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_4 c d2_4 0
xm2_4 d2_4 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_5 c d2_5 0
xm2_5 d2_5 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_6 c d2_6 0
xm2_6 d2_6 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_7 c d2_7 0
xm2_7 d2_7 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_8 c d2_8 0
xm2_8 d2_8 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_9 c d2_9 0
xm2_9 d2_9 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_10 c d2_10 0
xm2_10 d2_10 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_11 c d2_11 0
xm2_11 d2_11 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_12 c d2_12 0
xm2_12 d2_12 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_13 c d2_13 0
xm2_13 d2_13 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_14 c d2_14 0
xm2_14 d2_14 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_15 c d2_15 0
xm2_15 d2_15 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_16 c d2_16 0
xm2_16 d2_16 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_17 c d2_17 0
xm2_17 d2_17 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_18 c d2_18 0
xm2_18 d2_18 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_19 c d2_19 0
xm2_19 d2_19 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_20 c d2_20 0
xm2_20 d2_20 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_21 c d2_21 0
xm2_21 d2_21 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_22 c d2_22 0
xm2_22 d2_22 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_23 c d2_23 0
xm2_23 d2_23 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_24 c d2_24 0
xm2_24 d2_24 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_25 c d2_25 0
xm2_25 d2_25 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_26 c d2_26 0
xm2_26 d2_26 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_27 c d2_27 0
xm2_27 d2_27 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_28 c d2_28 0
xm2_28 d2_28 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_29 c d2_29 0
xm2_29 d2_29 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_30 c d2_30 0
xm2_30 d2_30 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_31 c d2_31 0
xm2_31 d2_31 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_32 c d2_32 0
xm2_32 d2_32 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_33 c d2_33 0
xm2_33 d2_33 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_34 c d2_34 0
xm2_34 d2_34 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_35 c d2_35 0
xm2_35 d2_35 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_36 c d2_36 0
xm2_36 d2_36 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_37 c d2_37 0
xm2_37 d2_37 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_38 c d2_38 0
xm2_38 d2_38 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_39 c d2_39 0
xm2_39 d2_39 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_40 c d2_40 0
xm2_40 d2_40 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_41 c d2_41 0
xm2_41 d2_41 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_42 c d2_42 0
xm2_42 d2_42 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_43 c d2_43 0
xm2_43 d2_43 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_44 c d2_44 0
xm2_44 d2_44 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_45 c d2_45 0
xm2_45 d2_45 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_46 c d2_46 0
xm2_46 d2_46 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_47 c d2_47 0
xm2_47 d2_47 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_48 c d2_48 0
xm2_48 d2_48 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_49 c d2_49 0
xm2_49 d2_49 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_50 c d2_50 0
xm2_50 d2_50 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_51 c d2_51 0
xm2_51 d2_51 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_52 c d2_52 0
xm2_52 d2_52 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_53 c d2_53 0
xm2_53 d2_53 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_54 c d2_54 0
xm2_54 d2_54 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_55 c d2_55 0
xm2_55 d2_55 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_56 c d2_56 0
xm2_56 d2_56 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_57 c d2_57 0
xm2_57 d2_57 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_58 c d2_58 0
xm2_58 d2_58 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_59 c d2_59 0
xm2_59 d2_59 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_60 c d2_60 0
xm2_60 d2_60 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_61 c d2_61 0
xm2_61 d2_61 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_62 c d2_62 0
xm2_62 d2_62 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_63 c d2_63 0
xm2_63 d2_63 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_64 c d2_64 0
xm2_64 d2_64 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_65 c d2_65 0
xm2_65 d2_65 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_66 c d2_66 0
xm2_66 d2_66 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_67 c d2_67 0
xm2_67 d2_67 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_68 c d2_68 0
xm2_68 d2_68 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_69 c d2_69 0
xm2_69 d2_69 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_70 c d2_70 0
xm2_70 d2_70 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_71 c d2_71 0
xm2_71 d2_71 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_72 c d2_72 0
xm2_72 d2_72 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_73 c d2_73 0
xm2_73 d2_73 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_74 c d2_74 0
xm2_74 d2_74 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_75 c d2_75 0
xm2_75 d2_75 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_76 c d2_76 0
xm2_76 d2_76 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_77 c d2_77 0
xm2_77 d2_77 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_78 c d2_78 0
xm2_78 d2_78 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_79 c d2_79 0
xm2_79 d2_79 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_80 c d2_80 0
xm2_80 d2_80 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_81 c d2_81 0
xm2_81 d2_81 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_82 c d2_82 0
xm2_82 d2_82 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_83 c d2_83 0
xm2_83 d2_83 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_84 c d2_84 0
xm2_84 d2_84 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_85 c d2_85 0
xm2_85 d2_85 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_86 c d2_86 0
xm2_86 d2_86 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_87 c d2_87 0
xm2_87 d2_87 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_88 c d2_88 0
xm2_88 d2_88 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_89 c d2_89 0
xm2_89 d2_89 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_90 c d2_90 0
xm2_90 d2_90 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_91 c d2_91 0
xm2_91 d2_91 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_92 c d2_92 0
xm2_92 d2_92 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_93 c d2_93 0
xm2_93 d2_93 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_94 c d2_94 0
xm2_94 d2_94 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_95 c d2_95 0
xm2_95 d2_95 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_96 c d2_96 0
xm2_96 d2_96 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_97 c d2_97 0
xm2_97 d2_97 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_98 c d2_98 0
xm2_98 d2_98 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_99 c d2_99 0
xm2_99 d2_99 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_100 c d2_100 0
xm2_100 d2_100 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_101 c d2_101 0
xm2_101 d2_101 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_102 c d2_102 0
xm2_102 d2_102 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_103 c d2_103 0
xm2_103 d2_103 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_104 c d2_104 0
xm2_104 d2_104 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_105 c d2_105 0
xm2_105 d2_105 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_106 c d2_106 0
xm2_106 d2_106 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_107 c d2_107 0
xm2_107 d2_107 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_108 c d2_108 0
xm2_108 d2_108 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_109 c d2_109 0
xm2_109 d2_109 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_110 c d2_110 0
xm2_110 d2_110 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_111 c d2_111 0
xm2_111 d2_111 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_112 c d2_112 0
xm2_112 d2_112 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_113 c d2_113 0
xm2_113 d2_113 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_114 c d2_114 0
xm2_114 d2_114 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_115 c d2_115 0
xm2_115 d2_115 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_116 c d2_116 0
xm2_116 d2_116 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_117 c d2_117 0
xm2_117 d2_117 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_118 c d2_118 0
xm2_118 d2_118 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_119 c d2_119 0
xm2_119 d2_119 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_120 c d2_120 0
xm2_120 d2_120 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_121 c d2_121 0
xm2_121 d2_121 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_122 c d2_122 0
xm2_122 d2_122 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_123 c d2_123 0
xm2_123 d2_123 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_124 c d2_124 0
xm2_124 d2_124 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_125 c d2_125 0
xm2_125 d2_125 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_126 c d2_126 0
xm2_126 d2_126 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_127 c d2_127 0
xm2_127 d2_127 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_128 c d2_128 0
xm2_128 d2_128 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_129 c d2_129 0
xm2_129 d2_129 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_130 c d2_130 0
xm2_130 d2_130 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_131 c d2_131 0
xm2_131 d2_131 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_132 c d2_132 0
xm2_132 d2_132 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_133 c d2_133 0
xm2_133 d2_133 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_134 c d2_134 0
xm2_134 d2_134 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_135 c d2_135 0
xm2_135 d2_135 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_136 c d2_136 0
xm2_136 d2_136 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_137 c d2_137 0
xm2_137 d2_137 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_138 c d2_138 0
xm2_138 d2_138 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_139 c d2_139 0
xm2_139 d2_139 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_140 c d2_140 0
xm2_140 d2_140 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_141 c d2_141 0
xm2_141 d2_141 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_142 c d2_142 0
xm2_142 d2_142 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_143 c d2_143 0
xm2_143 d2_143 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_144 c d2_144 0
xm2_144 d2_144 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_145 c d2_145 0
xm2_145 d2_145 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_146 c d2_146 0
xm2_146 d2_146 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_147 c d2_147 0
xm2_147 d2_147 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_148 c d2_148 0
xm2_148 d2_148 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_149 c d2_149 0
xm2_149 d2_149 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_150 c d2_150 0
xm2_150 d2_150 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_151 c d2_151 0
xm2_151 d2_151 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_152 c d2_152 0
xm2_152 d2_152 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_153 c d2_153 0
xm2_153 d2_153 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_154 c d2_154 0
xm2_154 d2_154 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_155 c d2_155 0
xm2_155 d2_155 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_156 c d2_156 0
xm2_156 d2_156 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_157 c d2_157 0
xm2_157 d2_157 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_158 c d2_158 0
xm2_158 d2_158 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_159 c d2_159 0
xm2_159 d2_159 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_160 c d2_160 0
xm2_160 d2_160 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_161 c d2_161 0
xm2_161 d2_161 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_162 c d2_162 0
xm2_162 d2_162 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_163 c d2_163 0
xm2_163 d2_163 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_164 c d2_164 0
xm2_164 d2_164 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_165 c d2_165 0
xm2_165 d2_165 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_166 c d2_166 0
xm2_166 d2_166 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_167 c d2_167 0
xm2_167 d2_167 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_168 c d2_168 0
xm2_168 d2_168 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_169 c d2_169 0
xm2_169 d2_169 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_170 c d2_170 0
xm2_170 d2_170 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_171 c d2_171 0
xm2_171 d2_171 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_172 c d2_172 0
xm2_172 d2_172 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_173 c d2_173 0
xm2_173 d2_173 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_174 c d2_174 0
xm2_174 d2_174 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_175 c d2_175 0
xm2_175 d2_175 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_176 c d2_176 0
xm2_176 d2_176 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_177 c d2_177 0
xm2_177 d2_177 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_178 c d2_178 0
xm2_178 d2_178 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_179 c d2_179 0
xm2_179 d2_179 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_180 c d2_180 0
xm2_180 d2_180 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_181 c d2_181 0
xm2_181 d2_181 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_182 c d2_182 0
xm2_182 d2_182 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_183 c d2_183 0
xm2_183 d2_183 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_184 c d2_184 0
xm2_184 d2_184 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_185 c d2_185 0
xm2_185 d2_185 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_186 c d2_186 0
xm2_186 d2_186 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_187 c d2_187 0
xm2_187 d2_187 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_188 c d2_188 0
xm2_188 d2_188 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_189 c d2_189 0
xm2_189 d2_189 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_190 c d2_190 0
xm2_190 d2_190 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_191 c d2_191 0
xm2_191 d2_191 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_192 c d2_192 0
xm2_192 d2_192 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_193 c d2_193 0
xm2_193 d2_193 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_194 c d2_194 0
xm2_194 d2_194 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_195 c d2_195 0
xm2_195 d2_195 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_196 c d2_196 0
xm2_196 d2_196 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_197 c d2_197 0
xm2_197 d2_197 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_198 c d2_198 0
xm2_198 d2_198 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v2_199 c d2_199 0
xm2_199 d2_199 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=2.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_0 c d3_0 0
xm3_0 d3_0 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_1 c d3_1 0
xm3_1 d3_1 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_2 c d3_2 0
xm3_2 d3_2 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_3 c d3_3 0
xm3_3 d3_3 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_4 c d3_4 0
xm3_4 d3_4 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_5 c d3_5 0
xm3_5 d3_5 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_6 c d3_6 0
xm3_6 d3_6 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_7 c d3_7 0
xm3_7 d3_7 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_8 c d3_8 0
xm3_8 d3_8 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_9 c d3_9 0
xm3_9 d3_9 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_10 c d3_10 0
xm3_10 d3_10 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_11 c d3_11 0
xm3_11 d3_11 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_12 c d3_12 0
xm3_12 d3_12 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_13 c d3_13 0
xm3_13 d3_13 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_14 c d3_14 0
xm3_14 d3_14 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_15 c d3_15 0
xm3_15 d3_15 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_16 c d3_16 0
xm3_16 d3_16 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_17 c d3_17 0
xm3_17 d3_17 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_18 c d3_18 0
xm3_18 d3_18 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_19 c d3_19 0
xm3_19 d3_19 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_20 c d3_20 0
xm3_20 d3_20 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_21 c d3_21 0
xm3_21 d3_21 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_22 c d3_22 0
xm3_22 d3_22 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_23 c d3_23 0
xm3_23 d3_23 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_24 c d3_24 0
xm3_24 d3_24 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_25 c d3_25 0
xm3_25 d3_25 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_26 c d3_26 0
xm3_26 d3_26 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_27 c d3_27 0
xm3_27 d3_27 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_28 c d3_28 0
xm3_28 d3_28 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_29 c d3_29 0
xm3_29 d3_29 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_30 c d3_30 0
xm3_30 d3_30 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_31 c d3_31 0
xm3_31 d3_31 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_32 c d3_32 0
xm3_32 d3_32 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_33 c d3_33 0
xm3_33 d3_33 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_34 c d3_34 0
xm3_34 d3_34 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_35 c d3_35 0
xm3_35 d3_35 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_36 c d3_36 0
xm3_36 d3_36 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_37 c d3_37 0
xm3_37 d3_37 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_38 c d3_38 0
xm3_38 d3_38 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_39 c d3_39 0
xm3_39 d3_39 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_40 c d3_40 0
xm3_40 d3_40 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_41 c d3_41 0
xm3_41 d3_41 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_42 c d3_42 0
xm3_42 d3_42 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_43 c d3_43 0
xm3_43 d3_43 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_44 c d3_44 0
xm3_44 d3_44 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_45 c d3_45 0
xm3_45 d3_45 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_46 c d3_46 0
xm3_46 d3_46 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_47 c d3_47 0
xm3_47 d3_47 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_48 c d3_48 0
xm3_48 d3_48 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_49 c d3_49 0
xm3_49 d3_49 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_50 c d3_50 0
xm3_50 d3_50 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_51 c d3_51 0
xm3_51 d3_51 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_52 c d3_52 0
xm3_52 d3_52 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_53 c d3_53 0
xm3_53 d3_53 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_54 c d3_54 0
xm3_54 d3_54 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_55 c d3_55 0
xm3_55 d3_55 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_56 c d3_56 0
xm3_56 d3_56 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_57 c d3_57 0
xm3_57 d3_57 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_58 c d3_58 0
xm3_58 d3_58 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_59 c d3_59 0
xm3_59 d3_59 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_60 c d3_60 0
xm3_60 d3_60 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_61 c d3_61 0
xm3_61 d3_61 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_62 c d3_62 0
xm3_62 d3_62 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_63 c d3_63 0
xm3_63 d3_63 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_64 c d3_64 0
xm3_64 d3_64 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_65 c d3_65 0
xm3_65 d3_65 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_66 c d3_66 0
xm3_66 d3_66 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_67 c d3_67 0
xm3_67 d3_67 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_68 c d3_68 0
xm3_68 d3_68 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_69 c d3_69 0
xm3_69 d3_69 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_70 c d3_70 0
xm3_70 d3_70 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_71 c d3_71 0
xm3_71 d3_71 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_72 c d3_72 0
xm3_72 d3_72 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_73 c d3_73 0
xm3_73 d3_73 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_74 c d3_74 0
xm3_74 d3_74 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_75 c d3_75 0
xm3_75 d3_75 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_76 c d3_76 0
xm3_76 d3_76 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_77 c d3_77 0
xm3_77 d3_77 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_78 c d3_78 0
xm3_78 d3_78 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_79 c d3_79 0
xm3_79 d3_79 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_80 c d3_80 0
xm3_80 d3_80 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_81 c d3_81 0
xm3_81 d3_81 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_82 c d3_82 0
xm3_82 d3_82 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_83 c d3_83 0
xm3_83 d3_83 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_84 c d3_84 0
xm3_84 d3_84 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_85 c d3_85 0
xm3_85 d3_85 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_86 c d3_86 0
xm3_86 d3_86 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_87 c d3_87 0
xm3_87 d3_87 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_88 c d3_88 0
xm3_88 d3_88 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_89 c d3_89 0
xm3_89 d3_89 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_90 c d3_90 0
xm3_90 d3_90 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_91 c d3_91 0
xm3_91 d3_91 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_92 c d3_92 0
xm3_92 d3_92 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_93 c d3_93 0
xm3_93 d3_93 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_94 c d3_94 0
xm3_94 d3_94 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_95 c d3_95 0
xm3_95 d3_95 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_96 c d3_96 0
xm3_96 d3_96 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_97 c d3_97 0
xm3_97 d3_97 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_98 c d3_98 0
xm3_98 d3_98 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_99 c d3_99 0
xm3_99 d3_99 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_100 c d3_100 0
xm3_100 d3_100 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_101 c d3_101 0
xm3_101 d3_101 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_102 c d3_102 0
xm3_102 d3_102 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_103 c d3_103 0
xm3_103 d3_103 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_104 c d3_104 0
xm3_104 d3_104 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_105 c d3_105 0
xm3_105 d3_105 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_106 c d3_106 0
xm3_106 d3_106 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_107 c d3_107 0
xm3_107 d3_107 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_108 c d3_108 0
xm3_108 d3_108 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_109 c d3_109 0
xm3_109 d3_109 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_110 c d3_110 0
xm3_110 d3_110 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_111 c d3_111 0
xm3_111 d3_111 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_112 c d3_112 0
xm3_112 d3_112 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_113 c d3_113 0
xm3_113 d3_113 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_114 c d3_114 0
xm3_114 d3_114 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_115 c d3_115 0
xm3_115 d3_115 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_116 c d3_116 0
xm3_116 d3_116 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_117 c d3_117 0
xm3_117 d3_117 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_118 c d3_118 0
xm3_118 d3_118 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_119 c d3_119 0
xm3_119 d3_119 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_120 c d3_120 0
xm3_120 d3_120 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_121 c d3_121 0
xm3_121 d3_121 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_122 c d3_122 0
xm3_122 d3_122 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_123 c d3_123 0
xm3_123 d3_123 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_124 c d3_124 0
xm3_124 d3_124 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_125 c d3_125 0
xm3_125 d3_125 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_126 c d3_126 0
xm3_126 d3_126 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_127 c d3_127 0
xm3_127 d3_127 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_128 c d3_128 0
xm3_128 d3_128 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_129 c d3_129 0
xm3_129 d3_129 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_130 c d3_130 0
xm3_130 d3_130 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_131 c d3_131 0
xm3_131 d3_131 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_132 c d3_132 0
xm3_132 d3_132 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_133 c d3_133 0
xm3_133 d3_133 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_134 c d3_134 0
xm3_134 d3_134 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_135 c d3_135 0
xm3_135 d3_135 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_136 c d3_136 0
xm3_136 d3_136 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_137 c d3_137 0
xm3_137 d3_137 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_138 c d3_138 0
xm3_138 d3_138 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_139 c d3_139 0
xm3_139 d3_139 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_140 c d3_140 0
xm3_140 d3_140 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_141 c d3_141 0
xm3_141 d3_141 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_142 c d3_142 0
xm3_142 d3_142 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_143 c d3_143 0
xm3_143 d3_143 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_144 c d3_144 0
xm3_144 d3_144 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_145 c d3_145 0
xm3_145 d3_145 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_146 c d3_146 0
xm3_146 d3_146 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_147 c d3_147 0
xm3_147 d3_147 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_148 c d3_148 0
xm3_148 d3_148 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_149 c d3_149 0
xm3_149 d3_149 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_150 c d3_150 0
xm3_150 d3_150 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_151 c d3_151 0
xm3_151 d3_151 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_152 c d3_152 0
xm3_152 d3_152 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_153 c d3_153 0
xm3_153 d3_153 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_154 c d3_154 0
xm3_154 d3_154 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_155 c d3_155 0
xm3_155 d3_155 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_156 c d3_156 0
xm3_156 d3_156 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_157 c d3_157 0
xm3_157 d3_157 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_158 c d3_158 0
xm3_158 d3_158 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_159 c d3_159 0
xm3_159 d3_159 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_160 c d3_160 0
xm3_160 d3_160 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_161 c d3_161 0
xm3_161 d3_161 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_162 c d3_162 0
xm3_162 d3_162 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_163 c d3_163 0
xm3_163 d3_163 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_164 c d3_164 0
xm3_164 d3_164 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_165 c d3_165 0
xm3_165 d3_165 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_166 c d3_166 0
xm3_166 d3_166 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_167 c d3_167 0
xm3_167 d3_167 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_168 c d3_168 0
xm3_168 d3_168 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_169 c d3_169 0
xm3_169 d3_169 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_170 c d3_170 0
xm3_170 d3_170 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_171 c d3_171 0
xm3_171 d3_171 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_172 c d3_172 0
xm3_172 d3_172 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_173 c d3_173 0
xm3_173 d3_173 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_174 c d3_174 0
xm3_174 d3_174 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_175 c d3_175 0
xm3_175 d3_175 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_176 c d3_176 0
xm3_176 d3_176 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_177 c d3_177 0
xm3_177 d3_177 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_178 c d3_178 0
xm3_178 d3_178 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_179 c d3_179 0
xm3_179 d3_179 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_180 c d3_180 0
xm3_180 d3_180 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_181 c d3_181 0
xm3_181 d3_181 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_182 c d3_182 0
xm3_182 d3_182 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_183 c d3_183 0
xm3_183 d3_183 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_184 c d3_184 0
xm3_184 d3_184 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_185 c d3_185 0
xm3_185 d3_185 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_186 c d3_186 0
xm3_186 d3_186 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_187 c d3_187 0
xm3_187 d3_187 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_188 c d3_188 0
xm3_188 d3_188 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_189 c d3_189 0
xm3_189 d3_189 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_190 c d3_190 0
xm3_190 d3_190 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_191 c d3_191 0
xm3_191 d3_191 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_192 c d3_192 0
xm3_192 d3_192 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_193 c d3_193 0
xm3_193 d3_193 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_194 c d3_194 0
xm3_194 d3_194 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_195 c d3_195 0
xm3_195 d3_195 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_196 c d3_196 0
xm3_196 d3_196 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_197 c d3_197 0
xm3_197 d3_197 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_198 c d3_198 0
xm3_198 d3_198 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v3_199 c d3_199 0
xm3_199 d3_199 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=4.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_0 c d4_0 0
xm4_0 d4_0 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_1 c d4_1 0
xm4_1 d4_1 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_2 c d4_2 0
xm4_2 d4_2 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_3 c d4_3 0
xm4_3 d4_3 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_4 c d4_4 0
xm4_4 d4_4 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_5 c d4_5 0
xm4_5 d4_5 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_6 c d4_6 0
xm4_6 d4_6 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_7 c d4_7 0
xm4_7 d4_7 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_8 c d4_8 0
xm4_8 d4_8 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_9 c d4_9 0
xm4_9 d4_9 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_10 c d4_10 0
xm4_10 d4_10 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_11 c d4_11 0
xm4_11 d4_11 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_12 c d4_12 0
xm4_12 d4_12 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_13 c d4_13 0
xm4_13 d4_13 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_14 c d4_14 0
xm4_14 d4_14 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_15 c d4_15 0
xm4_15 d4_15 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_16 c d4_16 0
xm4_16 d4_16 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_17 c d4_17 0
xm4_17 d4_17 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_18 c d4_18 0
xm4_18 d4_18 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_19 c d4_19 0
xm4_19 d4_19 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_20 c d4_20 0
xm4_20 d4_20 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_21 c d4_21 0
xm4_21 d4_21 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_22 c d4_22 0
xm4_22 d4_22 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_23 c d4_23 0
xm4_23 d4_23 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_24 c d4_24 0
xm4_24 d4_24 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_25 c d4_25 0
xm4_25 d4_25 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_26 c d4_26 0
xm4_26 d4_26 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_27 c d4_27 0
xm4_27 d4_27 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_28 c d4_28 0
xm4_28 d4_28 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_29 c d4_29 0
xm4_29 d4_29 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_30 c d4_30 0
xm4_30 d4_30 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_31 c d4_31 0
xm4_31 d4_31 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_32 c d4_32 0
xm4_32 d4_32 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_33 c d4_33 0
xm4_33 d4_33 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_34 c d4_34 0
xm4_34 d4_34 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_35 c d4_35 0
xm4_35 d4_35 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_36 c d4_36 0
xm4_36 d4_36 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_37 c d4_37 0
xm4_37 d4_37 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_38 c d4_38 0
xm4_38 d4_38 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_39 c d4_39 0
xm4_39 d4_39 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_40 c d4_40 0
xm4_40 d4_40 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_41 c d4_41 0
xm4_41 d4_41 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_42 c d4_42 0
xm4_42 d4_42 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_43 c d4_43 0
xm4_43 d4_43 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_44 c d4_44 0
xm4_44 d4_44 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_45 c d4_45 0
xm4_45 d4_45 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_46 c d4_46 0
xm4_46 d4_46 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_47 c d4_47 0
xm4_47 d4_47 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_48 c d4_48 0
xm4_48 d4_48 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_49 c d4_49 0
xm4_49 d4_49 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_50 c d4_50 0
xm4_50 d4_50 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_51 c d4_51 0
xm4_51 d4_51 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_52 c d4_52 0
xm4_52 d4_52 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_53 c d4_53 0
xm4_53 d4_53 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_54 c d4_54 0
xm4_54 d4_54 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_55 c d4_55 0
xm4_55 d4_55 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_56 c d4_56 0
xm4_56 d4_56 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_57 c d4_57 0
xm4_57 d4_57 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_58 c d4_58 0
xm4_58 d4_58 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_59 c d4_59 0
xm4_59 d4_59 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_60 c d4_60 0
xm4_60 d4_60 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_61 c d4_61 0
xm4_61 d4_61 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_62 c d4_62 0
xm4_62 d4_62 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_63 c d4_63 0
xm4_63 d4_63 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_64 c d4_64 0
xm4_64 d4_64 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_65 c d4_65 0
xm4_65 d4_65 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_66 c d4_66 0
xm4_66 d4_66 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_67 c d4_67 0
xm4_67 d4_67 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_68 c d4_68 0
xm4_68 d4_68 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_69 c d4_69 0
xm4_69 d4_69 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_70 c d4_70 0
xm4_70 d4_70 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_71 c d4_71 0
xm4_71 d4_71 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_72 c d4_72 0
xm4_72 d4_72 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_73 c d4_73 0
xm4_73 d4_73 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_74 c d4_74 0
xm4_74 d4_74 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_75 c d4_75 0
xm4_75 d4_75 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_76 c d4_76 0
xm4_76 d4_76 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_77 c d4_77 0
xm4_77 d4_77 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_78 c d4_78 0
xm4_78 d4_78 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_79 c d4_79 0
xm4_79 d4_79 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_80 c d4_80 0
xm4_80 d4_80 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_81 c d4_81 0
xm4_81 d4_81 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_82 c d4_82 0
xm4_82 d4_82 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_83 c d4_83 0
xm4_83 d4_83 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_84 c d4_84 0
xm4_84 d4_84 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_85 c d4_85 0
xm4_85 d4_85 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_86 c d4_86 0
xm4_86 d4_86 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_87 c d4_87 0
xm4_87 d4_87 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_88 c d4_88 0
xm4_88 d4_88 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_89 c d4_89 0
xm4_89 d4_89 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_90 c d4_90 0
xm4_90 d4_90 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_91 c d4_91 0
xm4_91 d4_91 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_92 c d4_92 0
xm4_92 d4_92 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_93 c d4_93 0
xm4_93 d4_93 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_94 c d4_94 0
xm4_94 d4_94 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_95 c d4_95 0
xm4_95 d4_95 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_96 c d4_96 0
xm4_96 d4_96 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_97 c d4_97 0
xm4_97 d4_97 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_98 c d4_98 0
xm4_98 d4_98 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_99 c d4_99 0
xm4_99 d4_99 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_100 c d4_100 0
xm4_100 d4_100 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_101 c d4_101 0
xm4_101 d4_101 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_102 c d4_102 0
xm4_102 d4_102 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_103 c d4_103 0
xm4_103 d4_103 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_104 c d4_104 0
xm4_104 d4_104 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_105 c d4_105 0
xm4_105 d4_105 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_106 c d4_106 0
xm4_106 d4_106 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_107 c d4_107 0
xm4_107 d4_107 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_108 c d4_108 0
xm4_108 d4_108 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_109 c d4_109 0
xm4_109 d4_109 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_110 c d4_110 0
xm4_110 d4_110 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_111 c d4_111 0
xm4_111 d4_111 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_112 c d4_112 0
xm4_112 d4_112 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_113 c d4_113 0
xm4_113 d4_113 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_114 c d4_114 0
xm4_114 d4_114 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_115 c d4_115 0
xm4_115 d4_115 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_116 c d4_116 0
xm4_116 d4_116 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_117 c d4_117 0
xm4_117 d4_117 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_118 c d4_118 0
xm4_118 d4_118 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_119 c d4_119 0
xm4_119 d4_119 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_120 c d4_120 0
xm4_120 d4_120 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_121 c d4_121 0
xm4_121 d4_121 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_122 c d4_122 0
xm4_122 d4_122 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_123 c d4_123 0
xm4_123 d4_123 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_124 c d4_124 0
xm4_124 d4_124 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_125 c d4_125 0
xm4_125 d4_125 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_126 c d4_126 0
xm4_126 d4_126 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_127 c d4_127 0
xm4_127 d4_127 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_128 c d4_128 0
xm4_128 d4_128 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_129 c d4_129 0
xm4_129 d4_129 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_130 c d4_130 0
xm4_130 d4_130 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_131 c d4_131 0
xm4_131 d4_131 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_132 c d4_132 0
xm4_132 d4_132 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_133 c d4_133 0
xm4_133 d4_133 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_134 c d4_134 0
xm4_134 d4_134 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_135 c d4_135 0
xm4_135 d4_135 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_136 c d4_136 0
xm4_136 d4_136 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_137 c d4_137 0
xm4_137 d4_137 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_138 c d4_138 0
xm4_138 d4_138 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_139 c d4_139 0
xm4_139 d4_139 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_140 c d4_140 0
xm4_140 d4_140 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_141 c d4_141 0
xm4_141 d4_141 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_142 c d4_142 0
xm4_142 d4_142 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_143 c d4_143 0
xm4_143 d4_143 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_144 c d4_144 0
xm4_144 d4_144 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_145 c d4_145 0
xm4_145 d4_145 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_146 c d4_146 0
xm4_146 d4_146 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_147 c d4_147 0
xm4_147 d4_147 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_148 c d4_148 0
xm4_148 d4_148 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_149 c d4_149 0
xm4_149 d4_149 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_150 c d4_150 0
xm4_150 d4_150 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_151 c d4_151 0
xm4_151 d4_151 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_152 c d4_152 0
xm4_152 d4_152 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_153 c d4_153 0
xm4_153 d4_153 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_154 c d4_154 0
xm4_154 d4_154 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_155 c d4_155 0
xm4_155 d4_155 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_156 c d4_156 0
xm4_156 d4_156 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_157 c d4_157 0
xm4_157 d4_157 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_158 c d4_158 0
xm4_158 d4_158 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_159 c d4_159 0
xm4_159 d4_159 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_160 c d4_160 0
xm4_160 d4_160 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_161 c d4_161 0
xm4_161 d4_161 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_162 c d4_162 0
xm4_162 d4_162 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_163 c d4_163 0
xm4_163 d4_163 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_164 c d4_164 0
xm4_164 d4_164 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_165 c d4_165 0
xm4_165 d4_165 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_166 c d4_166 0
xm4_166 d4_166 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_167 c d4_167 0
xm4_167 d4_167 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_168 c d4_168 0
xm4_168 d4_168 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_169 c d4_169 0
xm4_169 d4_169 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_170 c d4_170 0
xm4_170 d4_170 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_171 c d4_171 0
xm4_171 d4_171 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_172 c d4_172 0
xm4_172 d4_172 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_173 c d4_173 0
xm4_173 d4_173 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_174 c d4_174 0
xm4_174 d4_174 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_175 c d4_175 0
xm4_175 d4_175 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_176 c d4_176 0
xm4_176 d4_176 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_177 c d4_177 0
xm4_177 d4_177 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_178 c d4_178 0
xm4_178 d4_178 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_179 c d4_179 0
xm4_179 d4_179 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_180 c d4_180 0
xm4_180 d4_180 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_181 c d4_181 0
xm4_181 d4_181 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_182 c d4_182 0
xm4_182 d4_182 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_183 c d4_183 0
xm4_183 d4_183 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_184 c d4_184 0
xm4_184 d4_184 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_185 c d4_185 0
xm4_185 d4_185 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_186 c d4_186 0
xm4_186 d4_186 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_187 c d4_187 0
xm4_187 d4_187 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_188 c d4_188 0
xm4_188 d4_188 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_189 c d4_189 0
xm4_189 d4_189 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_190 c d4_190 0
xm4_190 d4_190 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_191 c d4_191 0
xm4_191 d4_191 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_192 c d4_192 0
xm4_192 d4_192 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_193 c d4_193 0
xm4_193 d4_193 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_194 c d4_194 0
xm4_194 d4_194 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_195 c d4_195 0
xm4_195 d4_195 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_196 c d4_196 0
xm4_196 d4_196 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_197 c d4_197 0
xm4_197 d4_197 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_198 c d4_198 0
xm4_198 d4_198 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
v4_199 c d4_199 0
xm4_199 d4_199 g r 0 sky130_fd_pr__nfet_01v8 w=0.42 l=8.0 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
.control
op
write o.raw all
.endc
.end
