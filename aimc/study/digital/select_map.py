"""Mapping selection under the frozen rows (lead's instruction: floor.py `best` ignores snr_layer_min_6b). A mapping is valid at D <= 0.04, clip <= 0.016, worst layer SNR >= 26.1 dB;
the fastest valid one is picked. Two a10 hardware cases: the output unit as synthesised (shift-only) and with the rounding-bias constant (NOT synthesised). python3 select_map.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); R = lambda f: json.load(open(os.path.join(H, 'results', f)))
ok = lambda D, clip, snr: D <= 0.04 and clip <= 0.016 and snr >= 26.1
OPS = 2 * 256 * 256 / 1e12
P = json.load(open(os.path.join(H, 'params.json')))
C = {'tt27': 'tt/27/1.8', 'ssm40': 'ss/-40/1.62', 'ffm40': 'ff/-40/1.95', 'ff100': 'ff/125/1.95 (energy and leakage; liberty ff/100/1.95)'}
tclk = {v: {c: P['views'][v]['corners'][k]['params']['t_clk'] for c, k in C.items()} for v in P['views']}
out = []
def add(view, c, b, case, src, rows):
    good = [r for r in rows if r['ok']]
    sel = min(good, key=lambda r: r['t_vec']) if good else None
    for r in rows:
        r.update(view=view, corner=c, bits=b, case=case, source=src, selected=r is sel); out.append(r)
def row(enc, D, clip, snr, passes, t):
    tv = passes * t
    return dict(enc=enc, D=D, clip=clip, snr_min=snr, passes=passes, t_vec=tv, tops=OPS / tv, ok=ok(D, clip, snr))
for v in tclk:                                                     # floor.py eval, real-valued LSB, 2 seeds x 48 sequences: `mappings`, never `best`
    for c in ('tt27', 'ssm40', 'ffm40'):
        J = R(f'floor_{v}_{c}.json')['bits']
        for b in ('4', '6', '8'):
            add(v, c, int(b), 'real LSB (multiplier not in area)', f'floor_{v}_{c}.json', [row(m['enc'], m['d_loss'], m['clip'], m['snr_min'], m['passes'], tclk[v][c]) for m in J[b]['mappings']])
B = R('bias_test.json')                                            # hardware output unit, 6 bit, 4 draws x 192; codes do not depend on the corner
for v in tclk:
    for mode, case in (('pow2', 'shift-only, as synthesised'), ('pow2_debias', 'shift-only + bias constant, NOT synthesised')):
        q = [x for x in B if x['view'] == v and x['mode'] == mode]
        for c in C:
            add(v, c, 6, case, 'bias_test.json', [row(x['enc'], x['D'], x['clip'], x['snr_min'], x['passes'], tclk[v][c]) for x in q])
json.dump(out, open(os.path.join(H, 'results', 'selection.json'), 'w'), indent=1)
assert all(sum(r['selected'] for r in out if (r['view'], r['corner'], r['bits'], r['case']) == k) <= 1 for k in {(r['view'], r['corner'], r['bits'], r['case']) for r in out})
for r in out:
    if r['bits'] == 6:
        print(f"{r['view']:13s} {r['corner']:6s} {r['case']:44s} {str(r['enc']):6s} p{r['passes']} D {r['D']:+.4f} clip {100*r['clip']:.2f}% SNR {r['snr_min']:.1f} t {r['t_vec']*1e9:6.2f} TOPS {r['tops']:6.1f} {'ok' if r['ok'] else 'FAIL'}{' <- selected' if r['selected'] else ''}")
