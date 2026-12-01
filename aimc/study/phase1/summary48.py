"""4 and 8 bit D at shipped parameters, next to 6 bit -> results/table48.json, markdown. (threshold 0.05 was chosen at 6 bits; the same bar is applied here for information.)"""
import glob, json, os
H = os.path.dirname(os.path.abspath(__file__))
six = {q['view']: q for q in json.load(open(os.path.join(H, 'results', 'table.json')))}
rows = []
for f in sorted(glob.glob(os.path.join(H, 'results', 'b48', '*.json'))):
    r = json.load(open(f)); v = r['view']
    d4, d8 = r['bits']['4']['best'], r['bits']['8']['best']
    rows.append(dict(view=v, d4=d4['d_loss'], d8=d8['d_loss'], d6=six[v]['d'], p4=d4['passes'], p8=d8['passes'], tops4=d4['tops'], tops6=six[v]['tops'], tops8=d8['tops'], enc4=d4['enc'], enc8=d8['enc']))
json.dump(rows, open(os.path.join(H, 'results', 'table48.json'), 'w'), indent=1)
for q in sorted(rows, key=lambda q: q['d6']):
    print(f"| {q['view']} | {q['d4']:+.3f} ({q['p4']}p) | {q['d6']:+.3f} | {q['d8']:+.3f} ({q['p8']}p) | TOPS {q['tops4']:.1f} / {q['tops6']:.1f} / {q['tops8']:.1f} |")
