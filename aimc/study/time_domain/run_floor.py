"""python3 run_floor.py PARAMS.json CORNER/T/V ENC BITS SEEDS NSEQ OUT.json : prints and runs the exact floor.py eval command for one derived point."""
import json, os, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent
pj, corner, enc, bits, seeds, nseq, out = sys.argv[1:]
p = json.load(open(H / pj))['views']['n03_tdac'][f'{corner}/{enc}']['params']
cmd = ['python3', 'floor.py', 'eval', 'n03_tdac', '--bits', bits, '--enc', enc, '--seeds', seeds, '--nseq', nseq,
       '--temp', str(float(corner.split('/')[1]) + 273.15), '--params', ','.join(f'{k}={v!r}' for k, v in p.items()), '--json', str(H / 'results' / out)]
print(' '.join(cmd), flush=True)
subprocess.run(cmd, cwd=H.parent / 'phase1', check=True, env={**os.environ, 'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1'})
