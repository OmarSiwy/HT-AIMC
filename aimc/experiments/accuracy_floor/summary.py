"""Tables from results/v2 (mapping version 2) and results/views (version 1), 6-bit activations. -> results/table.json, stdout markdown"""
import glob, json, os, statistics as st
H = os.path.dirname(os.path.abspath(__file__))
rows = []
for f in sorted(glob.glob(os.path.join(H, 'results', 'v2', '*.json'))):
    r = json.load(open(f)); x = r['bits']['6']; b = x['best']
    v1 = None
    g = os.path.join(H, 'results', 'views', os.path.basename(f))
    if os.path.exists(g):
        v1 = json.load(open(g))['bits']['6']['best']
    both = {m['enc'] or 'Q': m['d_loss'] for m in x['mappings']}
    sd = st.pstdev(b['d_loss_seeds']) if len(b['d_loss_seeds']) > 1 else 0.0
    rows.append(dict(view=r['view'], enc=b['enc'] or 'Q', passes=b['passes'], d=b['d_loss'], d_seed_sd=sd, d_seeds=b['d_loss_seeds'], snr=b['snr_pool'], snr_min=b['snr_min'],
                     clip=b['clip'], t_vec_ns=b['t_vec'] * 1e9, tops=b['tops'], fj_mac=b['fj_per_mac'], passed=b['pass'],
                     d_off=both.get('off'), d_split=both.get('split'), d_v1=v1['d_loss'] if v1 else None, snr_v1=v1['snr_pool'] if v1 else None))
rows.sort(key=lambda q: q['d'])
json.dump(rows, open(os.path.join(H, 'results', 'table.json'), 'w'), indent=1)
print('| view | mapping | passes | D 6 bit (nat) | sd | D v1 | pass | SNR dB | clip % | t_vec ns | TOPS | fJ/MAC |')
print('|---|---|---|---|---|---|---|---|---|---|---|---|')
for q in rows:
    print(f"| {q['view']} | {q['enc']} | {q['passes']} | {q['d']:+.4f} | {q['d_seed_sd']:.4f} | {q['d_v1'] if q['d_v1'] is None else round(q['d_v1'], 2)} | {'PASS' if q['passed'] else 'fail'} | {q['snr']:.1f} | {100 * q['clip']:.2f} | {q['t_vec_ns']:.2f} | {q['tops']:.1f} | {q['fj_mac']:.1f} |")
