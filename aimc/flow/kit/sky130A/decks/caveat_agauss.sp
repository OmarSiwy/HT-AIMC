* one agauss param used twice
.option seed=7
.subckt two a b c
.param x = {1000*(1+0.1*AGAUSS(0,1.0,1))}
r1 a b {x}
r2 a c {x}
.ends
v1 in 0 1
x1 in p q two
vp p 0 0
vq q 0 0
.control
op
print i(vp) i(vq)
.endc
.end
