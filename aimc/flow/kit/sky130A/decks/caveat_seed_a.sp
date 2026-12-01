* seed
.option seed=101
.subckt one a b
.param x = {1000*(1+0.1*AGAUSS(0,1.0,1))}
r1 a b {x}
.ends
v1 in 0 1
x1 in p one
vp p 0 0
.control
op
print i(vp)
.endc
.end
