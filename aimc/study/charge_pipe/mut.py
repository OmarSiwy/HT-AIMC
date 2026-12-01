import json, os, sys, subprocess
from pathlib import Path
S=Path(sys.argv[1]); H='/home/omare/Documents/Projects/Research/HT-AIMC/aimc/study/charge_pipe'
base='''
import sys; sys.argv=['x']; sys.path.insert(0,%r)
import derive as D
%s
%s
'''
val="r={v:D.issue(v,D.design(v)['R'][('ss',125,1.62)],D.design(v)['n_il']) for v in D.VIEWS}; print({k:round(x*1e12) for k,x in r.items()}, {v:round(D.area(v,D.design(v)['n_il'],D.design(v)['dig'])[0]) for v in D.VIEWS}, 'sadc',round(D.design('n01_ascpa')['R'][D.TT0]['s_adc'],3))"
def go(tag,pre,post,env={}):
    r=subprocess.run([sys.executable,'-c',base%(H,pre,post)],capture_output=True,text=True,env={**os.environ,**env}); print('%-38s'%tag, (r.stdout.strip() or 'REFUSED '+r.stderr.strip().splitlines()[-1])[:260])
go('baseline','',val)
card=json.load(open(H+'/../../flow/kit/sky130A/card.json'))
def kit(n,f):
    c=json.loads(json.dumps(card)); f(c); d=S/('kit_'+n); d.mkdir(exist_ok=True); json.dump(c,open(d/'card.json','w')); return {'AIMC_KIT':str(d)}
def fo(c):
    for t in c['logic']['lvt']['fo'].values():
        for u in t.values():
            for v in u.values(): v['tp_fo4']*=2
def mim(c):
    for k in ('1x1','2x2','5x5','10x10','20x20'): c['passives']['mim']['cap_mim_m3_1'][k]['C_F']*=2
go('card FO4 x2 (must move)','',val,kit('fo',fo))
go('card gamma x4 (must move)','',val,kit('g',lambda c:c['gamma']['data']['nfet_01v8_lvt']['0.15'].update(gamma=4*c['gamma']['data']['nfet_01v8_lvt']['0.15']['gamma'])))
go('card MIM x2 (decks stale: refuse)','','D.self_check()',kit('m',mim))
go('td0 = td1 (refuse)',"m=D.SIM[('ff',27,1.8)]; m['td0']=m['td1']",'D.self_check()')
go('hop levels x1.2 at one corner (refuse)',"m=D.SIM[('sf',27,1.8)]\nfor k in list(m):\n  if k[:2]=='hl': m[k]*=1.2",'D.self_check()')
go('a corner missing (refuse)',"D.SIM.pop(('ss',27,1.95))",'D.self_check()')
go('hd stage delay of ss lib x1.3 (refuse)',"D.DIG['ss_n40C_1v60']['P1']['delay_s']*=1.3",'D.self_check()')
go('M one short (refuse)',"d=D.design('n08_casp'); d['dig']['M']-=1",'D.self_check()')
