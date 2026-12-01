"""floor.py eval of d01 and a10 at tt, ss/-40 and ff/-40 with this family's t_clk and energies (params.json). Writes results/floor_<view>_<corner>.json (raw floor.py output)."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, 'params.json')))
F = os.path.join(HERE, '..', 'phase1', 'floor.py')
for view, v in P['views'].items():
    for key, tag, temp in (('tt/27/1.8', 'tt27', 300.15), ('ss/-40/1.62', 'ssm40', 233.15), ('ff/-40/1.95', 'ffm40', 233.15)):
        c = v['corners'][key]
        prm = ','.join(f'{k}={x:.6g}' for k, x in c['params'].items())
        out = os.path.join(HERE, 'results', f'floor_{view}_{tag}.json')
        cmd = ['python3', F, 'eval', view, '--bits', '4,6,8', '--params', prm, '--temp', str(temp), '--json', out]
        print(' '.join(cmd), flush=True)
        subprocess.run(cmd, check=True, env=dict(os.environ, OMP_NUM_THREADS='1'))
