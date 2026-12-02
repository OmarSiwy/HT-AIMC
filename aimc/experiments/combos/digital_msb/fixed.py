"""Hardware fixed at the typical design (caps, comparators, copies), evaluated at the slow and fast corners; what a built chip does. Prints B and A per corner."""
import msb
for tag, nd, bits, n in (('nd1 n1.7', 1, 8, 1.7), ('nd1 n1.5', 1, 8, 1.5), ('c06', 0, 8, 1.6)):
    x = msb.best(nd, bits, 64, 2, msb.c7.BASE, n, 'RVT', 'geo'); out = {}
    for c in ('TT/27/0.7', 'SS/-40/0.63', 'FF/125/0.77'):
        p = {**msb.c7.BASE, 'corner': c}; card = msb.c7.C7[c]; tb = msb.c7.TDEC[c]*1.2+8*card['fo4_s']; t = max(16*card['fo4_s']+30e-12, bits*tb/x['nil'])
        if x['dig'] is not None: t = max(t, x['dig']['period_ps']*1e-12*msb.FO4(p)/x['copies'])
        A = 131.072/(t*1e9); out[c] = (round(A), round(A/x['area']*100))
    print(tag, out, 'area', round(x['area'], 3), 'copies', x['copies'], x['dig'] and (x['dig']['lv'], x['dig']['seg'], round(x['dig']['period_ps'])))
