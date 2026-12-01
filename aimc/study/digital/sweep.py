"""Design-space sweep at one K (default 64) for one word format. python3 sweep.py BX K OUT.json [n_workers]. Every row: synthesis at tt with abc target D, sizing at ss_m40."""
import sys, json, os, itertools, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dflow as flow, gen
# BX = 4 runs the a10 column (K = NR = 16) instead
bx, K, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
nw = int(sys.argv[4]) if len(sys.argv) > 4 else 3
SEG = {1: 2, 2: 4, 3: 6, 4: 8, 0: None}
CFG = [(s, m, l, f, D) for s, m in (('csa', 'heap'), ('csa', 'cs2'), ('csa', 'cpa')) for l in (1, 2, 3, 4, 0) for f in (None, True) for D in (300, 900)]
SA = [('sa', v, 0, None, D) for v in ('mac', 'reg', 'cs') for D in (300, 900)]
CFG += [('rca', 'cpa', l, False, D) for l in (1, 2, 3, 0) for D in (300, 900)]
def one(c):
    s, m, l, f, D = c
    try:
        if s == 'sa':
            (txt, ow), st, xf = gen.sa_column(K, m), 0, 4
        else:
            (txt, ow, st), xf = gen.column(K, bx, 3, s, m, l, f, cpaseg=SEG[l]), bx + 1
        d = flow.Design(f'sw{bx}', txt, 'col', K, bx, D, xfield=xf)
        r = d.report(('tt_25', 'ss_m40', 'ff_m40'))
        r.update(style=s, mult=m, lvl=l, fa=str(f), D=D, stages=st, K=K, bx=bx)
    except Exception as e:
        r = dict(style=s, mult=m, lvl=l, fa=str(f), D=D, error=repr(e))
    return r
if bx == 4:
    CFG = SA
if __name__ == '__main__':
    import multiprocessing as mp
    with mp.Pool(nw) as p:
        res = p.map(one, CFG, chunksize=1)
    json.dump(res, open(out, 'w'), indent=1)
    for r in sorted((r for r in res if 'error' not in r), key=lambda r: r['ss_m40']):
        print('%-4s %-4s lvl %d fa %-5s D %-4d st %2d a/MAC %5.0f ff %5d tt %.2f ss %.2f ff %.2f' % (r['style'], r['mult'], r['lvl'], r['fa'], r['D'], r['stages'], r['area_mac'], r['ff'], r['tt_25'], r['ss_m40'], r['ff_m40']))
    print([r for r in res if 'error' in r][:3])
