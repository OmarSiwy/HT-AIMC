"""Sampling error of D: the same view, same tile seed, same network, different validation-token draws. b = 6 and 4, nseq 48 and 192.
 -> results/sampling.json  (exact loss and tile loss on the SAME tokens, so D is paired)"""
import json, os, statistics as st
import numpy as np
import floor as F
n = F.Net(1)
out = {}
for view, enc, nseq, seeds in (('d01_dig_tree', None, 48, 12), ('d01_dig_tree', None, 192, 6), ('c01_tall_seg', None, 48, 12),
                               ('a10_sa_ref', 'off', 48, 12), ('n01_ascpa', 'split', 48, 8)):
    for b in ((4, 6) if view == 'd01_dig_tree' else (6,)):
        d = []
        for ts in range(5, 5 + seeds):
            n.tokens = lambda k, rng_seed=5, _ts=ts: F.M.batch(n.va, k, np.random.default_rng(_ts))
            ex = F.evaluate(n, view, None, b, enc or 'off', F.native_nr(view), nseq, 1, backend='exact')['loss']
            r = F.evaluate(n, view, {}, b, enc, F.native_nr(view), nseq, 1)['loss']
            d.append(r - ex)
        out[f'{view}_b{b}_n{nseq}'] = dict(d=[float(x) for x in d], mean=st.mean(d), sd=st.stdev(d))
        print(view, 'b', b, 'nseq', nseq, 'D mean %.4f sd %.4f over %d token draws, min %.4f max %.4f' % (st.mean(d), st.stdev(d), len(d), min(d), max(d)), flush=True)
json.dump(out, open(os.path.join(F.HERE, 'results', 'sampling.json'), 'w'), indent=1)
