import numpy as np
def raw(f):
    b=open(f,'rb').read(); h,d=b.split(b'Binary:\n',1); L=h.decode('latin1').splitlines()
    g=lambda k:int([l for l in L if l.startswith(k)][0].split(':')[1])
    n,p=g('No. Variables'),g('No. Points'); i=L.index('Variables:')
    names=[l.split()[1].lower() for l in L[i+1:i+1+n]]
    return dict(zip(names,np.frombuffer(d,'<f8',n*p).reshape(p,n).T))
