"""compare7's eta = 1-r against pair.py's share 1/(1+r). usage: eta.py OUT.json. Every reported point through the ORIGINAL pair.py (192 x 4, seeds of the original = seed 0), and the same tile re-sized with eta = 1/(1+r) (env ETA=share in compare_c), best r and n_il at three corners."""
import json, os, re, subprocess, sys; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); import compare_c as X
OUT = sys.argv[1]; P = dict(X.C.BASE); PH = os.path.abspath(os.path.join(H_, '..', '..', 'accuracy_floor')); res = {}
os.environ['NSEQ'], os.environ['DRAWS'] = '192', '4'
for nm, seg, H, co, n, cf in (('c06 both sim', 64, 2, 1, 1.6, 0), ('c06 shared fine', 64, 2, 1, 1.6, 2), ('quad both sim', 64, 4, 2, 1.8, 0), ('quad shared fine', 64, 4, 2, 1.8, 2)):
    for eta in ('1-r', 'share'):
        X.ETA = eta; o = {c: X.best(seg, H, co, dict(P, corner=c), n, 'sim', 'sim', cf, rs=(0.1, 0.15, 0.2, 0.3)) for c in X.CK}; t = o['TT/27/0.7']; a = X.C.accuracy(PH, {**t, 'passes': 1}, 'x'); m = re.search(r'D ([+-][\d.]+) worst layer ([\d.]+)', a)
        res[f'{nm} eta {eta}'] = dict(B=[round(o[c]['B100']) for c in X.CK], A=[round(o[c]['A']) for c in X.CK], r=[o[c]['r'] for c in X.CK], nil=[o[c]['nil'] for c in X.CK], f=t['f'], row_mm2=[round(o[c]['dac'], 2) for c in X.CK], fr=[o[c]['f_rel'] for c in X.CK], t_row=[round(o[c]['t_row_ps']) for c in X.CK], D=float(m.group(1)), worst=float(m.group(2))); print(nm, eta, res[f'{nm} eta {eta}'], flush=True); json.dump(res, open(OUT, 'w'), indent=1)
