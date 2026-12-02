"""slow corner (B, TOPS in 100 mm2) of the consistent sizing with hardware fixed at typical: designed for placement wires or for 5 fF wires, and the placement design if the wires turn out to be 5 fF."""
import consistent as c, msb
BAR = {'SS/-40/0.63': 20686, 'SS/125/0.63': 25508/1.408}; print('digital bar slow:', {k: round(v) for k, v in BAR.items()})
def show(tag, x, per=None):
    r = {}
    for k, ratio in (('SS/-40/0.63', 1.233), ('SS/125/0.63', 1.44)):
        y = dict(x); y['dig'] = dict(x['dig'], period_ps=per or x['dig']['period_ps']); r[k] = round(c.corner(y, k, c.HOT['tdec_h'] if '125' in k else None, ratio)[1])
    y = dict(x); y['dig'] = dict(x['dig'], period_ps=per or x['dig']['period_ps']); print(f'{tag:58s} typ {round(c.corner(y, "TT/27/0.7")[1])}  slow cold {r["SS/-40/0.63"]}  slow hot {r["SS/125/0.63"]}  copies {x["copies"]}')
for n, lab in ((1.9, 'margin'), (1.7, '+25 % noise')):
    a = c.best(1, n); b = c.best(1, n, wire=5.); show(f'nd1 n {n} ({lab}), designed and built for placement wires', a); show(f'nd1 n {n} ({lab}), designed for 5 fF', b)
    per5 = [o for o in msb.opts() if all(o[k] == a['dig'][k] for k in ('N', 'lv', 'seg', 'nbits', 'flavour')) and o['wire_fF'] == 5.][0]['period_ps']; show(f'nd1 n {n} ({lab}), placement design, wires turn out 5 fF', a, per5)
