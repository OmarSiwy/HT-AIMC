"""Does layer SNR against exact codes predict loss? Points: every (view, mapping) at b = 6 from results/views, plus knob variants of four views,
plus FakeTile points with pure noise. Rank correlation (Spearman) and the loss each SNR threshold lets through. -> results/relate.json
  python3 relate.py knobs   (runs the knob variants into results/knobs/)      python3 relate.py   (analysis)"""
import glob, json, math, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
KNOBS = {'c01_tall_seg': ['sigma_cmp=75e-6', 'sigma_cmp=150e-6', 'sigma_cmp=600e-6', 'sigma_cmp=1.2e-3', 'n_avg=4', 'nbit=7', 'nbit=6', 'c_u=0.6e-15', 'sigma_cu=0.05'],
         'n07_cap_bp_pipe': ['sigma_adc=0.125', 'sigma_adc=0.5', 'sigma_adc=1.0', 'sigma_os=1.0', 'nbit=7', 'sigma_cu=0.02', 'c_u=4e-15'],
         'a05_cap_sram': ['sigma_adc=0.05', 'sigma_adc=0.5', 'nbit=9', 'nbit=7', 'sigma_cu=0.02'],
         'd01_dig_tree': []}

def jobs():
    out = []
    for v, ks in KNOBS.items():
        for k in ks:
            out.append(f'python3 floor.py eval {v} --bits 6 --seeds 1 --nseq 48 --params {k} --enc {"off" if v[0] in "an" else "auto"} --json results/knobs/{v}__{k.replace("=", "_")}.json > results/logs/knobs_{v}__{k.replace("=", "_")}.log 2>&1')
    for v, kn, ts in (('c01_tall_seg', '', 2), ('c01_tall_seg', '', 3), ('n07_cap_bp_pipe', '', 2), ('n07_cap_bp_pipe', '', 3)):
        out.append(f'python3 floor.py eval {v} --bits 6 --seeds 1 --nseq 48 --tseed {ts} --enc {"off" if v[0] in "an" else "auto"} --json results/knobs/{v}__tseed{ts}.json > results/logs/knobs_{v}__tseed{ts}.log 2>&1')
    return out

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'knobs':
    print('\n'.join(jobs())); sys.exit()

def spear(a, b):
    ra, rb = np.argsort(np.argsort(a)), np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])

def points():
    pts = []
    for f in sorted(glob.glob(os.path.join(HERE, 'results', 'v2', '*.json'))) + sorted(glob.glob(os.path.join(HERE, 'results', 'knobs', '*.json'))):
        r = json.load(open(f))
        tag = os.path.basename(f)[:-5]
        for m in r['bits'].get('6', {}).get('mappings', []):
            pts.append(dict(tag=f"{tag}:{m['enc']}", view=r['view'], snr=m['snr_pool'], snr_min=m['snr_min'], snr_med=m['snr_med'], d=m['d_loss'], clip=m['clip']))
    return pts

if __name__ == '__main__':
    p = points()
    s, mn, md, d = (np.array([q[k] for q in p]) for k in ('snr', 'snr_min', 'snr_med', 'd'))
    out = dict(n=len(p), spearman_pool=spear(s, -d), spearman_min=spear(mn, -d), spearman_med=spear(md, -d))
    # what each SNR threshold lets through: fraction of passing-D points and D range at SNR >= threshold
    for th in (26, 30, 34, 36):
        sel = s >= th
        if sel.any():
            out[f'snr>={th}'] = dict(n=int(sel.sum()), d_max=float(d[sel].max()), d_min=float(d[sel].min()), n_fail_floor=int((d[sel] > 0.05).sum()))
    # SNR needed for D <= 0.05: the largest SNR among failing points (conservative): smallest SNR with every point at or above it passing
    order = np.argsort(-s)
    ok = [i for i in order if d[i] <= 0.05]
    out['snr_min_for_all_pass'] = next((float(s[order[k]]) for k in range(len(order)) if all(d[order[:k + 1]] <= 0.05)), None)
    out['points'] = sorted(p, key=lambda q: -q['snr'])
    json.dump(out, open(os.path.join(HERE, 'results', 'relate.json'), 'w'), indent=1)
    print({k: v for k, v in out.items() if k != 'points'})
    for q in out['points']:
        print(f"{q['tag']:46s} snr {q['snr']:6.1f} min {q['snr_min']:6.1f} d {q['d']:+.4f} {'' if q['d'] <= 0.05 else 'FAIL'}")
