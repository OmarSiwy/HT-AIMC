"""Table of the 6-bit verdicts with error bars (results/final, nseq 192, 4 draws) next to the 48-sequence values. -> results/final_table.md"""
import glob, json, os
H = os.path.dirname(os.path.abspath(__file__))
six = {q['view']: q for q in json.load(open(os.path.join(H, 'results', 'table.json')))}
rows = []
for f in sorted(glob.glob(os.path.join(H, 'results', 'final', '*.json'))):
    r = json.load(open(f)); rows.append(r)
rows.sort(key=lambda r: r['mean'])
T3 = 2.353   # one-sided 95 % t, 3 degrees of freedom (4 draws); 2 s.e. would not be a 95 % rule
V = lambda r, bar: 'PASS' if r['mean'] + T3 * r['se'] <= bar else 'FAIL' if r['mean'] - T3 * r['se'] > bar else 'UNRESOLVED'
L = ['| view | D 6 bit, 192 seqs x 4 draws | +- 1 s.e. | verdict vs 0.05 | vs 0.04 (gate margin) | D at 48 seqs (3 tile seeds) | SNR pool dB | t_vec ns | TOPS |', '|---|---|---|---|---|---|---|---|---|']
for r in rows:
    q = six[r['view']]
    r['verdict'] = V(r, 0.05)
    L.append(f"| {r['view']} | {r['mean']:+.4f} | {r['se']:.4f} | {V(r, 0.05)} | {V(r, 0.04)} | {q['d']:+.4f} | {r['snr']:.1f} | {q['t_vec_ns']:.2f} | {q['tops']:.1f} |")
open(os.path.join(H, 'results', 'final_table.md'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
