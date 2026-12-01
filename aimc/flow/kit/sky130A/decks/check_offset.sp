* check: VGS pair offset, nfet 4/0.5, 20 uA, tt_mm
.option seed=404
.option scale=1.0u
.lib "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice" tt_mm
vdd vdd 0 1.8
ia0 vdd da0 20u
xa0 da0 da0 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib0 vdd db0 20u
xb0 db0 db0 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia1 vdd da1 20u
xa1 da1 da1 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib1 vdd db1 20u
xb1 db1 db1 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia2 vdd da2 20u
xa2 da2 da2 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib2 vdd db2 20u
xb2 db2 db2 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia3 vdd da3 20u
xa3 da3 da3 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib3 vdd db3 20u
xb3 db3 db3 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia4 vdd da4 20u
xa4 da4 da4 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib4 vdd db4 20u
xb4 db4 db4 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia5 vdd da5 20u
xa5 da5 da5 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib5 vdd db5 20u
xb5 db5 db5 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia6 vdd da6 20u
xa6 da6 da6 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib6 vdd db6 20u
xb6 db6 db6 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia7 vdd da7 20u
xa7 da7 da7 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib7 vdd db7 20u
xb7 db7 db7 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia8 vdd da8 20u
xa8 da8 da8 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib8 vdd db8 20u
xb8 db8 db8 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia9 vdd da9 20u
xa9 da9 da9 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib9 vdd db9 20u
xb9 db9 db9 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia10 vdd da10 20u
xa10 da10 da10 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib10 vdd db10 20u
xb10 db10 db10 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia11 vdd da11 20u
xa11 da11 da11 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib11 vdd db11 20u
xb11 db11 db11 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia12 vdd da12 20u
xa12 da12 da12 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib12 vdd db12 20u
xb12 db12 db12 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia13 vdd da13 20u
xa13 da13 da13 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib13 vdd db13 20u
xb13 db13 db13 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia14 vdd da14 20u
xa14 da14 da14 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib14 vdd db14 20u
xb14 db14 db14 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia15 vdd da15 20u
xa15 da15 da15 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib15 vdd db15 20u
xb15 db15 db15 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia16 vdd da16 20u
xa16 da16 da16 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib16 vdd db16 20u
xb16 db16 db16 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia17 vdd da17 20u
xa17 da17 da17 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib17 vdd db17 20u
xb17 db17 db17 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia18 vdd da18 20u
xa18 da18 da18 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib18 vdd db18 20u
xb18 db18 db18 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia19 vdd da19 20u
xa19 da19 da19 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib19 vdd db19 20u
xb19 db19 db19 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia20 vdd da20 20u
xa20 da20 da20 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib20 vdd db20 20u
xb20 db20 db20 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia21 vdd da21 20u
xa21 da21 da21 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib21 vdd db21 20u
xb21 db21 db21 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia22 vdd da22 20u
xa22 da22 da22 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib22 vdd db22 20u
xb22 db22 db22 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia23 vdd da23 20u
xa23 da23 da23 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib23 vdd db23 20u
xb23 db23 db23 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia24 vdd da24 20u
xa24 da24 da24 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib24 vdd db24 20u
xb24 db24 db24 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia25 vdd da25 20u
xa25 da25 da25 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib25 vdd db25 20u
xb25 db25 db25 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia26 vdd da26 20u
xa26 da26 da26 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib26 vdd db26 20u
xb26 db26 db26 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia27 vdd da27 20u
xa27 da27 da27 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib27 vdd db27 20u
xb27 db27 db27 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia28 vdd da28 20u
xa28 da28 da28 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib28 vdd db28 20u
xb28 db28 db28 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia29 vdd da29 20u
xa29 da29 da29 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib29 vdd db29 20u
xb29 db29 db29 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia30 vdd da30 20u
xa30 da30 da30 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib30 vdd db30 20u
xb30 db30 db30 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia31 vdd da31 20u
xa31 da31 da31 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib31 vdd db31 20u
xb31 db31 db31 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia32 vdd da32 20u
xa32 da32 da32 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib32 vdd db32 20u
xb32 db32 db32 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia33 vdd da33 20u
xa33 da33 da33 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib33 vdd db33 20u
xb33 db33 db33 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia34 vdd da34 20u
xa34 da34 da34 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib34 vdd db34 20u
xb34 db34 db34 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia35 vdd da35 20u
xa35 da35 da35 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib35 vdd db35 20u
xb35 db35 db35 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia36 vdd da36 20u
xa36 da36 da36 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib36 vdd db36 20u
xb36 db36 db36 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia37 vdd da37 20u
xa37 da37 da37 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib37 vdd db37 20u
xb37 db37 db37 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia38 vdd da38 20u
xa38 da38 da38 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib38 vdd db38 20u
xb38 db38 db38 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia39 vdd da39 20u
xa39 da39 da39 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib39 vdd db39 20u
xb39 db39 db39 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia40 vdd da40 20u
xa40 da40 da40 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib40 vdd db40 20u
xb40 db40 db40 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia41 vdd da41 20u
xa41 da41 da41 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib41 vdd db41 20u
xb41 db41 db41 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia42 vdd da42 20u
xa42 da42 da42 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib42 vdd db42 20u
xb42 db42 db42 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia43 vdd da43 20u
xa43 da43 da43 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib43 vdd db43 20u
xb43 db43 db43 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia44 vdd da44 20u
xa44 da44 da44 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib44 vdd db44 20u
xb44 db44 db44 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia45 vdd da45 20u
xa45 da45 da45 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib45 vdd db45 20u
xb45 db45 db45 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia46 vdd da46 20u
xa46 da46 da46 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib46 vdd db46 20u
xb46 db46 db46 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia47 vdd da47 20u
xa47 da47 da47 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib47 vdd db47 20u
xb47 db47 db47 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia48 vdd da48 20u
xa48 da48 da48 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib48 vdd db48 20u
xb48 db48 db48 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia49 vdd da49 20u
xa49 da49 da49 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib49 vdd db49 20u
xb49 db49 db49 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia50 vdd da50 20u
xa50 da50 da50 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib50 vdd db50 20u
xb50 db50 db50 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia51 vdd da51 20u
xa51 da51 da51 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib51 vdd db51 20u
xb51 db51 db51 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia52 vdd da52 20u
xa52 da52 da52 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib52 vdd db52 20u
xb52 db52 db52 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia53 vdd da53 20u
xa53 da53 da53 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib53 vdd db53 20u
xb53 db53 db53 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia54 vdd da54 20u
xa54 da54 da54 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib54 vdd db54 20u
xb54 db54 db54 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia55 vdd da55 20u
xa55 da55 da55 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib55 vdd db55 20u
xb55 db55 db55 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia56 vdd da56 20u
xa56 da56 da56 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib56 vdd db56 20u
xb56 db56 db56 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia57 vdd da57 20u
xa57 da57 da57 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib57 vdd db57 20u
xb57 db57 db57 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia58 vdd da58 20u
xa58 da58 da58 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib58 vdd db58 20u
xb58 db58 db58 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia59 vdd da59 20u
xa59 da59 da59 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib59 vdd db59 20u
xb59 db59 db59 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia60 vdd da60 20u
xa60 da60 da60 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib60 vdd db60 20u
xb60 db60 db60 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia61 vdd da61 20u
xa61 da61 da61 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib61 vdd db61 20u
xb61 db61 db61 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia62 vdd da62 20u
xa62 da62 da62 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib62 vdd db62 20u
xb62 db62 db62 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia63 vdd da63 20u
xa63 da63 da63 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib63 vdd db63 20u
xb63 db63 db63 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia64 vdd da64 20u
xa64 da64 da64 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib64 vdd db64 20u
xb64 db64 db64 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia65 vdd da65 20u
xa65 da65 da65 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib65 vdd db65 20u
xb65 db65 db65 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia66 vdd da66 20u
xa66 da66 da66 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib66 vdd db66 20u
xb66 db66 db66 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia67 vdd da67 20u
xa67 da67 da67 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib67 vdd db67 20u
xb67 db67 db67 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia68 vdd da68 20u
xa68 da68 da68 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib68 vdd db68 20u
xb68 db68 db68 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia69 vdd da69 20u
xa69 da69 da69 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib69 vdd db69 20u
xb69 db69 db69 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia70 vdd da70 20u
xa70 da70 da70 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib70 vdd db70 20u
xb70 db70 db70 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia71 vdd da71 20u
xa71 da71 da71 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib71 vdd db71 20u
xb71 db71 db71 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia72 vdd da72 20u
xa72 da72 da72 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib72 vdd db72 20u
xb72 db72 db72 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia73 vdd da73 20u
xa73 da73 da73 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib73 vdd db73 20u
xb73 db73 db73 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia74 vdd da74 20u
xa74 da74 da74 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib74 vdd db74 20u
xb74 db74 db74 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia75 vdd da75 20u
xa75 da75 da75 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib75 vdd db75 20u
xb75 db75 db75 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia76 vdd da76 20u
xa76 da76 da76 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib76 vdd db76 20u
xb76 db76 db76 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia77 vdd da77 20u
xa77 da77 da77 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib77 vdd db77 20u
xb77 db77 db77 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia78 vdd da78 20u
xa78 da78 da78 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib78 vdd db78 20u
xb78 db78 db78 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia79 vdd da79 20u
xa79 da79 da79 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib79 vdd db79 20u
xb79 db79 db79 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia80 vdd da80 20u
xa80 da80 da80 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib80 vdd db80 20u
xb80 db80 db80 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia81 vdd da81 20u
xa81 da81 da81 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib81 vdd db81 20u
xb81 db81 db81 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia82 vdd da82 20u
xa82 da82 da82 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib82 vdd db82 20u
xb82 db82 db82 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia83 vdd da83 20u
xa83 da83 da83 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib83 vdd db83 20u
xb83 db83 db83 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia84 vdd da84 20u
xa84 da84 da84 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib84 vdd db84 20u
xb84 db84 db84 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia85 vdd da85 20u
xa85 da85 da85 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib85 vdd db85 20u
xb85 db85 db85 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia86 vdd da86 20u
xa86 da86 da86 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib86 vdd db86 20u
xb86 db86 db86 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia87 vdd da87 20u
xa87 da87 da87 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib87 vdd db87 20u
xb87 db87 db87 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia88 vdd da88 20u
xa88 da88 da88 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib88 vdd db88 20u
xb88 db88 db88 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia89 vdd da89 20u
xa89 da89 da89 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib89 vdd db89 20u
xb89 db89 db89 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia90 vdd da90 20u
xa90 da90 da90 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib90 vdd db90 20u
xb90 db90 db90 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia91 vdd da91 20u
xa91 da91 da91 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib91 vdd db91 20u
xb91 db91 db91 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia92 vdd da92 20u
xa92 da92 da92 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib92 vdd db92 20u
xb92 db92 db92 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia93 vdd da93 20u
xa93 da93 da93 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib93 vdd db93 20u
xb93 db93 db93 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia94 vdd da94 20u
xa94 da94 da94 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib94 vdd db94 20u
xb94 db94 db94 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia95 vdd da95 20u
xa95 da95 da95 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib95 vdd db95 20u
xb95 db95 db95 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia96 vdd da96 20u
xa96 da96 da96 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib96 vdd db96 20u
xb96 db96 db96 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia97 vdd da97 20u
xa97 da97 da97 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib97 vdd db97 20u
xb97 db97 db97 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia98 vdd da98 20u
xa98 da98 da98 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib98 vdd db98 20u
xb98 db98 db98 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia99 vdd da99 20u
xa99 da99 da99 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib99 vdd db99 20u
xb99 db99 db99 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia100 vdd da100 20u
xa100 da100 da100 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib100 vdd db100 20u
xb100 db100 db100 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia101 vdd da101 20u
xa101 da101 da101 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib101 vdd db101 20u
xb101 db101 db101 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia102 vdd da102 20u
xa102 da102 da102 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib102 vdd db102 20u
xb102 db102 db102 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia103 vdd da103 20u
xa103 da103 da103 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib103 vdd db103 20u
xb103 db103 db103 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia104 vdd da104 20u
xa104 da104 da104 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib104 vdd db104 20u
xb104 db104 db104 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia105 vdd da105 20u
xa105 da105 da105 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib105 vdd db105 20u
xb105 db105 db105 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia106 vdd da106 20u
xa106 da106 da106 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib106 vdd db106 20u
xb106 db106 db106 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia107 vdd da107 20u
xa107 da107 da107 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib107 vdd db107 20u
xb107 db107 db107 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia108 vdd da108 20u
xa108 da108 da108 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib108 vdd db108 20u
xb108 db108 db108 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia109 vdd da109 20u
xa109 da109 da109 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib109 vdd db109 20u
xb109 db109 db109 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia110 vdd da110 20u
xa110 da110 da110 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib110 vdd db110 20u
xb110 db110 db110 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia111 vdd da111 20u
xa111 da111 da111 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib111 vdd db111 20u
xb111 db111 db111 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia112 vdd da112 20u
xa112 da112 da112 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib112 vdd db112 20u
xb112 db112 db112 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia113 vdd da113 20u
xa113 da113 da113 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib113 vdd db113 20u
xb113 db113 db113 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia114 vdd da114 20u
xa114 da114 da114 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib114 vdd db114 20u
xb114 db114 db114 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia115 vdd da115 20u
xa115 da115 da115 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib115 vdd db115 20u
xb115 db115 db115 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia116 vdd da116 20u
xa116 da116 da116 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib116 vdd db116 20u
xb116 db116 db116 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia117 vdd da117 20u
xa117 da117 da117 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib117 vdd db117 20u
xb117 db117 db117 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia118 vdd da118 20u
xa118 da118 da118 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib118 vdd db118 20u
xb118 db118 db118 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia119 vdd da119 20u
xa119 da119 da119 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib119 vdd db119 20u
xb119 db119 db119 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia120 vdd da120 20u
xa120 da120 da120 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib120 vdd db120 20u
xb120 db120 db120 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia121 vdd da121 20u
xa121 da121 da121 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib121 vdd db121 20u
xb121 db121 db121 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia122 vdd da122 20u
xa122 da122 da122 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib122 vdd db122 20u
xb122 db122 db122 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia123 vdd da123 20u
xa123 da123 da123 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib123 vdd db123 20u
xb123 db123 db123 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia124 vdd da124 20u
xa124 da124 da124 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib124 vdd db124 20u
xb124 db124 db124 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia125 vdd da125 20u
xa125 da125 da125 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib125 vdd db125 20u
xb125 db125 db125 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia126 vdd da126 20u
xa126 da126 da126 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib126 vdd db126 20u
xb126 db126 db126 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia127 vdd da127 20u
xa127 da127 da127 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib127 vdd db127 20u
xb127 db127 db127 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia128 vdd da128 20u
xa128 da128 da128 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib128 vdd db128 20u
xb128 db128 db128 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia129 vdd da129 20u
xa129 da129 da129 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib129 vdd db129 20u
xb129 db129 db129 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia130 vdd da130 20u
xa130 da130 da130 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib130 vdd db130 20u
xb130 db130 db130 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia131 vdd da131 20u
xa131 da131 da131 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib131 vdd db131 20u
xb131 db131 db131 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia132 vdd da132 20u
xa132 da132 da132 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib132 vdd db132 20u
xb132 db132 db132 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia133 vdd da133 20u
xa133 da133 da133 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib133 vdd db133 20u
xb133 db133 db133 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia134 vdd da134 20u
xa134 da134 da134 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib134 vdd db134 20u
xb134 db134 db134 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia135 vdd da135 20u
xa135 da135 da135 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib135 vdd db135 20u
xb135 db135 db135 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia136 vdd da136 20u
xa136 da136 da136 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib136 vdd db136 20u
xb136 db136 db136 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia137 vdd da137 20u
xa137 da137 da137 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib137 vdd db137 20u
xb137 db137 db137 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia138 vdd da138 20u
xa138 da138 da138 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib138 vdd db138 20u
xb138 db138 db138 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia139 vdd da139 20u
xa139 da139 da139 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib139 vdd db139 20u
xb139 db139 db139 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia140 vdd da140 20u
xa140 da140 da140 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib140 vdd db140 20u
xb140 db140 db140 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia141 vdd da141 20u
xa141 da141 da141 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib141 vdd db141 20u
xb141 db141 db141 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia142 vdd da142 20u
xa142 da142 da142 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib142 vdd db142 20u
xb142 db142 db142 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia143 vdd da143 20u
xa143 da143 da143 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib143 vdd db143 20u
xb143 db143 db143 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia144 vdd da144 20u
xa144 da144 da144 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib144 vdd db144 20u
xb144 db144 db144 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia145 vdd da145 20u
xa145 da145 da145 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib145 vdd db145 20u
xb145 db145 db145 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia146 vdd da146 20u
xa146 da146 da146 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib146 vdd db146 20u
xb146 db146 db146 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia147 vdd da147 20u
xa147 da147 da147 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib147 vdd db147 20u
xb147 db147 db147 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia148 vdd da148 20u
xa148 da148 da148 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib148 vdd db148 20u
xb148 db148 db148 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia149 vdd da149 20u
xa149 da149 da149 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib149 vdd db149 20u
xb149 db149 db149 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia150 vdd da150 20u
xa150 da150 da150 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib150 vdd db150 20u
xb150 db150 db150 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia151 vdd da151 20u
xa151 da151 da151 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib151 vdd db151 20u
xb151 db151 db151 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia152 vdd da152 20u
xa152 da152 da152 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib152 vdd db152 20u
xb152 db152 db152 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia153 vdd da153 20u
xa153 da153 da153 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib153 vdd db153 20u
xb153 db153 db153 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia154 vdd da154 20u
xa154 da154 da154 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib154 vdd db154 20u
xb154 db154 db154 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia155 vdd da155 20u
xa155 da155 da155 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib155 vdd db155 20u
xb155 db155 db155 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia156 vdd da156 20u
xa156 da156 da156 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib156 vdd db156 20u
xb156 db156 db156 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia157 vdd da157 20u
xa157 da157 da157 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib157 vdd db157 20u
xb157 db157 db157 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia158 vdd da158 20u
xa158 da158 da158 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib158 vdd db158 20u
xb158 db158 db158 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia159 vdd da159 20u
xa159 da159 da159 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib159 vdd db159 20u
xb159 db159 db159 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia160 vdd da160 20u
xa160 da160 da160 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib160 vdd db160 20u
xb160 db160 db160 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia161 vdd da161 20u
xa161 da161 da161 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib161 vdd db161 20u
xb161 db161 db161 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia162 vdd da162 20u
xa162 da162 da162 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib162 vdd db162 20u
xb162 db162 db162 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia163 vdd da163 20u
xa163 da163 da163 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib163 vdd db163 20u
xb163 db163 db163 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia164 vdd da164 20u
xa164 da164 da164 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib164 vdd db164 20u
xb164 db164 db164 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia165 vdd da165 20u
xa165 da165 da165 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib165 vdd db165 20u
xb165 db165 db165 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia166 vdd da166 20u
xa166 da166 da166 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib166 vdd db166 20u
xb166 db166 db166 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia167 vdd da167 20u
xa167 da167 da167 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib167 vdd db167 20u
xb167 db167 db167 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia168 vdd da168 20u
xa168 da168 da168 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib168 vdd db168 20u
xb168 db168 db168 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia169 vdd da169 20u
xa169 da169 da169 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib169 vdd db169 20u
xb169 db169 db169 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia170 vdd da170 20u
xa170 da170 da170 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib170 vdd db170 20u
xb170 db170 db170 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia171 vdd da171 20u
xa171 da171 da171 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib171 vdd db171 20u
xb171 db171 db171 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia172 vdd da172 20u
xa172 da172 da172 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib172 vdd db172 20u
xb172 db172 db172 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia173 vdd da173 20u
xa173 da173 da173 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib173 vdd db173 20u
xb173 db173 db173 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia174 vdd da174 20u
xa174 da174 da174 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib174 vdd db174 20u
xb174 db174 db174 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia175 vdd da175 20u
xa175 da175 da175 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib175 vdd db175 20u
xb175 db175 db175 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia176 vdd da176 20u
xa176 da176 da176 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib176 vdd db176 20u
xb176 db176 db176 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia177 vdd da177 20u
xa177 da177 da177 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib177 vdd db177 20u
xb177 db177 db177 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia178 vdd da178 20u
xa178 da178 da178 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib178 vdd db178 20u
xb178 db178 db178 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia179 vdd da179 20u
xa179 da179 da179 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib179 vdd db179 20u
xb179 db179 db179 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia180 vdd da180 20u
xa180 da180 da180 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib180 vdd db180 20u
xb180 db180 db180 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia181 vdd da181 20u
xa181 da181 da181 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib181 vdd db181 20u
xb181 db181 db181 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia182 vdd da182 20u
xa182 da182 da182 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib182 vdd db182 20u
xb182 db182 db182 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia183 vdd da183 20u
xa183 da183 da183 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib183 vdd db183 20u
xb183 db183 db183 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia184 vdd da184 20u
xa184 da184 da184 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib184 vdd db184 20u
xb184 db184 db184 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia185 vdd da185 20u
xa185 da185 da185 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib185 vdd db185 20u
xb185 db185 db185 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia186 vdd da186 20u
xa186 da186 da186 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib186 vdd db186 20u
xb186 db186 db186 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia187 vdd da187 20u
xa187 da187 da187 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib187 vdd db187 20u
xb187 db187 db187 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia188 vdd da188 20u
xa188 da188 da188 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib188 vdd db188 20u
xb188 db188 db188 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia189 vdd da189 20u
xa189 da189 da189 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib189 vdd db189 20u
xb189 db189 db189 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia190 vdd da190 20u
xa190 da190 da190 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib190 vdd db190 20u
xb190 db190 db190 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia191 vdd da191 20u
xa191 da191 da191 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib191 vdd db191 20u
xb191 db191 db191 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia192 vdd da192 20u
xa192 da192 da192 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib192 vdd db192 20u
xb192 db192 db192 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia193 vdd da193 20u
xa193 da193 da193 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib193 vdd db193 20u
xb193 db193 db193 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia194 vdd da194 20u
xa194 da194 da194 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib194 vdd db194 20u
xb194 db194 db194 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia195 vdd da195 20u
xa195 da195 da195 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib195 vdd db195 20u
xb195 db195 db195 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia196 vdd da196 20u
xa196 da196 da196 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib196 vdd db196 20u
xb196 db196 db196 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia197 vdd da197 20u
xa197 da197 da197 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib197 vdd db197 20u
xb197 db197 db197 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia198 vdd da198 20u
xa198 da198 da198 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib198 vdd db198 20u
xb198 db198 db198 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia199 vdd da199 20u
xa199 da199 da199 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib199 vdd db199 20u
xb199 db199 db199 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia200 vdd da200 20u
xa200 da200 da200 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib200 vdd db200 20u
xb200 db200 db200 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia201 vdd da201 20u
xa201 da201 da201 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib201 vdd db201 20u
xb201 db201 db201 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia202 vdd da202 20u
xa202 da202 da202 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib202 vdd db202 20u
xb202 db202 db202 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia203 vdd da203 20u
xa203 da203 da203 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib203 vdd db203 20u
xb203 db203 db203 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia204 vdd da204 20u
xa204 da204 da204 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib204 vdd db204 20u
xb204 db204 db204 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia205 vdd da205 20u
xa205 da205 da205 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib205 vdd db205 20u
xb205 db205 db205 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia206 vdd da206 20u
xa206 da206 da206 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib206 vdd db206 20u
xb206 db206 db206 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia207 vdd da207 20u
xa207 da207 da207 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib207 vdd db207 20u
xb207 db207 db207 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia208 vdd da208 20u
xa208 da208 da208 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib208 vdd db208 20u
xb208 db208 db208 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia209 vdd da209 20u
xa209 da209 da209 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib209 vdd db209 20u
xb209 db209 db209 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia210 vdd da210 20u
xa210 da210 da210 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib210 vdd db210 20u
xb210 db210 db210 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia211 vdd da211 20u
xa211 da211 da211 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib211 vdd db211 20u
xb211 db211 db211 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia212 vdd da212 20u
xa212 da212 da212 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib212 vdd db212 20u
xb212 db212 db212 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia213 vdd da213 20u
xa213 da213 da213 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib213 vdd db213 20u
xb213 db213 db213 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia214 vdd da214 20u
xa214 da214 da214 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib214 vdd db214 20u
xb214 db214 db214 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia215 vdd da215 20u
xa215 da215 da215 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib215 vdd db215 20u
xb215 db215 db215 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia216 vdd da216 20u
xa216 da216 da216 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib216 vdd db216 20u
xb216 db216 db216 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia217 vdd da217 20u
xa217 da217 da217 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib217 vdd db217 20u
xb217 db217 db217 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia218 vdd da218 20u
xa218 da218 da218 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib218 vdd db218 20u
xb218 db218 db218 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia219 vdd da219 20u
xa219 da219 da219 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib219 vdd db219 20u
xb219 db219 db219 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia220 vdd da220 20u
xa220 da220 da220 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib220 vdd db220 20u
xb220 db220 db220 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia221 vdd da221 20u
xa221 da221 da221 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib221 vdd db221 20u
xb221 db221 db221 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia222 vdd da222 20u
xa222 da222 da222 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib222 vdd db222 20u
xb222 db222 db222 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia223 vdd da223 20u
xa223 da223 da223 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib223 vdd db223 20u
xb223 db223 db223 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia224 vdd da224 20u
xa224 da224 da224 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib224 vdd db224 20u
xb224 db224 db224 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia225 vdd da225 20u
xa225 da225 da225 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib225 vdd db225 20u
xb225 db225 db225 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia226 vdd da226 20u
xa226 da226 da226 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib226 vdd db226 20u
xb226 db226 db226 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia227 vdd da227 20u
xa227 da227 da227 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib227 vdd db227 20u
xb227 db227 db227 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia228 vdd da228 20u
xa228 da228 da228 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib228 vdd db228 20u
xb228 db228 db228 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia229 vdd da229 20u
xa229 da229 da229 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib229 vdd db229 20u
xb229 db229 db229 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia230 vdd da230 20u
xa230 da230 da230 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib230 vdd db230 20u
xb230 db230 db230 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia231 vdd da231 20u
xa231 da231 da231 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib231 vdd db231 20u
xb231 db231 db231 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia232 vdd da232 20u
xa232 da232 da232 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib232 vdd db232 20u
xb232 db232 db232 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia233 vdd da233 20u
xa233 da233 da233 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib233 vdd db233 20u
xb233 db233 db233 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia234 vdd da234 20u
xa234 da234 da234 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib234 vdd db234 20u
xb234 db234 db234 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia235 vdd da235 20u
xa235 da235 da235 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib235 vdd db235 20u
xb235 db235 db235 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia236 vdd da236 20u
xa236 da236 da236 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib236 vdd db236 20u
xb236 db236 db236 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia237 vdd da237 20u
xa237 da237 da237 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib237 vdd db237 20u
xb237 db237 db237 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia238 vdd da238 20u
xa238 da238 da238 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib238 vdd db238 20u
xb238 db238 db238 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia239 vdd da239 20u
xa239 da239 da239 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib239 vdd db239 20u
xb239 db239 db239 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia240 vdd da240 20u
xa240 da240 da240 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib240 vdd db240 20u
xb240 db240 db240 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia241 vdd da241 20u
xa241 da241 da241 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib241 vdd db241 20u
xb241 db241 db241 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia242 vdd da242 20u
xa242 da242 da242 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib242 vdd db242 20u
xb242 db242 db242 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia243 vdd da243 20u
xa243 da243 da243 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib243 vdd db243 20u
xb243 db243 db243 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia244 vdd da244 20u
xa244 da244 da244 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib244 vdd db244 20u
xb244 db244 db244 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia245 vdd da245 20u
xa245 da245 da245 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib245 vdd db245 20u
xb245 db245 db245 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia246 vdd da246 20u
xa246 da246 da246 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib246 vdd db246 20u
xb246 db246 db246 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia247 vdd da247 20u
xa247 da247 da247 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib247 vdd db247 20u
xb247 db247 db247 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia248 vdd da248 20u
xa248 da248 da248 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib248 vdd db248 20u
xb248 db248 db248 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia249 vdd da249 20u
xa249 da249 da249 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib249 vdd db249 20u
xb249 db249 db249 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia250 vdd da250 20u
xa250 da250 da250 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib250 vdd db250 20u
xb250 db250 db250 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia251 vdd da251 20u
xa251 da251 da251 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib251 vdd db251 20u
xb251 db251 db251 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia252 vdd da252 20u
xa252 da252 da252 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib252 vdd db252 20u
xb252 db252 db252 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia253 vdd da253 20u
xa253 da253 da253 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib253 vdd db253 20u
xb253 db253 db253 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia254 vdd da254 20u
xa254 da254 da254 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib254 vdd db254 20u
xb254 db254 db254 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia255 vdd da255 20u
xa255 da255 da255 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib255 vdd db255 20u
xb255 db255 db255 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia256 vdd da256 20u
xa256 da256 da256 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib256 vdd db256 20u
xb256 db256 db256 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia257 vdd da257 20u
xa257 da257 da257 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib257 vdd db257 20u
xb257 db257 db257 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia258 vdd da258 20u
xa258 da258 da258 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib258 vdd db258 20u
xb258 db258 db258 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia259 vdd da259 20u
xa259 da259 da259 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib259 vdd db259 20u
xb259 db259 db259 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia260 vdd da260 20u
xa260 da260 da260 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib260 vdd db260 20u
xb260 db260 db260 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia261 vdd da261 20u
xa261 da261 da261 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib261 vdd db261 20u
xb261 db261 db261 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia262 vdd da262 20u
xa262 da262 da262 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib262 vdd db262 20u
xb262 db262 db262 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia263 vdd da263 20u
xa263 da263 da263 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib263 vdd db263 20u
xb263 db263 db263 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia264 vdd da264 20u
xa264 da264 da264 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib264 vdd db264 20u
xb264 db264 db264 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia265 vdd da265 20u
xa265 da265 da265 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib265 vdd db265 20u
xb265 db265 db265 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia266 vdd da266 20u
xa266 da266 da266 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib266 vdd db266 20u
xb266 db266 db266 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia267 vdd da267 20u
xa267 da267 da267 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib267 vdd db267 20u
xb267 db267 db267 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia268 vdd da268 20u
xa268 da268 da268 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib268 vdd db268 20u
xb268 db268 db268 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia269 vdd da269 20u
xa269 da269 da269 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib269 vdd db269 20u
xb269 db269 db269 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia270 vdd da270 20u
xa270 da270 da270 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib270 vdd db270 20u
xb270 db270 db270 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia271 vdd da271 20u
xa271 da271 da271 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib271 vdd db271 20u
xb271 db271 db271 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia272 vdd da272 20u
xa272 da272 da272 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib272 vdd db272 20u
xb272 db272 db272 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia273 vdd da273 20u
xa273 da273 da273 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib273 vdd db273 20u
xb273 db273 db273 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia274 vdd da274 20u
xa274 da274 da274 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib274 vdd db274 20u
xb274 db274 db274 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia275 vdd da275 20u
xa275 da275 da275 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib275 vdd db275 20u
xb275 db275 db275 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia276 vdd da276 20u
xa276 da276 da276 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib276 vdd db276 20u
xb276 db276 db276 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia277 vdd da277 20u
xa277 da277 da277 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib277 vdd db277 20u
xb277 db277 db277 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia278 vdd da278 20u
xa278 da278 da278 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib278 vdd db278 20u
xb278 db278 db278 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia279 vdd da279 20u
xa279 da279 da279 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib279 vdd db279 20u
xb279 db279 db279 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia280 vdd da280 20u
xa280 da280 da280 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib280 vdd db280 20u
xb280 db280 db280 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia281 vdd da281 20u
xa281 da281 da281 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib281 vdd db281 20u
xb281 db281 db281 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia282 vdd da282 20u
xa282 da282 da282 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib282 vdd db282 20u
xb282 db282 db282 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia283 vdd da283 20u
xa283 da283 da283 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib283 vdd db283 20u
xb283 db283 db283 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia284 vdd da284 20u
xa284 da284 da284 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib284 vdd db284 20u
xb284 db284 db284 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia285 vdd da285 20u
xa285 da285 da285 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib285 vdd db285 20u
xb285 db285 db285 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia286 vdd da286 20u
xa286 da286 da286 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib286 vdd db286 20u
xb286 db286 db286 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia287 vdd da287 20u
xa287 da287 da287 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib287 vdd db287 20u
xb287 db287 db287 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia288 vdd da288 20u
xa288 da288 da288 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib288 vdd db288 20u
xb288 db288 db288 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia289 vdd da289 20u
xa289 da289 da289 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib289 vdd db289 20u
xb289 db289 db289 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia290 vdd da290 20u
xa290 da290 da290 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib290 vdd db290 20u
xb290 db290 db290 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia291 vdd da291 20u
xa291 da291 da291 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib291 vdd db291 20u
xb291 db291 db291 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia292 vdd da292 20u
xa292 da292 da292 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib292 vdd db292 20u
xb292 db292 db292 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia293 vdd da293 20u
xa293 da293 da293 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib293 vdd db293 20u
xb293 db293 db293 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia294 vdd da294 20u
xa294 da294 da294 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib294 vdd db294 20u
xb294 db294 db294 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia295 vdd da295 20u
xa295 da295 da295 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib295 vdd db295 20u
xb295 db295 db295 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia296 vdd da296 20u
xa296 da296 da296 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib296 vdd db296 20u
xb296 db296 db296 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia297 vdd da297 20u
xa297 da297 da297 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib297 vdd db297 20u
xb297 db297 db297 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia298 vdd da298 20u
xa298 da298 da298 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib298 vdd db298 20u
xb298 db298 db298 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ia299 vdd da299 20u
xa299 da299 da299 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
ib299 vdd db299 20u
xb299 db299 db299 0 0 sky130_fd_pr__nfet_01v8 w=4.0 l=0.5 nf=1
.control
op
print v(da0) v(db0) v(da1) v(db1) v(da2) v(db2) v(da3) v(db3) v(da4) v(db4) v(da5) v(db5) v(da6) v(db6) v(da7) v(db7) v(da8) v(db8) v(da9) v(db9) v(da10) v(db10) v(da11) v(db11) v(da12) v(db12) v(da13) v(db13) v(da14) v(db14) v(da15) v(db15) v(da16) v(db16) v(da17) v(db17) v(da18) v(db18) v(da19) v(db19) v(da20) v(db20) v(da21) v(db21) v(da22) v(db22) v(da23) v(db23) v(da24) v(db24) v(da25) v(db25) v(da26) v(db26) v(da27) v(db27) v(da28) v(db28) v(da29) v(db29) v(da30) v(db30) v(da31) v(db31) v(da32) v(db32) v(da33) v(db33) v(da34) v(db34) v(da35) v(db35) v(da36) v(db36) v(da37) v(db37) v(da38) v(db38) v(da39) v(db39)
print v(da40) v(db40) v(da41) v(db41) v(da42) v(db42) v(da43) v(db43) v(da44) v(db44) v(da45) v(db45) v(da46) v(db46) v(da47) v(db47) v(da48) v(db48) v(da49) v(db49) v(da50) v(db50) v(da51) v(db51) v(da52) v(db52) v(da53) v(db53) v(da54) v(db54) v(da55) v(db55) v(da56) v(db56) v(da57) v(db57) v(da58) v(db58) v(da59) v(db59) v(da60) v(db60) v(da61) v(db61) v(da62) v(db62) v(da63) v(db63) v(da64) v(db64) v(da65) v(db65) v(da66) v(db66) v(da67) v(db67) v(da68) v(db68) v(da69) v(db69) v(da70) v(db70) v(da71) v(db71) v(da72) v(db72) v(da73) v(db73) v(da74) v(db74) v(da75) v(db75) v(da76) v(db76) v(da77) v(db77) v(da78) v(db78) v(da79) v(db79)
print v(da80) v(db80) v(da81) v(db81) v(da82) v(db82) v(da83) v(db83) v(da84) v(db84) v(da85) v(db85) v(da86) v(db86) v(da87) v(db87) v(da88) v(db88) v(da89) v(db89) v(da90) v(db90) v(da91) v(db91) v(da92) v(db92) v(da93) v(db93) v(da94) v(db94) v(da95) v(db95) v(da96) v(db96) v(da97) v(db97) v(da98) v(db98) v(da99) v(db99) v(da100) v(db100) v(da101) v(db101) v(da102) v(db102) v(da103) v(db103) v(da104) v(db104) v(da105) v(db105) v(da106) v(db106) v(da107) v(db107) v(da108) v(db108) v(da109) v(db109) v(da110) v(db110) v(da111) v(db111) v(da112) v(db112) v(da113) v(db113) v(da114) v(db114) v(da115) v(db115) v(da116) v(db116) v(da117) v(db117) v(da118) v(db118) v(da119) v(db119)
print v(da120) v(db120) v(da121) v(db121) v(da122) v(db122) v(da123) v(db123) v(da124) v(db124) v(da125) v(db125) v(da126) v(db126) v(da127) v(db127) v(da128) v(db128) v(da129) v(db129) v(da130) v(db130) v(da131) v(db131) v(da132) v(db132) v(da133) v(db133) v(da134) v(db134) v(da135) v(db135) v(da136) v(db136) v(da137) v(db137) v(da138) v(db138) v(da139) v(db139) v(da140) v(db140) v(da141) v(db141) v(da142) v(db142) v(da143) v(db143) v(da144) v(db144) v(da145) v(db145) v(da146) v(db146) v(da147) v(db147) v(da148) v(db148) v(da149) v(db149) v(da150) v(db150) v(da151) v(db151) v(da152) v(db152) v(da153) v(db153) v(da154) v(db154) v(da155) v(db155) v(da156) v(db156) v(da157) v(db157) v(da158) v(db158) v(da159) v(db159)
print v(da160) v(db160) v(da161) v(db161) v(da162) v(db162) v(da163) v(db163) v(da164) v(db164) v(da165) v(db165) v(da166) v(db166) v(da167) v(db167) v(da168) v(db168) v(da169) v(db169) v(da170) v(db170) v(da171) v(db171) v(da172) v(db172) v(da173) v(db173) v(da174) v(db174) v(da175) v(db175) v(da176) v(db176) v(da177) v(db177) v(da178) v(db178) v(da179) v(db179) v(da180) v(db180) v(da181) v(db181) v(da182) v(db182) v(da183) v(db183) v(da184) v(db184) v(da185) v(db185) v(da186) v(db186) v(da187) v(db187) v(da188) v(db188) v(da189) v(db189) v(da190) v(db190) v(da191) v(db191) v(da192) v(db192) v(da193) v(db193) v(da194) v(db194) v(da195) v(db195) v(da196) v(db196) v(da197) v(db197) v(da198) v(db198) v(da199) v(db199)
print v(da200) v(db200) v(da201) v(db201) v(da202) v(db202) v(da203) v(db203) v(da204) v(db204) v(da205) v(db205) v(da206) v(db206) v(da207) v(db207) v(da208) v(db208) v(da209) v(db209) v(da210) v(db210) v(da211) v(db211) v(da212) v(db212) v(da213) v(db213) v(da214) v(db214) v(da215) v(db215) v(da216) v(db216) v(da217) v(db217) v(da218) v(db218) v(da219) v(db219) v(da220) v(db220) v(da221) v(db221) v(da222) v(db222) v(da223) v(db223) v(da224) v(db224) v(da225) v(db225) v(da226) v(db226) v(da227) v(db227) v(da228) v(db228) v(da229) v(db229) v(da230) v(db230) v(da231) v(db231) v(da232) v(db232) v(da233) v(db233) v(da234) v(db234) v(da235) v(db235) v(da236) v(db236) v(da237) v(db237) v(da238) v(db238) v(da239) v(db239)
print v(da240) v(db240) v(da241) v(db241) v(da242) v(db242) v(da243) v(db243) v(da244) v(db244) v(da245) v(db245) v(da246) v(db246) v(da247) v(db247) v(da248) v(db248) v(da249) v(db249) v(da250) v(db250) v(da251) v(db251) v(da252) v(db252) v(da253) v(db253) v(da254) v(db254) v(da255) v(db255) v(da256) v(db256) v(da257) v(db257) v(da258) v(db258) v(da259) v(db259) v(da260) v(db260) v(da261) v(db261) v(da262) v(db262) v(da263) v(db263) v(da264) v(db264) v(da265) v(db265) v(da266) v(db266) v(da267) v(db267) v(da268) v(db268) v(da269) v(db269) v(da270) v(db270) v(da271) v(db271) v(da272) v(db272) v(da273) v(db273) v(da274) v(db274) v(da275) v(db275) v(da276) v(db276) v(da277) v(db277) v(da278) v(db278) v(da279) v(db279)
print v(da280) v(db280) v(da281) v(db281) v(da282) v(db282) v(da283) v(db283) v(da284) v(db284) v(da285) v(db285) v(da286) v(db286) v(da287) v(db287) v(da288) v(db288) v(da289) v(db289) v(da290) v(db290) v(da291) v(db291) v(da292) v(db292) v(da293) v(db293) v(da294) v(db294) v(da295) v(db295) v(da296) v(db296) v(da297) v(db297) v(da298) v(db298) v(da299) v(db299)
.endc
.end
