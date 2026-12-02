"""On-resistance per fin pair (one n fin, one p fin) of a row-switch T-gate against the level it passes, three corners, rvt and slvt. compare7 uses ronn || ronp of card7 (source at the rail). -> tgate.json. [sim]
10 mV drop across the switch, body at the rails."""
import importlib.util, json, os, re, subprocess, sys, tempfile
E_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); MOD, OSDI = os.path.expanduser('~/pdks/asap7_pdk_r1p7/models/hspice'), '/nix/store/w0z7nrbnj1f04qkk9kkig8r1s6ibfjaz-bsimcmg-osdi/bsimcmg.osdi'; NG = '/nix/store/mclawsglbgvysxshnl8rx09d1k7ld8bn-ngspice-45/bin/ngspice'
sys.argv = ['x', MOD, OSDI, '/dev/null']; sp = importlib.util.spec_from_file_location('c7', os.path.join(E_, 'asap7', 'card7.py')); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
def r(c, T, vd, dev, lv):
    d = f"t\n{m.lib(c)}\n.temp {T}\nvdd vdd 0 {vd}\nvl l 0 0\nvr r 0 0\nNn r vdd l 0 nmos_{dev} l=20n nfin=1\nNp r 0 l vdd pmos_{dev} l=20n nfin=1\n.control\npre_osdi {OSDI}\nset noaskquit\n"
    for v in lv: d += f"alter vl dc = {v-.005}\nalter vr dc = {v+.005}\nop\nlet rr=0.01/abs(i(vr))\nprint rr\n"
    with tempfile.TemporaryDirectory() as t:
        open(t+'/a.sp', 'w').write(d+"quit\n.endc\n.end\n"); o = subprocess.run([NG, '-b', 'a.sp'], cwd=t, capture_output=True, text=True, timeout=200); o = o.stdout+o.stderr
    R = [float(x) for x in re.findall(r'^\s*rr\s*=\s*([-+\d.eE]+)', o, re.M)]; assert len(R) == len(lv), o[-400:]; return R
card = json.load(open(os.path.join(E_, 'asap7', 'card7.json')))['data']; out = {}
for k in ('TT/27/0.7', 'SS/-40/0.63', 'FF/125/0.77'):
    c, T, vd = k.split('/'); vd = float(vd); lv = [round(.05*i, 2) for i in range(int(round(vd/.05))+1) if .05*i <= vd-.004]; base = 1/(1/card[k]['ronn']+1/card[k]['ronp'])
    for dev in ('rvt', 'slvt'): R = r(c, T, vd, dev, [max(.006, x) for x in lv]); out[f'{k}/{dev}'] = dict(levels=lv, ohm=R, card_ohm=base); print(k, dev, 'card', round(base), dict(zip(lv, [round(x) for x in R])))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tgate.json'), 'w'), indent=1)
