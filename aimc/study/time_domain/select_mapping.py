"""Mapping choice from floor.py's `mappings` (never `best`, which ignores the layer row): fastest with D <= 0.04, clip <= 0.016, worst-layer SNR >= 26.1 dB.
Reads results/floor_C_*_{split,off}.json, writes results/selection.json. Both rows of every corner are kept."""
import json
from pathlib import Path
H = Path(__file__).resolve().parent
P = json.load(open(H / 'params.json'))['views']['n03_tdac']
ok = lambda m: m['d_loss'] <= 0.04 and m['clip'] <= 0.016 and m['snr_min'] >= 26.1
def pick(ms): return min((m for m in ms if ok(m)), key=lambda m: m['t_vec'], default=None)
assert pick([dict(d_loss=.01, clip=0, snr_min=26.0, t_vec=1), dict(d_loss=.04, clip=.016, snr_min=26.1, t_vec=2)])['t_vec'] == 2    # the layer row decides
assert pick([dict(d_loss=.041, clip=0, snr_min=30, t_vec=1)]) is None
out = []
for c in ('tt/27/1.8', 'ss/-40/1.62', 'sf/-40/1.8', 'tt/-40/1.62', 'ff/125/1.98'):
    for bits in ('4', '6', '8'):
        ms = []
        for enc in ('split', 'off'):
            f = H / f"results/floor_C_{c.replace('/', '_')}_{enc}.json"
            x = json.load(open(f))['bits'] if f.exists() else {}
            if bits in x:
                for m in x[bits]['mappings']:
                    a = P[f'{c}/{enc}']['area']; A = 1024 * a['tile_um2'] / 1e6; As = 1024 * a['tile_silicon_tdc_um2'] / 1e6
                    ms.append({**m, 'area_mm2': A, 'area_mm2_paper_tdc': As, 'tops_mm2': m['tops'] / A, 'tops_mm2_paper_tdc': m['tops'] / As, 'meets_rows': ok(m)})
        if not ms: continue
        s = pick(ms)
        out.append(dict(corner=c, bits=int(bits), selected=s and s['enc'], mappings=ms))
        for m in ms:
            print(f"| {c} | {bits} | {m['enc']} | {m['d_loss']:+.4f} | {m['snr_min']:.2f} | {100 * m['clip']:.2f} | {m['t_iss'] * 1e9:.3f} | {m['passes']} | {m['tops']:.1f} | {m['area_mm2']:.1f} | {m['tops_mm2']:.2f} | {m['tops_w']:.2f} | {'yes' if m['meets_rows'] else 'NO'} |")
json.dump(out, open(H / 'results/selection.json', 'w'), indent=1)
