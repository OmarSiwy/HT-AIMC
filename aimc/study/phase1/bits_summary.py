"""Summary of bits.py over training seeds and noise seeds -> results/bits_summary.json and a table."""
import json, os, statistics as st
H = os.path.dirname(os.path.abspath(__file__))
R = [json.load(open(os.path.join(H, 'results', f'bits_seed{s}.json'))) for s in range(1, 7)]
ms = lambda v: (st.mean(v), st.stdev(v), min(v), max(v))
out = {}
for b in (4, 5, 6, 8):
    ex = [r[f'exact_{b}'] - r['float'] for r in R]
    an = [st.mean(r[f'analog_{b}_s{k}'] for k in (3, 4, 5)) - r['float'] for r in R]
    ns = [st.stdev([r[f'analog_{b}_s{k}'] for k in (3, 4, 5)]) for r in R]
    tile = [st.mean(r[f'analog_{b}_s{k}'] for k in (3, 4, 5)) - r[f'exact_{b}'] for r in R]
    out[b] = dict(exact_vs_float=ms(ex), analog_vs_float=ms(an), noise_seed_sd=st.mean(ns), tile_vs_exact=ms(tile))
for k in ('exact', 'analog'):
    for lo, hi in ((6, 8), (5, 6), (4, 6)):
        g = [(r[f'exact_{lo}'] - r[f'exact_{hi}']) if k == 'exact' else
             st.mean(r[f'analog_{lo}_s{i}'] for i in (3, 4, 5)) - st.mean(r[f'analog_{hi}_s{i}'] for i in (3, 4, 5)) for r in R]
        out[f'{k}_gap_{lo}_{hi}'] = dict(mean=st.mean(g), sd=st.stdev(g), min=min(g), max=max(g), all_positive=all(x > 0 for x in g))
out['float'] = ms([r['float'] for r in R])
json.dump(out, open(os.path.join(H, 'results', 'bits_summary.json'), 'w'), indent=1)
for b in (4, 5, 6, 8):
    o = out[b]
    print(f"b={b}  exact-float {o['exact_vs_float'][0]:+.4f} sd {o['exact_vs_float'][1]:.4f}   analog-float {o['analog_vs_float'][0]:+.4f} sd {o['analog_vs_float'][1]:.4f}"
          f"  noise-seed sd {o['noise_seed_sd']:.4f}   tile-exact {o['tile_vs_exact'][0]:+.4f} sd {o['tile_vs_exact'][1]:.4f} [{o['tile_vs_exact'][2]:.4f},{o['tile_vs_exact'][3]:.4f}]")
for k in list(out):
    if 'gap' in str(k): print(k, {a: (round(v, 4) if not isinstance(v, bool) else v) for a, v in out[k].items()})
print('float', out['float'])
