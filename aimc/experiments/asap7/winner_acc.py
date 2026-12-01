"""Full-budget accuracy of the ASAP7 winner (pair of 64-row lines, one pass), with stress cases. usage: winner_acc.py PHASE1_DIR  -> winner_acc.json"""
import json, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); d = json.load(open(os.path.join(H, 'compare7.json')))['variants']['pair 64x2']['calibrated']; P = sys.argv[1]
cl = d['C_line_fF']*1e-15; cfix = 0.06*cl; cu = (cl-cfix)/64/7-4e-15/7; base = dict(cu=cu, cw=4e-15, cfix=cfix, ch=d['C_h_fF']*1e-15, vref=d['Vtop_mV']*1e-3*32/31, scu=0.008, nl=0.36, gerr=0.003, nseq=192, draws=4); cmp_, osv = d['sig_cmp_uV'], 0.3*d['unit_uV']
CASES = (('base', {}, 1.0, 1.0), ('all noise +25 %', dict(nscale=1.25), 1.0, 1.0), ('offset x3', {}, 1.0, 3.0), ('unit mismatch 3 %', dict(scu=0.03), 1, 1), ('capacitor slope 1.0/V', dict(nl=1.0), 1, 1), ('line gain error 1 %', dict(gerr=0.01), 1, 1), ('C_h -20 %', dict(ch=d['C_h_fF']*0.8e-15), 1, 1), ('27 C', dict(T=300.15), 1, 1))
def run(c):
    n, kw, kc, ko = c; a = {**base, **kw}; o = subprocess.run([sys.executable, os.path.join(H, '..', 'charge_cell', 'pair.py'), P, n.replace(' ', '_').replace('%', 'pc'), '64', '2', '1', str(cmp_*kc), str(osv*ko)]+[f'{k}={v}' for k, v in a.items()], capture_output=True, text=True, env={**os.environ, 'OMP_NUM_THREADS': '1'}); m = re.search(r'D ([+-][\d.]+) worst layer ([\d.]+)', o.stdout); return n, (float(m.group(1)), float(m.group(2))) if m else o.stderr[-200:]
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(8) as ex: res = dict(ex.map(run, CASES))
json.dump(dict(sizes={k: d[k] for k in ('C_line_fF', 'C_h_fF', 'C_int_fF', 'Vtop_mV', 'unit_uV', 'sig_cmp_uV', 'n')}, results=res), open(os.path.join(H, 'winner_acc.json'), 'w'), indent=1)
for k, v in res.items(): print(f'{k:24s}', v)
