* gamma from .noise at 10 GHz
.option scale=1.0u
.lib "$PDK_ROOT/sky130A/libs.tech/ngspice/sky130.lib.spice" tt
vg0 g0 0 dc 0.855105 ac 1
vd0 d0 0 dc 0.9
hh0 o0 0 vd0 1
rl0 o0 0 1meg
x0 d0 g0 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15 nf=1
vg1 g1 0 dc 0.81055 ac 1
vd1 d1 0 dc 0.9
hh1 o1 0 vd1 1
rl1 o1 0 1meg
x1 d1 g1 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.5 nf=1
vg2 g2 0 dc -0.769654 ac 1
vd2 d2 0 dc -0.9
hh2 o2 0 vd2 1
rl2 o2 0 1meg
x2 d2 g2 0 0 sky130_fd_pr__pfet_01v8 w=1 l=0.15 nf=1
vg3 g3 0 dc -1.07163 ac 1
vd3 d3 0 dc -0.9
hh3 o3 0 vd3 1
rl3 o3 0 1meg
x3 d3 g3 0 0 sky130_fd_pr__pfet_01v8 w=1 l=0.5 nf=1
vg4 g4 0 dc 0.775904 ac 1
vd4 d4 0 dc 0.9
hh4 o4 0 vd4 1
rl4 o4 0 1meg
x4 d4 g4 0 0 sky130_fd_pr__nfet_01v8_lvt w=1 l=0.15 nf=1
vg5 g5 0 dc 0.702142 ac 1
vd5 d5 0 dc 0.9
hh5 o5 0 vd5 1
rl5 o5 0 1meg
x5 d5 g5 0 0 sky130_fd_pr__nfet_01v8_lvt w=1 l=0.5 nf=1
vg6 g6 0 dc -0.385826 ac 1
vd6 d6 0 dc -0.9
hh6 o6 0 vd6 1
rl6 o6 0 1meg
x6 d6 g6 0 0 sky130_fd_pr__pfet_01v8_lvt w=1 l=0.35 nf=1
vg7 g7 0 dc -0.465609 ac 1
vd7 d7 0 dc -0.9
hh7 o7 0 vd7 1
rl7 o7 0 1meg
x7 d7 g7 0 0 sky130_fd_pr__pfet_01v8_lvt w=1 l=0.5 nf=1
vg8 g8 0 dc -0.96091 ac 1
vd8 d8 0 dc -0.9
hh8 o8 0 vd8 1
rl8 o8 0 1meg
x8 d8 g8 0 0 sky130_fd_pr__pfet_01v8_hvt w=1 l=0.15 nf=1
vg9 g9 0 dc -1.14895 ac 1
vd9 d9 0 dc -0.9
hh9 o9 0 vd9 1
rl9 o9 0 1meg
x9 d9 g9 0 0 sky130_fd_pr__pfet_01v8_hvt w=1 l=0.5 nf=1
.control
op
print @m.x0.msky130_fd_pr__nfet_01v8[gm] @m.x0.msky130_fd_pr__nfet_01v8[id]
print @m.x1.msky130_fd_pr__nfet_01v8[gm] @m.x1.msky130_fd_pr__nfet_01v8[id]
print @m.x2.msky130_fd_pr__pfet_01v8[gm] @m.x2.msky130_fd_pr__pfet_01v8[id]
print @m.x3.msky130_fd_pr__pfet_01v8[gm] @m.x3.msky130_fd_pr__pfet_01v8[id]
print @m.x4.msky130_fd_pr__nfet_01v8_lvt[gm] @m.x4.msky130_fd_pr__nfet_01v8_lvt[id]
print @m.x5.msky130_fd_pr__nfet_01v8_lvt[gm] @m.x5.msky130_fd_pr__nfet_01v8_lvt[id]
print @m.x6.msky130_fd_pr__pfet_01v8_lvt[gm] @m.x6.msky130_fd_pr__pfet_01v8_lvt[id]
print @m.x7.msky130_fd_pr__pfet_01v8_lvt[gm] @m.x7.msky130_fd_pr__pfet_01v8_lvt[id]
print @m.x8.msky130_fd_pr__pfet_01v8_hvt[gm] @m.x8.msky130_fd_pr__pfet_01v8_hvt[id]
print @m.x9.msky130_fd_pr__pfet_01v8_hvt[gm] @m.x9.msky130_fd_pr__pfet_01v8_hvt[id]
noise v(o0) vg0 lin 1 1g 1g
noise v(o0) vg0 lin 1 10g 10g
noise v(o0) vg0 lin 1 100g 100g
print noise1.onoise_spectrum
print noise2.onoise_spectrum
print noise3.onoise_spectrum
noise v(o1) vg1 lin 1 1g 1g
noise v(o1) vg1 lin 1 10g 10g
noise v(o1) vg1 lin 1 100g 100g
print noise4.onoise_spectrum
print noise5.onoise_spectrum
print noise6.onoise_spectrum
noise v(o2) vg2 lin 1 1g 1g
noise v(o2) vg2 lin 1 10g 10g
noise v(o2) vg2 lin 1 100g 100g
print noise7.onoise_spectrum
print noise8.onoise_spectrum
print noise9.onoise_spectrum
noise v(o3) vg3 lin 1 1g 1g
noise v(o3) vg3 lin 1 10g 10g
noise v(o3) vg3 lin 1 100g 100g
print noise10.onoise_spectrum
print noise11.onoise_spectrum
print noise12.onoise_spectrum
noise v(o4) vg4 lin 1 1g 1g
noise v(o4) vg4 lin 1 10g 10g
noise v(o4) vg4 lin 1 100g 100g
print noise13.onoise_spectrum
print noise14.onoise_spectrum
print noise15.onoise_spectrum
noise v(o5) vg5 lin 1 1g 1g
noise v(o5) vg5 lin 1 10g 10g
noise v(o5) vg5 lin 1 100g 100g
print noise16.onoise_spectrum
print noise17.onoise_spectrum
print noise18.onoise_spectrum
noise v(o6) vg6 lin 1 1g 1g
noise v(o6) vg6 lin 1 10g 10g
noise v(o6) vg6 lin 1 100g 100g
print noise19.onoise_spectrum
print noise20.onoise_spectrum
print noise21.onoise_spectrum
noise v(o7) vg7 lin 1 1g 1g
noise v(o7) vg7 lin 1 10g 10g
noise v(o7) vg7 lin 1 100g 100g
print noise22.onoise_spectrum
print noise23.onoise_spectrum
print noise24.onoise_spectrum
noise v(o8) vg8 lin 1 1g 1g
noise v(o8) vg8 lin 1 10g 10g
noise v(o8) vg8 lin 1 100g 100g
print noise25.onoise_spectrum
print noise26.onoise_spectrum
print noise27.onoise_spectrum
noise v(o9) vg9 lin 1 1g 1g
noise v(o9) vg9 lin 1 10g 10g
noise v(o9) vg9 lin 1 100g 100g
print noise28.onoise_spectrum
print noise29.onoise_spectrum
print noise30.onoise_spectrum
.endc
.end
