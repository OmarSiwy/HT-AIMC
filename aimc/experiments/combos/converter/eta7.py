"""compare7's own rule (row and comparator as compare7) under both eta, best n_il and r, accuracy of the TT point; then the row-switch area against the row phase. usage: eta7.py OUT.json"""
import json, os, re, sys; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); import compare_c as X
P = dict(X.C.BASE); PH = os.path.abspath(os.path.join(H_, '..', '..', 'accuracy_floor')); res = {}; os.environ['NSEQ'], os.environ['DRAWS'] = '192', '4'
for e in ('1-r', 'share'):
    X.ETA = e; o = {c: X.best(64, 2, 1, dict(P, corner=c), 1.6, 'c7', 'c7', 0, (1, 2, 4, 8), rs=(0.05, 0.1, 0.15, 0.2, 0.3, 0.4)) for c in X.CK}; t = o['TT/27/0.7']; m = re.search(r'D ([+-][\d.]+) worst layer ([\d.]+)', X.C.accuracy(PH, {**t, 'passes': 1}, 'x')); res['c06 compare7 rule, eta '+e] = dict(B=[round(v['B100']) for v in o.values()], r=[v['r'] for v in o.values()], nil=[v['nil'] for v in o.values()], D=float(m[1]), worst=float(m[2])); print(e, res['c06 compare7 rule, eta '+e], flush=True)
for e, r in (('1-r', 0.2), ('share', 0.3)):
    X.ETA = e
    for fr in (1, 1.5, 2, 3, 4):
        row = []
        for c in X.CK: d = X.size(64, 2, 1, dict(P, corner=c), r, 4, 0.7, 1.6, 'sim', 'sim', 0, fr, X.points(c)[0]); row.append((round(d['t_row_ps']), round(d['dac'], 2)))
        res[f'row switch eta {e} r {r} x{fr}'] = row; print('row phase ps, row-switch mm2 at TT/SS/FF, eta', e, 'switch x', fr, row)
json.dump(res, open(sys.argv[1], 'w'), indent=1)
