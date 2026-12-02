import json, os, msb
P = msb.c7.BASE; R = json.load(open('compare_msb.json'))['RVT_geo']['rows']; k = list(R); print('sweep point: nd1 n1.7 | nd1 n1.5 | c06')
for s in R[k[0]]['sweep']: print('  %-30s %6d %6d %6d' % (s, R[k[1]]['sweep'][s], R[k[2]]['sweep'][s], R[k[0]]['sweep'][s]))
print('n trade (geo, RVT):'); 
for nd, n in ((0, 1.5), (0, 1.6), (0, 1.7), (1, 1.5), (1, 1.6), (1, 1.7)): x = msb.best(nd, 8, 64, 2, P, n, 'RVT', 'geo'); print('  nd', nd, 'n', n, 'B', round(x['B100']), 'A', round(x['A']))
print('analog sizing: accuracy-run table (v1 options, flat 2 fF) against final (placement)'); v1 = os.environ['V1']
for nd, b, n in ((1, 8, 1.7), (1, 8, 1.5), (1, 7, 1.5), (2, 8, 1.1)):
    f = msb.best(nd, b, 64, 2, P, n, 'RVT', 'geo'); msb.OPTS = json.load(open(v1)); old = msb.best(nd, b, 64, 2, P, n, 'RVT', 2.0, 256); msb.OPTS = None
    print('  nd', nd, 'bits', b, 'n', n, 'old', (old['r'], old['nil'], old['f'], round(old['Ch']*1e15, 1)), 'final', (f['r'], f['nil'], f['f'], round(f['Ch']*1e15, 1)), 'SAME for accuracy' if (old['r'], old['f']) == (f['r'], f['f']) else 'DIFFERENT: accuracy must be rerun')
