"""Why do a02, a04, a05 nearly tie under mapping version 1? Neutralise one converter parameter at a time (budget.py's method), both, and
everything else; and the same baseline under version 2. One tile seed, 16 sequences, b = 6, both mappings. -> results/diag_tie.json"""
import json, os, sys
import floor as F, engine
v, mapv = sys.argv[1], int(sys.argv[2])
F.MAP_V = mapv
n = F.Net(1)
t = engine.Tile(v).typ_defaults(); i = engine.Tile(v, ideal=True).typ_defaults()
eff = {k: i[k] for k in t if t[k] != i[k]}
adc = {k: eff[k] for k in ('sigma_os', 'sigma_adc', 'sigma_cmp') if k in eff}
cases = dict(base={}, **{f'no_{k}': {k: x} for k, x in adc.items()}, no_converter=adc, only_converter={k: x for k, x in eff.items() if k not in adc})
out = {}
for enc in ('off', 'split'):
    for name, p in cases.items():
        r = F.evaluate(n, v, p, 6, enc, 16, 16, 1)
        out[f'{enc}/{name}'] = dict(snr=r['snr_pool'], loss=r['loss'], clip=r['clip'], params=p)
        print(v, f'map{mapv}', enc, f'{name:16s} SNR {r["snr_pool"]:5.1f} loss {r["loss"]:.3f} clip {100 * r["clip"]:.2f} %', flush=True)
json.dump(out, open(os.path.join(F.HERE, 'results', f'diag_tie_{v}_map{mapv}.json'), 'w'), indent=1)
