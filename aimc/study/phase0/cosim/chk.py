"""Codes 25 ps after each done edge against the golden of lib/aimc_defs.vh. usage: chk.py file.raw [prefix [A|Q|L]]"""
import sys; from raw import raw; import numpy as np
r=raw(sys.argv[1]); t=r['time']; pre=sys.argv[2] if len(sys.argv)>2 else 'n1#'; fmt=sys.argv[3] if len(sys.argv)>3 else 'A'
def g(n): 
    for k in (pre+n,n,'v(%s)'%(pre+n),'v(%s)'%n):
        if k in r: return r[k]
vdd=g('vdd')
if fmt=='A':
    W=lambda i,j,s=1:(i*7+j*13+s*29+i*j*3)%15-7
    X=lambda i,k,s=1:(i*5+k*11+s*17+i*k*3)%16
    NR=16; YLSB=4.
else:
    NR=64; HA=lambda i,j,s:(i*131+j*313+s*517+7)%32749
    HB=lambda i,j,s:(HA(i,j,s)**2+5)%32749; HC=lambda i,j,s:(HB(i,j,s)**2+HA(i,j,s))%32749
    XC=lambda i,k,s:HC(i+2000,k+100,s+9)%16
    if fmt=='Q': W=lambda i,j,s=1:HC(i,j,s)%15-7; X=lambda i,k,s=1:XC(i,k,s)-8; YLSB=.625*8
    else:
        LV=lambda c:0. if c%8==0 else (1-2*(c//8))*2.0**((c%8-7)/2)
        W=lambda i,j,s=1:LV(HC(i,j,s)%16); X=lambda i,k,s=1:LV(XC(i,k,s)); YLSB=.0078125*8
def edges(v,th):
    i=np.where((v[:-1]<th)&(v[1:]>=th))[0]; return t[i]+(th-v[i])*(t[i+1]-t[i])/(v[i+1]-v[i])
vt=vdd[-1]/2
sn=next(n for n in ('start','startb','start0') if g(n) is not None)
d=edges(g('done'),vt); s=edges(g(sn),vt); rd=edges(g('rdy'),vt)
print('tend %.4g ns  starts %s  dones %s  rdy %s'%(t[-1]*1e9,(s*1e9).round(3),(d*1e9).round(3),(rd*1e9).round(3)))
ok=n=0
for k,td in enumerate(d):
  for j in range(4):
    y=g('y[%d]'%j); y=g('y%d'%j) if y is None else y
    c=np.floor((np.interp(td+25e-12,t,y)/vdd[-1]-.5)*256+.5)
    w=min(max(sum(X(i,k)*W(i,j) for i in range(NR))/YLSB,-128),127); n+=1; ok+=abs(c-w)<=.5000001; print(k,j,c,w)
print('ok %d/%d'%(ok,n))
