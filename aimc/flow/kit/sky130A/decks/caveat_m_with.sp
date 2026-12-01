* nested m=
.subckt inner a b
.param l=1
r1 a b 1k
.ends
.subckt wrap a b
xi a b inner
.ends
v1 in 0 1
xm in 0 wrap m=4
xk 0 0 inner m=2
.control
op
print i(v1)
.endc
.end
