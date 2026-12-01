* string_fs_125_1.62_200f
.option scale=1.0u
.param mc_mm_switch=0
.param mc_pr_switch=0
* MOSFET
.include "$PDK_ROOT/sky130A/libs.tech/ngspice/corners/fs.spice"
* Resistor/Capacitor
.include "$PDK_ROOT/sky130A/libs.tech/ngspice/r+c/res_typical__cap_typical.spice"
.include "$PDK_ROOT/sky130A/libs.tech/ngspice/r+c/res_typical__cap_typical__lin.spice"
* Special cells
.include "$PDK_ROOT/sky130A/libs.tech/ngspice/corners/fs/specialized_cells.spice"

.temp 125
vg g 0 1.62
vb b 0 pulse(0 1.62 1n 20p 20p 900n 1800n)
xhL160 L16_0 g L16_1 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlL160 L16_0 g L16_1 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhL161 L16_1 g L16_2 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlL161 L16_1 g L16_2 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhL162 L16_2 g L16_3 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlL162 L16_2 g L16_3 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhL163 L16_3 g L16_4 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlL163 L16_3 g L16_4 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhL164 L16_4 g L16_5 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlL164 L16_4 g L16_5 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhL165 L16_5 g L16_6 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlL165 L16_5 g L16_6 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhL166 L16_6 g L16_7 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlL166 L16_6 g L16_7 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhL167 L16_7 g L16_8 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlL167 L16_7 g L16_8 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhL168 L16_8 g L16_9 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlL168 L16_8 g L16_9 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhL169 L16_9 g L16_10 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlL169 L16_9 g L16_10 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhL1610 L16_10 g L16_11 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlL1610 L16_10 g L16_11 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhL1611 L16_11 g L16_12 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlL1611 L16_11 g L16_12 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhL1612 L16_12 g L16_13 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlL1612 L16_12 g L16_13 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhL1613 L16_13 g L16_14 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlL1613 L16_13 g L16_14 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhL1614 L16_14 g L16_15 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlL1614 L16_14 g L16_15 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhL1615 L16_15 g L16_16 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlL1615 L16_15 g L16_16 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xsL16 L16_16 b 0 0 sky130_fd_pr__nfet_01v8 w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
csL16 L16_0 0 2e-13 ic=0.2
.ic v(L16_0)=0.2
.ic v(L16_1)=0.2
.ic v(L16_2)=0.2
.ic v(L16_3)=0.2
.ic v(L16_4)=0.2
.ic v(L16_5)=0.2
.ic v(L16_6)=0.2
.ic v(L16_7)=0.2
.ic v(L16_8)=0.2
.ic v(L16_9)=0.2
.ic v(L16_10)=0.2
.ic v(L16_11)=0.2
.ic v(L16_12)=0.2
.ic v(L16_13)=0.2
.ic v(L16_14)=0.2
.ic v(L16_15)=0.2
.ic v(L16_16)=0.2
xhH4top0 H4top_0 g H4top_1 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4top0 H4top_0 0 H4top_1 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4top1 H4top_1 g H4top_2 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4top1 H4top_1 0 H4top_2 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4top2 H4top_2 g H4top_3 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4top2 H4top_2 0 H4top_3 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4top3 H4top_3 g H4top_4 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4top3 H4top_3 0 H4top_4 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4top4 H4top_4 g H4top_5 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4top4 H4top_4 g H4top_5 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4top5 H4top_5 g H4top_6 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4top5 H4top_5 g H4top_6 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4top6 H4top_6 g H4top_7 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4top6 H4top_6 g H4top_7 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4top7 H4top_7 g H4top_8 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4top7 H4top_7 g H4top_8 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4top8 H4top_8 g H4top_9 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4top8 H4top_8 g H4top_9 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4top9 H4top_9 g H4top_10 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4top9 H4top_9 g H4top_10 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4top10 H4top_10 g H4top_11 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4top10 H4top_10 g H4top_11 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4top11 H4top_11 g H4top_12 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4top11 H4top_11 g H4top_12 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4top12 H4top_12 g H4top_13 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4top12 H4top_12 g H4top_13 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4top13 H4top_13 g H4top_14 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4top13 H4top_13 g H4top_14 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4top14 H4top_14 g H4top_15 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4top14 H4top_14 g H4top_15 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4top15 H4top_15 g H4top_16 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4top15 H4top_15 g H4top_16 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xsH4top H4top_16 b 0 0 sky130_fd_pr__nfet_01v8 w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
csH4top H4top_0 0 2e-13 ic=0.2
.ic v(H4top_0)=0.2
.ic v(H4top_1)=0.2
.ic v(H4top_2)=0.2
.ic v(H4top_3)=0.2
.ic v(H4top_4)=0.2
.ic v(H4top_5)=0.2
.ic v(H4top_6)=0.2
.ic v(H4top_7)=0.2
.ic v(H4top_8)=0.2
.ic v(H4top_9)=0.2
.ic v(H4top_10)=0.2
.ic v(H4top_11)=0.2
.ic v(H4top_12)=0.2
.ic v(H4top_13)=0.2
.ic v(H4top_14)=0.2
.ic v(H4top_15)=0.2
.ic v(H4top_16)=0.2
xhH4bot0 H4bot_0 g H4bot_1 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4bot0 H4bot_0 g H4bot_1 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4bot1 H4bot_1 g H4bot_2 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4bot1 H4bot_1 g H4bot_2 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4bot2 H4bot_2 g H4bot_3 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4bot2 H4bot_2 g H4bot_3 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4bot3 H4bot_3 g H4bot_4 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4bot3 H4bot_3 g H4bot_4 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4bot4 H4bot_4 g H4bot_5 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4bot4 H4bot_4 g H4bot_5 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4bot5 H4bot_5 g H4bot_6 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4bot5 H4bot_5 g H4bot_6 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4bot6 H4bot_6 g H4bot_7 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4bot6 H4bot_6 g H4bot_7 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4bot7 H4bot_7 g H4bot_8 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4bot7 H4bot_7 g H4bot_8 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4bot8 H4bot_8 g H4bot_9 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4bot8 H4bot_8 g H4bot_9 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4bot9 H4bot_9 g H4bot_10 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4bot9 H4bot_9 g H4bot_10 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4bot10 H4bot_10 g H4bot_11 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4bot10 H4bot_10 g H4bot_11 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4bot11 H4bot_11 g H4bot_12 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4bot11 H4bot_11 g H4bot_12 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4bot12 H4bot_12 g H4bot_13 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4bot12 H4bot_12 0 H4bot_13 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4bot13 H4bot_13 g H4bot_14 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4bot13 H4bot_13 0 H4bot_14 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4bot14 H4bot_14 g H4bot_15 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4bot14 H4bot_14 0 H4bot_15 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4bot15 H4bot_15 g H4bot_16 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4bot15 H4bot_15 0 H4bot_16 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xsH4bot H4bot_16 b 0 0 sky130_fd_pr__nfet_01v8 w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
csH4bot H4bot_0 0 2e-13 ic=0.2
.ic v(H4bot_0)=0.2
.ic v(H4bot_1)=0.2
.ic v(H4bot_2)=0.2
.ic v(H4bot_3)=0.2
.ic v(H4bot_4)=0.2
.ic v(H4bot_5)=0.2
.ic v(H4bot_6)=0.2
.ic v(H4bot_7)=0.2
.ic v(H4bot_8)=0.2
.ic v(H4bot_9)=0.2
.ic v(H4bot_10)=0.2
.ic v(H4bot_11)=0.2
.ic v(H4bot_12)=0.2
.ic v(H4bot_13)=0.2
.ic v(H4bot_14)=0.2
.ic v(H4bot_15)=0.2
.ic v(H4bot_16)=0.2
xhH4spread0 H4spread_0 g H4spread_1 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4spread0 H4spread_0 0 H4spread_1 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4spread1 H4spread_1 g H4spread_2 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4spread1 H4spread_1 g H4spread_2 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4spread2 H4spread_2 g H4spread_3 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4spread2 H4spread_2 g H4spread_3 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4spread3 H4spread_3 g H4spread_4 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4spread3 H4spread_3 g H4spread_4 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4spread4 H4spread_4 g H4spread_5 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4spread4 H4spread_4 0 H4spread_5 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4spread5 H4spread_5 g H4spread_6 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4spread5 H4spread_5 g H4spread_6 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4spread6 H4spread_6 g H4spread_7 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4spread6 H4spread_6 g H4spread_7 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4spread7 H4spread_7 g H4spread_8 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4spread7 H4spread_7 g H4spread_8 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4spread8 H4spread_8 g H4spread_9 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4spread8 H4spread_8 0 H4spread_9 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4spread9 H4spread_9 g H4spread_10 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4spread9 H4spread_9 g H4spread_10 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4spread10 H4spread_10 g H4spread_11 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4spread10 H4spread_10 g H4spread_11 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4spread11 H4spread_11 g H4spread_12 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4spread11 H4spread_11 g H4spread_12 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4spread12 H4spread_12 g H4spread_13 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4spread12 H4spread_12 0 H4spread_13 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4spread13 H4spread_13 g H4spread_14 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4spread13 H4spread_13 g H4spread_14 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4spread14 H4spread_14 g H4spread_15 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4spread14 H4spread_14 g H4spread_15 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH4spread15 H4spread_15 g H4spread_16 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH4spread15 H4spread_15 g H4spread_16 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xsH4spread H4spread_16 b 0 0 sky130_fd_pr__nfet_01v8 w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
csH4spread H4spread_0 0 2e-13 ic=0.2
.ic v(H4spread_0)=0.2
.ic v(H4spread_1)=0.2
.ic v(H4spread_2)=0.2
.ic v(H4spread_3)=0.2
.ic v(H4spread_4)=0.2
.ic v(H4spread_5)=0.2
.ic v(H4spread_6)=0.2
.ic v(H4spread_7)=0.2
.ic v(H4spread_8)=0.2
.ic v(H4spread_9)=0.2
.ic v(H4spread_10)=0.2
.ic v(H4spread_11)=0.2
.ic v(H4spread_12)=0.2
.ic v(H4spread_13)=0.2
.ic v(H4spread_14)=0.2
.ic v(H4spread_15)=0.2
.ic v(H4spread_16)=0.2
xhH8top0 H8top_0 g H8top_1 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8top0 H8top_0 0 H8top_1 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8top1 H8top_1 g H8top_2 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8top1 H8top_1 0 H8top_2 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8top2 H8top_2 g H8top_3 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8top2 H8top_2 0 H8top_3 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8top3 H8top_3 g H8top_4 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8top3 H8top_3 0 H8top_4 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8top4 H8top_4 g H8top_5 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8top4 H8top_4 0 H8top_5 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8top5 H8top_5 g H8top_6 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8top5 H8top_5 0 H8top_6 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8top6 H8top_6 g H8top_7 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8top6 H8top_6 0 H8top_7 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8top7 H8top_7 g H8top_8 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8top7 H8top_7 0 H8top_8 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8top8 H8top_8 g H8top_9 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8top8 H8top_8 g H8top_9 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8top9 H8top_9 g H8top_10 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8top9 H8top_9 g H8top_10 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8top10 H8top_10 g H8top_11 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8top10 H8top_10 g H8top_11 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8top11 H8top_11 g H8top_12 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8top11 H8top_11 g H8top_12 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8top12 H8top_12 g H8top_13 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8top12 H8top_12 g H8top_13 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8top13 H8top_13 g H8top_14 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8top13 H8top_13 g H8top_14 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8top14 H8top_14 g H8top_15 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8top14 H8top_14 g H8top_15 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8top15 H8top_15 g H8top_16 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8top15 H8top_15 g H8top_16 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xsH8top H8top_16 b 0 0 sky130_fd_pr__nfet_01v8 w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
csH8top H8top_0 0 2e-13 ic=0.2
.ic v(H8top_0)=0.2
.ic v(H8top_1)=0.2
.ic v(H8top_2)=0.2
.ic v(H8top_3)=0.2
.ic v(H8top_4)=0.2
.ic v(H8top_5)=0.2
.ic v(H8top_6)=0.2
.ic v(H8top_7)=0.2
.ic v(H8top_8)=0.2
.ic v(H8top_9)=0.2
.ic v(H8top_10)=0.2
.ic v(H8top_11)=0.2
.ic v(H8top_12)=0.2
.ic v(H8top_13)=0.2
.ic v(H8top_14)=0.2
.ic v(H8top_15)=0.2
.ic v(H8top_16)=0.2
xhH8bot0 H8bot_0 g H8bot_1 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8bot0 H8bot_0 g H8bot_1 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8bot1 H8bot_1 g H8bot_2 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8bot1 H8bot_1 g H8bot_2 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8bot2 H8bot_2 g H8bot_3 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8bot2 H8bot_2 g H8bot_3 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8bot3 H8bot_3 g H8bot_4 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8bot3 H8bot_3 g H8bot_4 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8bot4 H8bot_4 g H8bot_5 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8bot4 H8bot_4 g H8bot_5 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8bot5 H8bot_5 g H8bot_6 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8bot5 H8bot_5 g H8bot_6 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8bot6 H8bot_6 g H8bot_7 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8bot6 H8bot_6 g H8bot_7 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8bot7 H8bot_7 g H8bot_8 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8bot7 H8bot_7 g H8bot_8 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8bot8 H8bot_8 g H8bot_9 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8bot8 H8bot_8 0 H8bot_9 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8bot9 H8bot_9 g H8bot_10 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8bot9 H8bot_9 0 H8bot_10 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8bot10 H8bot_10 g H8bot_11 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8bot10 H8bot_10 0 H8bot_11 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8bot11 H8bot_11 g H8bot_12 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8bot11 H8bot_11 0 H8bot_12 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8bot12 H8bot_12 g H8bot_13 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8bot12 H8bot_12 0 H8bot_13 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8bot13 H8bot_13 g H8bot_14 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8bot13 H8bot_13 0 H8bot_14 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8bot14 H8bot_14 g H8bot_15 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8bot14 H8bot_14 0 H8bot_15 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8bot15 H8bot_15 g H8bot_16 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8bot15 H8bot_15 0 H8bot_16 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xsH8bot H8bot_16 b 0 0 sky130_fd_pr__nfet_01v8 w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
csH8bot H8bot_0 0 2e-13 ic=0.2
.ic v(H8bot_0)=0.2
.ic v(H8bot_1)=0.2
.ic v(H8bot_2)=0.2
.ic v(H8bot_3)=0.2
.ic v(H8bot_4)=0.2
.ic v(H8bot_5)=0.2
.ic v(H8bot_6)=0.2
.ic v(H8bot_7)=0.2
.ic v(H8bot_8)=0.2
.ic v(H8bot_9)=0.2
.ic v(H8bot_10)=0.2
.ic v(H8bot_11)=0.2
.ic v(H8bot_12)=0.2
.ic v(H8bot_13)=0.2
.ic v(H8bot_14)=0.2
.ic v(H8bot_15)=0.2
.ic v(H8bot_16)=0.2
xhH8alt0 H8alt_0 g H8alt_1 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8alt0 H8alt_0 0 H8alt_1 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8alt1 H8alt_1 g H8alt_2 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8alt1 H8alt_1 g H8alt_2 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8alt2 H8alt_2 g H8alt_3 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8alt2 H8alt_2 0 H8alt_3 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8alt3 H8alt_3 g H8alt_4 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8alt3 H8alt_3 g H8alt_4 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8alt4 H8alt_4 g H8alt_5 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8alt4 H8alt_4 0 H8alt_5 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8alt5 H8alt_5 g H8alt_6 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8alt5 H8alt_5 g H8alt_6 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8alt6 H8alt_6 g H8alt_7 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8alt6 H8alt_6 0 H8alt_7 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8alt7 H8alt_7 g H8alt_8 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8alt7 H8alt_7 g H8alt_8 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8alt8 H8alt_8 g H8alt_9 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8alt8 H8alt_8 0 H8alt_9 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8alt9 H8alt_9 g H8alt_10 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8alt9 H8alt_9 g H8alt_10 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8alt10 H8alt_10 g H8alt_11 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8alt10 H8alt_10 0 H8alt_11 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8alt11 H8alt_11 g H8alt_12 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8alt11 H8alt_11 g H8alt_12 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8alt12 H8alt_12 g H8alt_13 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8alt12 H8alt_12 0 H8alt_13 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8alt13 H8alt_13 g H8alt_14 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8alt13 H8alt_13 g H8alt_14 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8alt14 H8alt_14 g H8alt_15 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8alt14 H8alt_14 0 H8alt_15 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH8alt15 H8alt_15 g H8alt_16 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH8alt15 H8alt_15 g H8alt_16 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xsH8alt H8alt_16 b 0 0 sky130_fd_pr__nfet_01v8 w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
csH8alt H8alt_0 0 2e-13 ic=0.2
.ic v(H8alt_0)=0.2
.ic v(H8alt_1)=0.2
.ic v(H8alt_2)=0.2
.ic v(H8alt_3)=0.2
.ic v(H8alt_4)=0.2
.ic v(H8alt_5)=0.2
.ic v(H8alt_6)=0.2
.ic v(H8alt_7)=0.2
.ic v(H8alt_8)=0.2
.ic v(H8alt_9)=0.2
.ic v(H8alt_10)=0.2
.ic v(H8alt_11)=0.2
.ic v(H8alt_12)=0.2
.ic v(H8alt_13)=0.2
.ic v(H8alt_14)=0.2
.ic v(H8alt_15)=0.2
.ic v(H8alt_16)=0.2
xhH160 H16_0 g H16_1 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH160 H16_0 0 H16_1 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH161 H16_1 g H16_2 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH161 H16_1 0 H16_2 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH162 H16_2 g H16_3 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH162 H16_2 0 H16_3 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH163 H16_3 g H16_4 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH163 H16_3 0 H16_4 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH164 H16_4 g H16_5 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH164 H16_4 0 H16_5 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH165 H16_5 g H16_6 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH165 H16_5 0 H16_6 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH166 H16_6 g H16_7 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH166 H16_6 0 H16_7 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH167 H16_7 g H16_8 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH167 H16_7 0 H16_8 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH168 H16_8 g H16_9 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH168 H16_8 0 H16_9 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH169 H16_9 g H16_10 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH169 H16_9 0 H16_10 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH1610 H16_10 g H16_11 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH1610 H16_10 0 H16_11 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH1611 H16_11 g H16_12 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH1611 H16_11 0 H16_12 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH1612 H16_12 g H16_13 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH1612 H16_12 0 H16_13 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH1613 H16_13 g H16_14 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH1613 H16_13 0 H16_14 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH1614 H16_14 g H16_15 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH1614 H16_14 0 H16_15 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xhH1615 H16_15 g H16_16 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.5 nf=1 ad=0.1113 as=0.1113 pd=1.370 ps=1.370
xlH1615 H16_15 0 H16_16 0 sky130_fd_pr__nfet_01v8 w=0.63 l=0.5 nf=1 ad=0.1670 as=0.1670 pd=1.790 ps=1.790
xsH16 H16_16 b 0 0 sky130_fd_pr__nfet_01v8 w=4 l=0.15 nf=1 ad=1.0600 as=1.0600 pd=8.530 ps=8.530
csH16 H16_0 0 2e-13 ic=0.2
.ic v(H16_0)=0.2
.ic v(H16_1)=0.2
.ic v(H16_2)=0.2
.ic v(H16_3)=0.2
.ic v(H16_4)=0.2
.ic v(H16_5)=0.2
.ic v(H16_6)=0.2
.ic v(H16_7)=0.2
.ic v(H16_8)=0.2
.ic v(H16_9)=0.2
.ic v(H16_10)=0.2
.ic v(H16_11)=0.2
.ic v(H16_12)=0.2
.ic v(H16_13)=0.2
.ic v(H16_14)=0.2
.ic v(H16_15)=0.2
.ic v(H16_16)=0.2
.control
tran 20p 400n 0 20p uic
write o.raw v(L16_0) v(H4top_0) v(H4bot_0) v(H4spread_0) v(H8top_0) v(H8bot_0) v(H8alt_0) v(H16_0)
.endc
.end
