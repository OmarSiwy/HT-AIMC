"""Seed scatter of the 192 x 4 accuracy figure, at the final sizes of compare_c. usage: seeds.py OUT.json. Diagnostic only: the ranking keeps seed 0 (the brief's rule)."""
import json, os, re, subprocess, sys; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); import compare_c as X
from concurrent.futures import ThreadPoolExecutor
B = X.C.BASE; PH = os.path.abspath(os.path.join(H_, '..', '..', 'accuracy_floor')); res = {}
def one(a):
    nm, seg, H, cores, n, s = a; d = X.best(seg, H, cores, dict(B), n, 'sim', 'sim', 0, rs=(0.2,)); cl = d['C_line_fF']*1e-15; cf = B['cfix_frac']*cl; cu = (cl-cf)/seg/7-B['cw']/7
    o = subprocess.run([sys.executable, os.path.join(H_, 'pair_sar.py'), PH, 'x', str(seg), str(H), '1', str(d['sig_cmp_uV']/cores**.5), str(0.3*d['unit_uV']), f'cu={cu}', f'cw={B["cw"]}', f'cfix={cf}', f'ch={d["C_h_fF"]*1e-15}', f'vref={d["Vtop_mV"]*1e-3*32/31}', f'cores={cores}', 'scu=0.008', 'nl=0.36', 'gerr=0.003', 'nseq=192', 'draws=4', f'seed={s}'], capture_output=True, text=True, env={**os.environ, 'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1'}).stdout
    m = re.search(r'D ([+-][\d.]+) worst layer ([\d.]+)', o); return nm, n, s, float(m.group(1)), float(m.group(2))
X.PT['TT/27/0.7'] = X.points('TT/27/0.7')
J = [(nm, g, h, c, n, s) for nm, g, h, c, ns in (('pair', 64, 2, 1, (1.6, 1.8)), ('quad', 64, 4, 2, (1.8, 2.0))) for n in ns for s in range(4)]
with ThreadPoolExecutor(3) as ex:
    for nm, n, s, d, w in ex.map(one, J): res.setdefault(f'{nm} n={n}', []).append((s, d, w)); json.dump(res, open(sys.argv[1], 'w'), indent=1)
for k, v in res.items(): D = [x[1] for x in v]; m = sum(D)/4; print(k, 'D by seed', D, 'mean %.4f sd %.4f' % (m, (sum((x-m)**2 for x in D)/3)**.5), 'worst layer', [x[2] for x in v])
