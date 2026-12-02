import sys; sys.path.insert(0,'.'); import size as S, time
from concurrent.futures import ProcessPoolExecutor
J=[(0,0.25,'pmos_slvt',0.70,1.6),(1,0.25,'pmos_slvt',0.70,1.6),(0,0.35,'nmos_slvt',0.63,1.5),(1,0.35,'nmos_slvt',0.63,1.5),(0,0.40,'nmos_slvt',0.63,1.5),(1,0.40,'nmos_slvt',0.63,1.5)]
def f(a):
    t=time.time(); b=S.best(*a); return a,b,time.time()-t
if __name__=='__main__':
    with ProcessPoolExecutor(6) as ex:
        for a,b,dt in ex.map(f,J):
            print('nd%d W%.2f %s top%.2f n%.1f: '%a+' '.join('%s A %4.0f B %5.0f (%+.0f%%)'%(k,v[0],v[1],100*(v[1]/S.BAR[k]-1)) for k,v in b['rr'].items())+' | area %.2f (dig %.2f) nil %d fr %.1f cp %s r %.2f f %.1f cu %.1f Ch %.2f Vt %.0f TOPS/W %.0f pt %s %.0fs'%(b['a']['area'],b['a']['area_d'],b['nil'],b['fr'],b['copies'],b['g']['r'],b['g']['f'],b['g']['cu']*1e15,b['g']['Ch']*1e12,b['g']['Vt']*1e3,b['tw'],b['pk'],dt),flush=True)
