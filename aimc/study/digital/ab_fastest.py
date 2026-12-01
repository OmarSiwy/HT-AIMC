"""Power, exact-output check and fresh seeds (11..15) of the fastest native finalist of the density search. python3 ab_fastest.py -> results/ab_fastest.json"""
import os, sys, json, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ab, opt, opt_final as OF
def job(a):
    if a[0] == 'p':
        return ('p', OF.power(('native', list(a[1]), a[2], a[3], a[4])))
    return ('s', OF.one((tuple(a[1]), a[2], (a[3],), a[4])))
if __name__ == '__main__':
    import multiprocessing as mp
    F = ab.J('opt_final.json'); f = min((r for r in F if r['kind'] == 'native'), key=lambda r: r['t']['tt_25'])
    k = (f['cfg'], f['ncol'], f['tx'])
    jobs = [('p', *k, f['seed']['tt_25'])] + [('s', *k, s) for s in (11, 12, 13, 14, 15)] + [('s', *k, s) for s in (1, 2, 3, 4, 5)]
    with mp.Pool(3) as p:
        R = p.map(job, jobs, chunksize=1)
    pw = [x for t, x in R if t == 'p'][0]; seeds = {r['seed']: r for t, x in R if t == 's' for r in x}
    v = {}
    for nm, ss in (('seeds_1_5', (1, 2, 3, 4, 5)), ('fresh_11_15', (11, 12, 13, 14, 15))):
        T = [ab.tile('native', 5, 1, seeds[s]['col'], seeds[s]['ff'], seeds[s]['t'], {c: pw['e'][c]['col'] for c in ab.C6}, {c: pw['e'][c]['leak_nw'] for c in ab.C6}, {c: pw['e'][c]['clk_per_ff'] for c in ab.C6}) for s in ss]
        v[nm] = {c: {q: [st.median(t['v'][c][q] for t in T), min(t['v'][c][q] for t in T), max(t['v'][c][q] for t in T)] for q in ('A', 'B', 'tops_w', 't_vec')} for c in ab.C6}
        v[nm]['mm2'] = [t['mm2'] for t in T]
    json.dump(dict(cfg=f['cfg'], tx=f['tx'], checked=pw['checked'], hold=pw['hold_ns'], e=pw['e'], values=v), open(os.path.join(ab.RES, 'ab_fastest.json'), 'w'), indent=1)
    print(f['cfg'], f['tx'], 'checked', pw['checked'])
    for c in ('tt_25', 'ss_m40', 'ss_100', 'ff_m40', 'ff_100'):
        print(c, *('%s A %.1f (%.1f..%.1f) B %.1f (%.1f..%.1f) W %.2f |' % (n, *v[n][c]['A'], *v[n][c]['B'], v[n][c]['tops_w'][0]) for n in v))
