"""results/opt_table.md from opt_final / opt_fresh / opt_power / retime. python3 opt_table.py [iso]   (iso: rebuild the native winners with isolated-line wire C, results/opt_iso.json)"""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dflow as DF, opt, opt_final as OF
J, C6 = OF.J, opt.C6
PLL = 0.05e6                                             # um2, ASSUMED (no source in the kit): clock generator, 0.03 % of the tile
W = OF.winners(1); FR = J('opt_fresh.json'); PW = J('opt_power.json')
key = OF.key
if __name__ == '__main__' and len(sys.argv) > 1:
    out, done = [], set()
    for (k, c), rr in W.items():
        r = rr[0]
        if k != 'native' or key(r) in done:
            continue
        done.add(key(r))
        d = [q for q in opt.design('fi', tuple(r['cfg']), r['seed'][c], r['ncol'], (0, r['tx']) if r['tx'] else (0,)) if q[0] == r['tx']][0][4]
        old = DF.C_UM; dense = {x: d.period(x)['t_clk'] for x in C6}; ar = opt.area_total(d)
        DF.C_UM = DF.m2['magic_iso']['c_total_aF_per_um'] * 1e-6
        iso = {x: d.period(x)['t_clk'] for x in C6}; DF.C_UM = old
        sd, si = opt.score('native', r['cfg'][0], ar, dense, r['ncol'])[1], {x: 131.072 / (opt.PASSES[r['cfg'][0]] * iso[x]) / opt.inclusive('native', r['cfg'][0], ar, dense, r['ncol'])['total'] * 1e6 for x in C6}
        out.append(dict(cfg=r['cfg'], ncol=r['ncol'], tx=r['tx'], dense=sd, iso=si)); print(r['cfg'], {x: (round(sd[x], 3), round(si[x], 3)) for x in C6}, flush=True)
    json.dump(out, open(os.path.join(opt.RES, 'opt_iso.json'), 'w'), indent=1); sys.exit()
def powr(r, kind, c):
    q = [p for p in PW if p['kind'] == kind and key(p) == key(r)]
    if not q:
        return None
    e, P, I = q[0]['e'][c], opt.PASSES[r['cfg'][0]], opt.score(kind, r['cfg'][0], r['lines'][c]['columns'] / 1024, r['t'], r['ncol'])[0]
    sm = I['small']; nff = 256 * (3 * sm['add']['ff'] + (1 if kind == 'native' else 4) * sm['oq']['ff'] + (sm['acc']['ff'] if sm['acc'] else (sm['add']['ff'] if P > 1 else 0)))
    nff += I['lines']['est_input_tree'] * DF.DENSITY / opt.cell('dfxtp_1') + I['lines']['est_output_deskew'] * DF.DENSITY / opt.cell('dfxtp_1')
    ev = P * (1024 * e['col'] + nff * e['clk_per_ff'] * 1.35) * 1e-15                    # blocks and estimated registers: clock energy per flop x 1.35 (the columns' own total / clock ratio): ESTIMATE
    tv = P * r['t'][c] * 1e-9
    return 131072 / (ev + 1024 * e['leak_nw'] * 1e-9 * tv) / 1e12, ev * 1e9
L = ['| kind | corner | TOPS/mm2 median (min..max of 5 seeds) | fresh seeds 11..15 | config | t_vec ns | TOPS | inclusive mm2 | bare columns mm2 | TOPS/W |', '|---|---|---|---|---|---|---|---|---|---|']
for (k, c), rr in W.items():
    r = rr[0]; P = opt.PASSES[r['cfg'][0]]; f = [x for x in FR if x['kind'] == k and key(x) == key(r)]; w = powr(r, k, c); mm = r['mm2'][c] + PLL / 1e6
    L.append('| %s | %s | %.3f (%.3f..%.3f) | %s | bx %d %s %s lvl %d fa %s tx %s ncol %d | %.2f | %.1f | %.1f | %.1f | %s |' % (k, c, r['median'][c] * r['mm2'][c] / mm, r['lo'][c], r['hi'][c], '%.3f' % f[0]['median'][c] if f else '-',
             r['cfg'][0], r['cfg'][1], r['cfg'][2], r['cfg'][3], r['cfg'][4], r['tx'], r['ncol'], P * r['t'][c], 131.072 / (P * r['t'][c]), mm, r['lines'][c]['columns'] / 1e6, '%.2f' % w[0] if w else '-'))
