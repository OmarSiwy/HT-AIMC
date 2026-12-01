"""Correction of the first two reports: every reported design, same generator, netlist and 5 placement seeds, sized and timed with ALL register endpoints (x forwarding, column output).
python3 retime.py OUT.json. 'old_sized' = the reported sizes re-timed (what the reported design really needs); 'resized' = sized again with the endpoints (5-seed median by ss/-40)."""
import os, sys, json, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dflow as DF, gen
SEG = {1: 2, 2: 4, 3: 6, 4: 8, 0: None}; FA = {'None': None, 'True': True, 'False': False}
def one(a):
    r, seed = a
    s, m, l, f, Dp = r['cfg']
    txt = gen.sa_column(r['K'], m)[0] if s == 'sa' else gen.column(r['K'], r['bx'], 3, s, m, int(l), FA[f], cpaseg=SEG[int(l)])[0]
    k = dict(xfield=r['bx'] + 1 if s != 'sa' else 4)
    out = dict(name=r['name'], seed=seed)
    if seed == r['seed_used']:
        d = DF.Design('fin_' + r['name'], txt, 'col', r['K'], r['bx'], int(Dp), seed=seed, **k)
        assert abs(d.period('ss_m40')['t_clk'] - r['corners']['ss_m40']['t_clk']) < 1e-9, 'old row not reproduced: the opt-in mode changed the default path'
        d.ends_on = True
        out['old_sized'] = {c: d.period(c)['t_clk'] for c in DF.CORNERS}
    d = DF.Design('fin_' + r['name'], txt, 'col', r['K'], r['bx'], int(Dp), seed=seed, ends=True, **k)
    ck = DF.clock_tree(d.nff, d.nl.area, DF.lib('tt_25'), d.density)
    out.update(t={c: d.period(c)['t_clk'] for c in DF.CORNERS}, area_total=(d.nl.area + ck['area']) / d.density)
    return out
if __name__ == '__main__':
    import multiprocessing as mp
    R = json.load(open(os.path.join(DF.HERE, 'results', 'derived.json')))['designs']
    with mp.Pool(3) as p:
        O = p.map(one, [(r, s) for r in R for s in (1, 2, 3, 4, 5)], chunksize=1)
    res = []
    for r in R:
        o = sorted((x for x in O if x['name'] == r['name']), key=lambda x: x['t']['ss_m40'])
        m = o[2]
        res.append(dict(name=r['name'], reported={c: v['t_clk'] for c, v in r['corners'].items()}, reported_area=r['area_total'], old_sized=[x['old_sized'] for x in o if 'old_sized' in x][0],
                        resized=m['t'], resized_area=m['area_total'], seed=m['seed'], spread_ss=[x['t']['ss_m40'] for x in o]))
        q = res[-1]
        print('%-12s' % q['name'], ' '.join('%s rep %.2f old-sized %.2f resized %.2f |' % (c, q['reported'][c], q['old_sized'][c], q['resized'][c]) for c in ('tt_25', 'ss_m40', 'ff_m40')), 'area %.0f -> %.0f' % (q['reported_area'], q['resized_area']), flush=True)
    json.dump(res, open(sys.argv[1], 'w'), indent=1)
