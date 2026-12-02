import sys; sys.path.insert(0,'/home/omare/Documents/Projects/Research/HT-AIMC/aimc/experiments/accuracy_floor'); import numpy as np, net
from net import M
P=net.params(1)
W=[(k,v) for k,v in P.items() if getattr(v,'ndim',0)==2]
tot=[];rows=[]
for k,v in W:
    q,wf=M.quant_w(v,'int4'); m=np.clip(np.rint(q/wf*7),-7,7); tot.append(np.abs(m).ravel()); p=np.where(m>0,m,0); n=np.where(m<0,-m,0); rows.append((p.mean(1).max(),n.mean(1).max(),p.mean()))
a=np.concatenate(tot); print('mean |m| =',a.mean(),'of 7; max over rows of mean P-wire load per cell:',max(r[0] for r in rows),max(r[1] for r in rows),'mean P load',np.mean([r[2] for r in rows]))
