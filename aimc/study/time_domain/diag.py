"""Diagnostic only (never a result): which derived parameter sets the loss. One parameter neutralised at a time at tt/27/1.8, design A, split, 6 bit."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
H = Path(__file__).resolve().parent
p = json.load(open(H / 'params.json'))['views']['n03_tdac']['tt/27/1.8/split']['params']
def go(it):
    k, v = it
    q = {**p, k: v}
    out = H / f'results/diag_{k}.json'
    subprocess.run(['python3', 'floor.py', 'eval', 'n03_tdac', '--bits', '6', '--enc', 'split', '--seeds', '1,2', '--temp', '300.15', '--params',
                    ','.join(f'{a}={b!r}' for a, b in q.items()), '--json', str(out)], cwd=H.parent / 'phase1', check=True, capture_output=True,
                   env={**os.environ, 'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1'})
    r = json.load(open(out))['bits']['6']['best']
    print(f"{k} {p[k]:.4g} -> {v}: D {r['d_loss']:+.4f} snr_min {r['snr_min']:.1f} pool {r['snr_pool']:.1f}", flush=True)
with ThreadPoolExecutor(3) as ex:
    list(ex.map(go, [('kn', 0.0), ('sigma_tl', 0.0), ('sigma_tdc', 0.0), ('sigma_j', 0.0)]))
