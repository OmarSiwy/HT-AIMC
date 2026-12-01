"""Pinned corpus, trained networks (several training seeds), and the quantised network with a pluggable MVM backend.

The network code is sim/ml_model.py (imported, not copied). Only two things differ from it: the corpus is pinned
(corpus/sim/data/corpus.txt, built once from the Markdown under the VerA checkout's docs/, see corpus_source.json),
because ml_model.py's own source ../openfat does not exist here; and train() takes a seed, because ml_model.train
fixes it at 1 (seed 1 reproduces ml_model.train: same rng, same order).
"""
import hashlib, json, math, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
AIMC = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(AIMC, 'sim'))
import ml_model as M
M.ROOT = os.path.join(HERE, 'corpus')          # corpus() reads <ROOT>/sim/data/corpus.txt

SRC = '/home/omare/Documents/Projects/EDA-Tools/Simulator/VerA/docs'

def build_corpus():
    dst = os.path.join(HERE, 'corpus', 'sim', 'data', 'corpus.txt')
    if os.path.exists(dst):
        return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    files = sorted(os.path.join(d, f) for d, _, fs in os.walk(SRC) for f in fs if f.endswith('.md'))
    txt = ''.join(open(f, errors='ignore').read() + '\n' for f in files)
    open(dst, 'w').write(txt)
    json.dump(dict(source=SRC, files=len(files), chars=len(txt), sha256=hashlib.sha256(txt.encode()).hexdigest()),
              open(os.path.join(HERE, 'corpus_source.json'), 'w'), indent=1)

def train(tr, V, seed, steps=2600, B=64):
    """ml_model.train with a seed argument (seed 1 = ml_model.train)."""
    rng = np.random.default_rng(seed)
    P = M.init(V, rng)
    m = {k: np.zeros_like(v) for k, v in P.items()}
    v2 = {k: np.zeros_like(v) for k, v in P.items()}
    for s in range(1, steps + 1):
        lr = 3e-3 * min(1, s / 100) * (0.5 * (1 + math.cos(math.pi * s / steps)) * 0.95 + 0.05)
        tok, tgt = M.batch(tr, B, rng)
        _, G = M.backward(P, tok, tgt)
        for k in P:
            m[k] = 0.9 * m[k] + 0.1 * G[k]
            v2[k] = 0.99 * v2[k] + 0.01 * G[k] ** 2
            P[k] -= lr * (m[k] / (1 - 0.9 ** s)) / (np.sqrt(v2[k] / (1 - 0.99 ** s)) + 1e-8)
    return P

def params(seed):
    f = os.path.join(HERE, 'weights', f'seed{seed}.npz')
    if os.path.exists(f):
        return dict(np.load(f))
    tr, va, V = data()
    t = time.time()
    P = train(tr, V, seed)
    np.savez(f, **P)
    print(f'trained seed {seed} in {time.time() - t:.0f} s')
    return P

def data():
    build_corpus()
    return M.corpus()

if __name__ == '__main__':
    tr, va, V = data()
    print(len(tr), len(va), V)
    params(int(sys.argv[1]))
