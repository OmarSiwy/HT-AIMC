import sys; sys.path.insert(0,'/home/omare/Documents/Projects/Research/HT-AIMC/aimc/study/charge_pipe')
import spice, itertools, numpy as np
from spice import *
def deck(kind, cm, vid, vdd, temp):
    b=[]
    if kind=='N':
        b += [mos('t','t','clk','0','0',NL,8), mos('1','x','inp','t','0',NL,8), mos('2','y','inn','t','0',NL,8)]
        b += [mos('3','on','op','x','0',NL,4), mos('4','op','on','y','0',NL,4), mos('5','on','op','vdd','vdd',P,4), mos('6','op','on','vdd','vdd',P,4)]
        for n,w in (('x',2),('y',2),('on',2),('op',2)): b.append(mos('r'+n,n,'clk','vdd','vdd',P,w))
    else:
        b += [mos('t','t','clkb','vdd','vdd',PL,16,0.35), mos('1','x','inp','t','vdd',PL,8,0.35), mos('2','y','inn','t','vdd',PL,8,0.35)]
        b += [mos('3','on','op','x','vdd',P,8), mos('4','op','on','y','vdd',P,8), mos('5','on','op','0','0',NL,4), mos('6','op','on','0','0',NL,4)]
        for n,w in (('x',2),('y',2),('on',2),('op',2)): b.append(mos('r'+n,n,'clkb','0','0',NL,w))
    b += [f'c{n} {n} 0 2f' for n in ('x','y')] + [f'cl{n} {n} 0 6f' for n in ('on','op')]
    b += [f'vdd vdd 0 {vdd}', f'vclk clk 0 pulse(0 {vdd} 1n 30p 30p 40n 80n)', f'vclkb clkb 0 pulse({vdd} 0 1n 30p 30p 40n 80n)']
    sg=1 if kind=='N' else 1
    b += [f'vi1 inp 0 {cm+vid/2}', f'vi2 inn 0 {cm-vid/2}', f'.temp {temp}']
    # outputs: differential on-op when 'on' falls (N) 
    ck='clk' if kind=='N' else 'clkb'
    b += ['.control', 'tran 1p 30n', 'let d=abs(v(on)-v(op))', f'meas tran td trig v({ck}) val={vdd/2} cross=1 targ d val={vdd/2} cross=1', '.endc','.end']
    return '\n'.join(b)
for (c,t,v) in (('ss',-40,1.62),('ss',125,1.62),('tt',27,1.8)):
  for kind,cms in (('N',(v-0.3,v-0.5,0.6*v)),('P',(0.2,0.35,0.5))):
    for cm in cms:
      r=[]
      for vid in (0.5e-3,8e-3):
        out,_=spice.run('exp1',c,deck(kind,cm,vid,v,t)); r.append(meas(out).get('td',float('nan')))
      print(c,t,v,kind,round(cm,2),['%.0f ps'%(x*1e12) for x in r],'tau %.1f ps'%((r[0]-r[1])/np.log(16)*1e12),flush=True)
