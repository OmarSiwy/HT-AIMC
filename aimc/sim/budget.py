"""Error budget per tile (Lesson 4: neutralise one effect per run).
Effect parameters are found automatically: every parameter whose default differs
between the typical build and the -D AIMC_IDEAL build. Contribution of an effect
= sqrt(excess_all^2 - excess_without^2), in output LSB rms."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from run_mirror import tile, monte_carlo, ARCHS, ROOT
from vamini import Exec

out = {}
for a in ARCHS:
    mt, _ = tile(a, False)
    mi, _ = tile(a, True)
    et, ei = Exec(mt), Exec(mi)
    eff = {d.name: ei.env[d.name] for d in mt.decls.values()
           if d.typ.startswith('param') and et.env[d.name] != ei.env[d.name]}
    base = monte_carlo(a, nseed=6, nvec=20)['excess_lsb']
    rows = {}
    for p, neutral in eff.items():
        ex = monte_carlo(a, nseed=6, nvec=20, params={p: neutral})['excess_lsb']
        rows[p] = math.sqrt(max(base * base - ex * ex, 0.0))
    out[a] = dict(excess=base, effects=dict(sorted(rows.items(), key=lambda kv: -kv[1])))
    top = ', '.join(f'{k} {v:.2f}' for k, v in list(out[a]['effects'].items())[:4])
    print(f'{a:16s} excess {base:.2f} LSB  top: {top}')
json.dump(out, open(os.path.join(ROOT, 'sim', 'results', 'budget.json'), 'w'), indent=1)
