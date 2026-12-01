"""results/ab_table.md and ab_values.json: values A and B and TOPS/W of every row at every corner (study/AREA.md). python3 ab_table.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ab, opt
import opt_final as OF
J, C6 = ab.J, ab.C6
CC = ('tt_25', 'ss_m40', 'ss_100', 'ff_m40', 'ff_100')
raw, PW, D = J('ab_seeds.json'), {p['tag']: p for p in J('ab_power.json')}, {r['name']: r for r in J('derived.json')['designs']}
rows = []
def first(name, P, pk, label):
    """a first-report architecture, resized with every endpoint timed: 5 seeds, the seed with the median B at each corner"""
    r, p = D[name], PW[pk]
    T = [ab.tile(r['kind'], r['bx'], P, x['col'], x['ff'], x['t'], p['e'], p['leak'], p['clk_ff']) for x in raw if x['name'] == name]
    out = {}
    for c in C6:
        s = sorted(T, key=lambda q: q['v'][c]['B']); m = s[2]
        out[c] = dict(m['v'][c], mm2=m['mm2'], B_range=[s[0]['v'][c]['B'], s[-1]['v'][c]['B']], limited=c in m['limited_by_block'])
    rows.append(dict(row=label, kind=r['kind'], cfg=r['cfg'], v=out, lines=sorted(T, key=lambda q: q['v']['tt_25']['B'])[2]['lines'], seeds=5))
first('native_fast', 1, 'native_fast', 'native_fast (best for A)')
first('native_dense', 1, 'native_dense', 'native_dense'); first('native_cool', 1, 'native_cool', 'native_cool')
for n in ('fast', 'dense', 'cool'):
    first('d01_' + n, 2, 'd01_' + n, 'd01_' + n)
for n in ('fast', 'mac', 'dense'):
    first('a10_' + n, 4, f'a10_{n}|split', f'a10_{n} split, 4 passes (valid as synthesised)')
for n in ('fast', 'mac', 'dense'):
    first('a10_' + n, 2, 'a10_' + n, f'a10_{n} off, 2 passes (NOT valid as synthesised: needs the bias constant)')
OP = J('opt_power.json')
def dens(r, kind, label):
    p = [q for q in OP if q['kind'] == kind and OF.key(q) == OF.key(r)]
    out, ln = {}, None
    for c in C6:
        col = r['lines'][c]['columns'] / 1024
        e = p[0]['e'] if p else None
        T = ab.tile(kind, r['cfg'][0], opt.PASSES[r['cfg'][0]], col, 0, r['t'], {k: e[k]['col'] for k in C6} if e else None, {k: e[k]['leak_nw'] for k in C6} if e else None, {k: e[k]['clk_per_ff'] for k in C6} if e else None)
        out[c] = dict(T['v'][c], mm2=T['mm2'], limited=c in T['limited_by_block'])
        ln = ln or T['lines']
    rows.append(dict(row=label, kind=kind, cfg=r['cfg'], v=out, lines=ln, seeds=5))
name = lambda r: 'bx %d %s lvl %d fa %s tx %s%s' % (r['cfg'][0], r['cfg'][2], r['cfg'][3], r['cfg'][4], r['tx'], '' if r['ncol'] == 1 else ' ncol %d' % r['ncol'])
F, done = J('opt_final.json'), set()
for kind in ('native', 'd01'):
    for c in C6:
        for r in sorted((r for r in F if r['kind'] == kind), key=lambda r: -r['median'][c])[:1]:
            if (kind, OF.key(r)) not in done:
                done.add((kind, OF.key(r))); dens(r, kind, f'{kind} density: {name(r)}')
f = min((r for r in F if r['kind'] == 'native'), key=lambda r: r['t']['tt_25'])
if ('native', OF.key(f)) not in done:
    dens(f, 'native', f'native fastest finalist of the density search: {name(f)}')
json.dump(rows, open(os.path.join(ab.RES, 'ab_values.json'), 'w'), indent=1)
best = {(k, c): max((r for r in rows if r['kind'] == 'native' and 'NOT' not in r['row']), key=lambda r: r['v'][c][k])['row'] for k in 'AB' for c in CC}
L = ['A = TOPS at 256 x 256; B = TOPS/mm2 x 100 mm2 (inclusive area); W = TOPS/W (column energy simulated, liberty; blocks at 0.5 activity, estimated registers by flop count). * = the clock is set by an output unit or adder, not by the column.', '',
     '| row | mm2 (tt) | ' + ' | '.join(f'{c} A / B / W' for c in CC) + ' |', '|---|---|' + '---|' * len(CC)]
for r in rows:
    L.append('| %s | %.1f | ' % (r['row'], r['v']['tt_25']['mm2']) + ' | '.join('%.1f%s / %.1f / %s' % (r['v'][c]['A'], '*' if r['v'][c]['limited'] else '', r['v'][c]['B'], '%.2f' % r['v'][c]['tops_w'] if 'tops_w' in r['v'][c] else '-') for c in CC) + ' |')
L += ['', 'Best row for A: ' + '; '.join(f'{c}: {best["A", c]}' for c in CC), '', 'Best row for B: ' + '; '.join(f'{c}: {best["B", c]}' for c in CC), '',
      'Area lines of native_fast (mm2): ' + ', '.join('%s %.2f' % (k, v / 1e6) for k, v in rows[0]['lines'].items())]
open(os.path.join(ab.RES, 'ab_table.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
