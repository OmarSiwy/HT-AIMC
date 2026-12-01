"""Merge results/sens/*.json into sensitivity.json and a short table (stdout, results/sens_table.md). Rules stated in the table header."""
import glob, json, os, statistics as st
import engine
H = os.path.dirname(os.path.abspath(__file__))
out, rows = {}, []
for f in sorted(glob.glob(os.path.join(H, 'results', 'sens', '*.json'))):
    r = json.load(open(f)); v = r['view']; acc, ti, en, free, sw = [], [], [], [], []
    rng = engine.Tile(v).ranges()
    for p, q in r['params'].items():
        pair = [q[k] for k in ('-1', '+1') if k in q and 'skipped' not in q[k]]
        if q.get('integer') and rng[p][:1] + rng[p][2:3] == (0.0, 1.0):
            sw.append(p); continue                           # an on/off switch is not a parameter with a 20 % margin
        if not pair: continue
        big = max(pair, key=lambda x: abs(x['dsnr_db']))
        if not big['noise'] and abs(big['dsnr_db']) >= 0.3: acc.append((p, big['dsnr_db'], *[x['dsnr_db'] for x in pair]))
        if any(abs(x['dt_vec']) >= 0.01 for x in pair): ti.append((p, *[x['dt_vec'] for x in pair]))
        if all(abs(x['dsnr_db']) < 0.05 for x in pair) and any(abs(x['dt_vec']) >= 0.01 for x in pair): free.append(p)
        if any(abs(x['de']) >= 0.02 for x in pair): en.append((p, *[x['de'] for x in pair]))
    acc.sort(key=lambda z: -abs(z[1])); ti.sort(key=lambda z: -max(abs(x) for x in z[1:]))
    en.sort(key=lambda z: -max(abs(x) for x in z[1:]))
    out[v] = dict(metric=r['metric'], enc=r['enc'], base=r['base'], snr_seed_sd=r['snr_seed_sd'], params=r['params'],
                  binding_accuracy=[[x[0], *x[2:]] for x in acc], binding_t_iss=[[z[0], *z[1:]] for z in ti], binding_energy=[[z[0], *z[1:]] for z in en],
                  timing_params_without_accuracy_cost=free, switches=sw)
    rows.append((v, r['metric'][:6], r['base']['snr'], r['snr_seed_sd'], acc[:3], ti[:3], free, en[:2]))
json.dump(dict(rule='+-20 % (integers +-1), 6 paired mismatch seeds, pooled SNR on layers q0, dn0, head at b=6 (sens.py); t_iss and energy on the 256x256 MVM',
               views=out), open(os.path.join(H, 'sensitivity.json'), 'w'), indent=1)
L = ['Per view: accuracy = parameters whose +-20 % moves the pooled SNR by >= 0.3 dB outside noise (the two steps shown, dB; 1 dB of SNR is about -0.007 nat of D near the threshold, from relate.py). t_iss = parameters moving the MVM time by >= 1 % (minus/plus). "no accuracy cost" = timing parameters whose +-20 % moved t_iss but not the SNR by more than 0.05 dB: the model does not couple them, so nothing in this floor stops a search from shrinking them.', '',
     '| view | metric | base SNR (sd over 6 seeds) | accuracy-binding (dB at -20 % / +20 %, integers -1/+1) | t_iss-binding (-20 % / +20 %) | timing parameters with no accuracy cost | energy (top 2) |', '|---|---|---|---|---|---|---|']
for v, m, s, sd, a, t, fr, en in rows:
    L.append(f"| {v} | {m} | {s:.1f} ({sd:.2f}) | {', '.join(x[0] + ' ' + '/'.join(f'{d:+.1f}' for d in x[2:]) for x in a) or 'none'} | {', '.join(f'{p} {lo*100:+.0f}/{hi*100:+.0f} %' if lo is not None else p for p, *rest in t for lo, hi in [(rest[0] if len(rest)>0 else None, rest[1] if len(rest)>1 else (rest[0] if rest else None))] ) or 'none'} | {', '.join(fr) or 'none'} | {', '.join(f'{p} {lo*100:+.0f}/{hi*100:+.0f} %' for p, *rest in en for lo, hi in [(rest[0], rest[1] if len(rest) > 1 else rest[0])])} |")
open(os.path.join(H, 'results', 'sens_table.md'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L)[:200])
print(len(rows), 'views')
