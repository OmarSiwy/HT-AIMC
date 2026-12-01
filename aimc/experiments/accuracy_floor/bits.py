"""Deliverable 3: the activation-bit decision over training seeds and analog-noise seeds.

For each training seed (network initialisation + batch order) and each activation width b in {4, 5, 6, 8}:
  exact     INT4 weights, INTb activations, exact integer arithmetic (tile-free)
  analog    same, with the c01 closed-form noise/ADC of sim/ml_model.py Hardware (kT/C, comparator, 8-bit +-4 sigma ADC),
            evaluated with several noise seeds
All on the same 512 validation sequences (seed 5), loss against the float network of the same training seed.
Cannot vary (stated): the model (2 layers, d 64), the corpus and the validation split, the training text order other
than by the seed, the data order in evaluation.
"""
import json, math, os, sys
import numpy as np
import net
from net import M
from floor import quant_x, Net

HERE = os.path.dirname(os.path.abspath(__file__))
NSEQ, BATCH = 512, 64
BITS = (4, 5, 6, 8)
NOISE = (3, 4, 5)

def loss_of(P, toks, tgt, lin):
    nll = 0.0
    for i in range(0, NSEQ, BATCH):
        lg, _ = M.forward(P, toks[i:i + BATCH], lin=lin)
        nll += M.loss_fn(lg, tgt[i:i + BATCH])[0] * len(toks[i:i + BATCH]) / NSEQ
    return float(nll)

def exact_lin(P, b):
    qs = {k: M.quant_w(P[k], 'int4')[1] for k in P if k not in ('E', 'P')}
    qm = {}
    for k in qs:
        Wq, fs = M.quant_w(P[k], 'int4')
        qm[k] = (np.rint(Wq / fs[None, :] * 7), fs)
    def lin(name, X, W):
        shp = X.shape
        X2 = X.reshape(-1, shp[-1])
        c, fs, n = quant_x(X2, b)
        m, wfs = qm[name]
        return ((c @ m) * (fs / n) * (wfs[None, :] / 7.0)).reshape(shp[:-1] + (W.shape[1],))
    return lin

def run(seed):
    n = Net(seed)
    toks, tgt = n.tokens(NSEQ)
    out = dict(train_seed=seed)
    out['float'] = loss_of(n.P, toks, tgt, None)
    for b in BITS:
        out[f'exact_{b}'] = loss_of(n.P, toks, tgt, exact_lin(n.P, b))
        for ns in NOISE:
            hw = M.Hardware(w='int4', x=f'int{b}', analog=True, seed=ns)
            out[f'analog_{b}_s{ns}'] = loss_of(n.P, toks, tgt, hw)
    json.dump(out, open(os.path.join(HERE, 'results', f'bits_seed{seed}.json'), 'w'), indent=1)
    print(json.dumps(out))

if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
    run(int(sys.argv[1]))
