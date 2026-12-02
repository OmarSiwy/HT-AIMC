# fine C-V (10 mV, to 0.8 V) against the spline of cv7.json; and body tied to the rail instead of the row wire
import sys,os,re,json,subprocess,tempfile,importlib.util,numpy as np
E='/home/omare/Documents/Projects/Research/HT-AIMC/aimc/experiments'
MOD=os.path.expanduser('~/pdks/asap7_pdk_r1p7/models/hspice'); OS='/nix/store/w0z7nrbnj1f04qkk9kkig8r1s6ibfjaz-bsimcmg-osdi/bsimcmg.osdi'
sys.argv=['x',MOD,OS,'/dev/null']; sp=importlib.util.spec_from_file_location('c7',E+'/asap7/card7.py'); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
NG='/nix/store/mclawsglbgvysxshnl8rx09d1k7ld8bn-ngspice-45/bin/ngspice'
def go(dev,c,T,vs,body):
    p=dev[0]=='p'; s='-' if p else ''
    # body=='row': D=S=B. body=='rail': gate held at 0 (pmos) or 0.7 (nmos), row swept, body at the supply rail (pmos 0.7, nmos 0)
    d=f"t\n{m.lib(c)}\n.temp {T}\n"
    if body=='row': d+=f"vg g 0 dc 0 ac 1\nNx 0 g 0 0 {dev} l=20n nfin=100\n"
    else: d+=f"vg g 0 dc {0 if p else .7} ac {{acg}}\nvs s 0 dc 0 ac {{acs}}\nvb b 0 dc {.7 if p else 0}\nNx s g s b {dev} l=20n nfin=100\n".replace('{acg}','1' if body=='rail_g' else '0').replace('{acs}','0' if body=='rail_g' else '1')
    d+=f".control\npre_osdi {OS}\nset noaskquit\n"
    for v in vs:
        d+=(f"alter vg dc = {s}{v}\n" if body=='row' else f"alter vs dc = {v if p else round(.7-v,4)}\n")+"ac lin 1 1e9 1e9\nlet c=imag(-i(vg))/(2*3.14159265358979*1e9)\nprint c\n"
    d+="quit\n.endc\n.end\n"
    with tempfile.TemporaryDirectory() as t:
        open(t+'/a.sp','w').write(d); r=subprocess.run([NG,'-b','a.sp'],cwd=t,capture_output=True,text=True,timeout=250); o=r.stdout+r.stderr
    C=[abs(float(x))*1e15 for x in re.findall(r'^\s*c\s*=\s*([-+\d.eE]+)',o,re.M)]; assert len(C)==len(vs),o[-400:]; return np.array(C)
from scipy.interpolate import CubicSpline
J=json.load(open(E+'/moscap/cv7.json')); V=np.array(J['vs'])
for dev in ('pmos_slvt','nmos_slvt'):
    for c,T in (('TT',27),('SS',125),('SS',-40),('FF',125)):
        f=np.round(np.arange(.15,.8001,.01),3); C=go(dev,c,T,f,'row'); s=CubicSpline(V,J['data'][f'{dev}/{c}/{T}']['C_fF_per_100fins'])(f); k=f<=.7
        print(dev,c,T,'spline error max in .15..0.7: %.2f %%, in .25..0.7 %.2f %%; extrapolated to 0.75/0.80: %.2f %% / %.2f %%'%(100*np.abs(s/C-1)[k].max(),100*np.abs(s/C-1)[k&(f>=.25)].max(),100*(s/C-1)[f==.75][0],100*(s/C-1)[f==.8][0]))
        v=np.array([.2,.3,.4,.5,.6,.7]); cr=go(dev,c,T,v,'row'); cg=go(dev,c,T,v,'rail_g'); cs=go(dev,c,T,v,'rail_s'); print('   u',v,'C body=row',np.round(cr,2),'gate side, body=rail',np.round(cg,2),'row to line transfer',np.round(cs,2))
