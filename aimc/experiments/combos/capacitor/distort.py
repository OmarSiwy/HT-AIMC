"""Noise-free capacitor error in the network, all nine corners: SNR of the worst layer that the capacitor alone allows, against the window. -> distort.json. Sized at c06's ratios (C_h 0.2 of C_line, loaded); no noise, no quantiser, no mismatch."""
import itertools, json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tile
TOP = float(os.environ.get('TOP', '0.70')); NAME = 'distort.json' if TOP == 0.70 else 'distort_top%.2f.json' % TOP; BASES = ('hi', 'lo') if TOP == 0.70 else ('hi',)      # TOP: highest level (the slow supply is 0.63 V; a level cannot exceed it)
def vtop(W, ymax=8.0, eta=0.76): return W/(1+256*ymax*eta/(49*64*math.sqrt(2)))
def job(a):
    dev, W, base, tab, cor = a; o = dict(top=TOP, dev=dev, W=W, base=base, tab=tab, cor=cor, Vtop=vtop(W), cu=18.421e-15, cfix=0.543e-12, ch=1.81e-12, cmp=0, osv=0, noise=0, scu=0.0, nseq=96, draws=1)
    r = tile.run(o); l = tile.level_residual(o); return dict(dev=dev, W=W, base=base, tab=tab, cor=cor, **{k: float(v) for k, v in {**r, **l}.items()})
if __name__ == '__main__':
    J = list(itertools.product(('pmos_slvt', 'nmos_slvt'), (0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50), BASES, ('TT27', 'die'), tile.CORN))
    with ProcessPoolExecutor(5) as ex: R = list(ex.map(job, J, chunksize=2))
    json.dump(R, open(os.path.join(tile.H_, NAME), 'w'), indent=0)
    for dev, W, base, tab in itertools.product(('pmos_slvt', 'nmos_slvt'), (0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50), BASES, ('TT27', 'die')):
        s = [x for x in R if (x['dev'], x['W'], x['base'], x['tab']) == (dev, W, base, tab)]; w = min(s, key=lambda x: x['worst_dB']); m = max(s, key=lambda x: x['D'])
        print(dev, 'W', W, base, tab, 'worst %.1f dB at %s | D max %+.4f at %s | level err max %.2f codes | gain dev %+.1f..%+.1f %% | slope hi/lo at worst %.2f/%.2f per V | C lo/hi %.2f' % (w['worst_dB'], w['cor'], m['D'], m['cor'], max(x['max_code_err'] for x in s), 100*min(x['gain_dev'] for x in s), 100*max(x['gain_dev'] for x in s), max(abs(x['slope_hi']) for x in s), max(abs(x['slope_lo']) for x in s), min(x['C_ratio_lo_hi'] for x in s)))