L += ['', 'Each native winner at every corner (one netlist, sized at ss/-40; 5-seed medians):', '', '| config | ' + ' | '.join(C6) + ' |', '|---|' + '---|' * len(C6)]
seen = []
for (k, c), rr in W.items():
    if k == 'native' and key(rr[0]) not in seen:
        seen.append(key(rr[0])); r = rr[0]; L.append('| bx %d %s %s lvl %d fa %s tx %s | ' % (*r['cfg'][:5], r['tx']) + ' | '.join('%.3f' % r['median'][x] for x in C6) + ' |')
L += ['', 'Inclusive area, um2 (mm2 in brackets), winner of each corner:', '', '| AREA.md line | status | ' + ' | '.join(f'native {c}' for c in ('tt_25', 'ss_m40', 'ss_100', 'ff_m40', 'ff_100')) + ' | d01 tt_25 |', '|---|---|---|---|---|---|---|---|']
sel = [('native', c) for c in ('tt_25', 'ss_m40', 'ss_100', 'ff_m40', 'ff_100')] + [('d01', 'tt_25')]
lat = 65536 * 4 * opt.cell('dlxtp_1') / DF.DENSITY
g = lambda f: ' | '.join('%.2f' % (f(W[s][0]['lines'][s[1]]) / 1e6) for s in sel)
L += ['| 1 weight storage (4 x dlxtp_1 per weight, 85.8 um2 placed) | included in columns | ' + g(lambda l: lat) + ' |', '| 1 weight write (word and data line repeaters) | estimated (buf counts) | ' + g(lambda l: l['est_weight_write']) + ' |',
      '| 2, 3, 4 multipliers, x registers and forwarding, trees, column clock tree | included | ' + g(lambda l: l['columns'] - lat) + ' |', '| 3 input distribution tree | estimated | ' + g(lambda l: l['est_input_tree']) + ' |',
      '| 4, 5 output: shift, round, saturate (power-of-two range, programmable 0..7) | included | ' + g(lambda l: l['output_round_shift_saturate']) + ' |', '| 6 block adders (3 per column, pipelined) | included | ' + g(lambda l: l['block_adders']) + ' |',
      '| 6 pass recombination | included (none for 1 pass) | ' + g(lambda l: l['pass_recombination']) + ' |', '| 7 output deskew (columns are 1 clock apart within 16) | estimated | ' + g(lambda l: l['est_output_deskew']) + ' |',
      '| 7 top clock distribution | estimated | ' + g(lambda l: l['est_top_clock']) + ' |', '| 7 clock generator | ASSUMED 0.05 mm2 | ' + g(lambda l: PLL) + ' |', '| 8 density | 0.70 everywhere, tap cells and decap inside the 0.30 | ' + ' | '.join('-' for _ in sel) + ' |',
      '| total | | ' + ' | '.join('%.1f' % (W[s][0]['mm2'][s[1]] + PLL / 1e6) for s in sel) + ' |']
L += ['', 'First-report designs, corrected (all endpoints timed, resized, same inclusive area rule, 5-seed median by ss/-40):', '', '| design | tt_25 | ss_m40 | ss_100 | ff_m40 | ff_100 |', '|---|---|---|---|---|---|']
for r in J('retime.json'):
    if r['name'].startswith('a10'):
        continue
    kind, bx = ('native', 5) if r['name'].startswith('native') else ('d01', 3)
    s = opt.score(kind, bx, r['resized_area'], r['resized'])[1]
    L.append('| %s | ' % r['name'] + (' | '.join('%.3f' % s[c] for c in ('tt_25', 'ss_m40', 'ss_100', 'ff_m40', 'ff_100')) if s else 'output unit cannot keep up') + ' |')
open(os.path.join(opt.RES, 'opt_table.md'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
