"""What keeping the weights in the array saves, and four checks of that figure.

The claim: on Llama-70B shapes, chat mix, batch 64, an accelerator whose 4-bit weights are
resident in the array spends about 5.5x less energy per output token than the same array
with weights fetched from stacked memory, and gets about 5.9x the tokens per second out of
the same memory bandwidth.

  1. terms      the claim as four terms, with the bit and MAC counts behind each
  2. schedule   an independent count: walk one batch step by step, matrix by matrix,
                and add up every bit moved and every multiply; compare with the closed form
  3. tile       execute the Verilog-A tile with the fetch counted (REUSE, EFETCH) and with
                weights resident; the difference must equal the closed-form weight term
  4. bounds     the ratio as a function of every assumed constant, and its two limits

Checks 1 to 3 prove the arithmetic. They do not prove the constants (memory energy per bit,
the array's energy per MAC); check 4 shows how much each constant can move the answer.
Writes sim/results/prove_resident.json.
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import ml_bench as mb
from ml_bench import M, LIN, ASSUME, MIXES, SC

ROOT = mb.ROOT
CHAT = MIXES[0]
E_ARR = mb.E_C01                       # fJ per MAC, c01 array, 4096 rows
LEAK_PW_BIT = 10.0                     # pW per resident SRAM bit, assumed

# ------------------------------------------------------------------ 1. the four terms
def terms(B, n_in=CHAT['n_in'], n_out=CHAT['n_out'], e_hbm=None, kv_bits=None, e_arr=E_ARR, wbits=4, resident=False):
    """mJ per output token and the counts behind it. Closed form, written out."""
    e_hbm = (ASSUME['e_hbm_pj_bit'] if e_hbm is None else e_hbm) * 1e-12
    kv_bits = ASSUME['kv_bits'] if kv_bits is None else kv_bits
    n = n_in + n_out
    passes = 1 + n_out                                         # one prefill pass, one pass per generated token
    w_bits = 0.0 if resident else passes * LIN * wbits / (B * n_out)
    kv_tok = 2 * M['d_kv'] * M['layers'] * kv_bits             # bits of keys and values per cached token
    kv_b = kv_tok * (sum(range(n_in + 1, n + 1)) + 2 * n) / n_out
    mac_lin = n * LIN / n_out
    mac_att = M['layers'] * M['d'] * n * (n + 1) / n_out
    e = dict(array=mac_lin * e_arr * 1e-15, weights=w_bits * (e_hbm + ASSUME['e_wr_fj_bit'] * 1e-15),
             attention=mac_att * ASSUME['e_attn_fj'] * 1e-15, cache=kv_b * e_hbm)
    e = {k: 1e3 * v for k, v in e.items()}
    e['sum'] = sum(e.values())
    bw = ASSUME['bw_tb_s'] * 8e12
    return dict(e=e, counts=dict(w_bits=w_bits, kv_bits=kv_b, mac_lin=mac_lin, mac_att=mac_att, passes=passes,
                                 vectors_per_load=B * n / passes),
                tok_s=bw / (w_bits + kv_b))

# ------------------------------------------------------------------ 2. schedule count
def matrices():
    d, kv, ff = M['d'], M['d_kv'], M['d_ff']
    layer = (('q', d, d), ('k', d, kv), ('v', d, kv), ('o', d, d), ('gate', d, ff), ('up', d, ff), ('down', ff, d))
    return [(f'L{l}.{n}', r, c) for l in range(M['layers']) for n, r, c in layer] + [('head', d, M['vocab'])]

def walk(B, n_in, n_out, wbits=4, resident=False):
    """Walk one batch: a prefill step over the prompt, then one step per generated token.
    Every matrix crosses the memory bus once per step unless resident. Returns raw totals."""
    mats = matrices()
    t = dict(w_bits=0, w_writes=0, mac_lin=0, mac_att=0, kv_rd=0, kv_wr=0, vectors=0, loads=0)
    kv_tok = 2 * M['d_kv'] * ASSUME['kv_bits']                 # per layer, per cached token
    steps = [list(range(1, n_in + 1))] + [[p] for p in range(n_in + 1, n_in + n_out + 1)]
    for si, pos in enumerate(steps):
        for _, r, c in mats:
            if not resident:
                t['w_bits'] += r * c * wbits                   # fetched
                t['w_writes'] += r * c * wbits                 # and written into array cells
                t['loads'] += 1
            t['mac_lin'] += B * len(pos) * r * c
            t['vectors'] += B * len(pos)
        for _ in range(M['layers']):
            t['mac_att'] += B * sum(2 * M['d'] * p for p in pos)   # a token at position p scores p keys and sums p values
            t['kv_wr'] += B * len(pos) * kv_tok
            t['kv_rd'] += B * (n_in if si == 0 else pos[0]) * kv_tok   # prefill reads the prompt once; decode reads the whole cache
    return t

def from_walk(t, B, n_out, e_arr=E_ARR):
    e_hbm = ASSUME['e_hbm_pj_bit'] * 1e-12
    out = B * n_out
    e = dict(array=t['mac_lin'] * e_arr * 1e-15, weights=t['w_bits'] * e_hbm + t['w_writes'] * ASSUME['e_wr_fj_bit'] * 1e-15,
             attention=t['mac_att'] * ASSUME['e_attn_fj'] * 1e-15, cache=(t['kv_rd'] + t['kv_wr']) * e_hbm)
    e = {k: 1e3 * v / out for k, v in e.items()}
    e['sum'] = sum(e.values())
    seconds = (t['w_bits'] + t['kv_rd'] + t['kv_wr']) / (ASSUME['bw_tb_s'] * 8e12)
    return dict(e=e, tok_s=out / seconds, seconds=seconds,
                vectors_per_load=t['vectors'] / t['loads'] if t['loads'] else float('inf'))

# ------------------------------------------------------------------ 3. executed tile
def tile(reuse):
    """c01 and d01 on the trained-layer data: fetch counted at `reuse` vectors per load, then resident."""
    from run_ml import run
    from run_codesign import quiet_cmp
    out = []
    for arch, base in (('c01_tall_seg', quiet_cmp(64)), ('d01_dig_tree', {})):
        s = run(arch, {}, dict(base, n_reuse=reuse, e_fetch=ASSUME['e_hbm_pj_bit'] * 1e-12), nseed=4)
        r = run(arch, {}, dict(base, n_reuse=1e9, e_fetch=ASSUME['e_hbm_pj_bit'] * 1e-12), nseed=4)
        want = 4 * (ASSUME['e_hbm_pj_bit'] * 1e3 + ASSUME['e_wr_fj_bit']) / reuse          # fJ per MAC, closed form
        out.append(dict(arch=arch, reuse=reuse, streamed_fj=s['fj_per_mac'], resident_fj=r['fj_per_mac'],
                        fetch_fj=s['fj_per_mac'] - r['fj_per_mac'], want_fj=want,
                        snr_streamed=s['snr_db'], snr_resident=r['snr_db'], ideal_ok=(s['ideal']['n_ok'], s['ideal']['n'])))
    return out

if __name__ == '__main__':
    B, n_in, n_out = 64, CHAT['n_in'], CHAT['n_out']
    res = dict(batch=B, mix=CHAT['name'], e_arr_fj=E_ARR, leak_pw_bit=LEAK_PW_BIT)

    s, r = terms(B), terms(B, resident=True)
    res['terms'] = dict(streamed=s, resident=r)
    print(f'1. terms, batch {B}, mJ per output token')
    for k in ('array', 'weights', 'attention', 'cache', 'sum'):
        print(f"   {k:10s} fetched {s['e'][k]:8.3f}   resident {r['e'][k]:8.3f}")
    print(f"   weight bits per output token {s['counts']['w_bits']:.4g}; cache bits {s['counts']['kv_bits']:.4g}; "
          f"linear MAC {s['counts']['mac_lin']:.4g}; vectors per weight load {s['counts']['vectors_per_load']:.1f}")
    res['saving'] = dict(energy_x=s['e']['sum'] / r['e']['sum'], energy_pct=100 * (1 - r['e']['sum'] / s['e']['sum']),
                         energy_mj=s['e']['sum'] - r['e']['sum'], tok_x=r['tok_s'] / s['tok_s'],
                         tok_streamed=s['tok_s'], tok_resident=r['tok_s'])
    print(f"   saving: {res['saving']['energy_mj']:.2f} mJ per token, {res['saving']['energy_pct']:.1f} %, "
          f"{res['saving']['energy_x']:.2f}x; tokens/s {s['tok_s']:,.0f} -> {r['tok_s']:,.0f}, {res['saving']['tok_x']:.2f}x")

    ws, wr = from_walk(walk(B, n_in, n_out), B, n_out), from_walk(walk(B, n_in, n_out, resident=True), B, n_out)
    res['walk'] = dict(streamed=ws, resident=wr, energy_x=ws['e']['sum'] / wr['e']['sum'], tok_x=wr['tok_s'] / ws['tok_s'],
                       matrices=len(matrices()), steps=1 + n_out,
                       diff_streamed_pct=100 * (ws['e']['sum'] / s['e']['sum'] - 1), diff_resident_pct=100 * (wr['e']['sum'] / r['e']['sum'] - 1),
                       diff_tok_pct=100 * (wr['tok_s'] / r['tok_s'] - 1))
    print(f"2. schedule count over {len(matrices())} matrices and {1 + n_out} steps: fetched {ws['e']['sum']:.3f} mJ, resident {wr['e']['sum']:.3f} mJ, "
          f"{res['walk']['energy_x']:.2f}x; tokens/s {ws['tok_s']:,.0f} -> {wr['tok_s']:,.0f}, {res['walk']['tok_x']:.2f}x")
    print(f"   against the closed form: {res['walk']['diff_streamed_pct']:+.2f} % fetched, {res['walk']['diff_resident_pct']:+.2f} % resident; "
          f"vectors per load {ws['vectors_per_load']:.1f}")

    res['tile'] = tile(round(s['counts']['vectors_per_load']))
    for t in res['tile']:
        print(f"3. tile {t['arch']}: fetched {t['streamed_fj']:.2f} fJ/MAC, resident {t['resident_fj']:.2f}; fetch term {t['fetch_fj']:.2f} "
              f"(closed form {t['want_fj']:.2f}); SNR {t['snr_streamed']:.2f} and {t['snr_resident']:.2f} dB; ideal {t['ideal_ok'][0]}/{t['ideal_ok'][1]}")
    res['tile_term_mj'] = res['tile'][0]['fetch_fj'] * 1e-15 * s['counts']['mac_lin'] * 1e3
    print(f"   that fetch term times {s['counts']['mac_lin']:.4g} MAC per token = {res['tile_term_mj']:.2f} mJ (term 'weights' above: {s['e']['weights']:.2f})")

    # 4. bounds and sensitivity
    grid = []
    for b in (1, 8, 64, 256, 1024, 4096):
        row = dict(B=b, tok_x=terms(b, resident=True)['tok_s'] / terms(b)['tok_s'])
        for eh in (1.0, 3.0, 6.0):
            row[f'e{eh:g}'] = terms(b, e_hbm=eh)['e']['sum'] / terms(b, e_hbm=eh, resident=True)['e']['sum']
        row['mj_streamed'], row['mj_resident'] = terms(b)['e']['sum'], terms(b, resident=True)['e']['sum']
        row['vs_dig4'] = terms(b, e_arr=SC['reuse']['resident']['dig4'])['e']['sum'] / terms(b, resident=True)['e']['sum']
        grid.append(row)
    res['grid'] = grid
    print('4. energy ratio fetched / resident (memory at 1, 3, 6 pJ per bit) and tokens/s ratio, by batch')
    for g in grid:
        print(f"   batch {g['B']:5d}: {g['e1']:7.2f} {g['e3']:7.2f} {g['e6']:7.2f}   tokens/s {g['tok_x']:7.2f}x   vs digital 4-bit fetched {g['vs_dig4']:7.2f}x")
    var = []
    for label, kw in (('as stated', {}), ('array energy x2 (pessimistic)', dict(e_arr=mb.E_C01_P)), ('128-token prompt', dict(n_in=128)),
                      ('2,048-token prompt', dict(n_in=2048)), ('4-bit key/value cache', dict(kv_bits=4)),
                      ('memory at 1 pJ per bit', dict(e_hbm=1.0)), ('memory at 6 pJ per bit', dict(e_hbm=6.0))):
        a, b_ = terms(B, **kw), terms(B, resident=True, **kw)
        var.append(dict(label=label, streamed=a['e']['sum'], resident=b_['e']['sum'], x=a['e']['sum'] / b_['e']['sum'], tok_x=b_['tok_s'] / a['tok_s']))
        print(f"   {label:32s} {a['e']['sum']:7.2f} -> {b_['e']['sum']:6.2f} mJ  {var[-1]['x']:5.2f}x   tokens/s {var[-1]['tok_x']:5.2f}x")
    res['variants'] = var
    # limits: memory energy -> infinity gives 1 + weight bits / cache bits; that is also the tokens/s ratio
    res['limit_x'] = 1 + s['counts']['w_bits'] / s['counts']['kv_bits']
    print(f"   upper limit of both ratios at batch {B}: 1 + weight bits / cache bits = {res['limit_x']:.2f}")
    # what residency costs in standby: SRAM leakage of the stored weights, shared by the dies' token rate
    bits = LIN * 4
    dies = SC['token']['dies_800mm2']
    res['leak'] = dict(watts=bits * LEAK_PW_BIT * 1e-12, dies=dies,
                       mj_token_full=1e3 * bits * LEAK_PW_BIT * 1e-12 / (dies * r['tok_s']),
                       mj_token_1pct=1e3 * bits * LEAK_PW_BIT * 1e-12 / (dies * r['tok_s'] * 0.01))
    print(f"   leakage of {bits / 1e9:.0f} billion resident bits at {LEAK_PW_BIT:g} pW: {res['leak']['watts']:.1f} W; "
          f"{res['leak']['mj_token_full'] * 1e3:.2f} uJ per token at full rate, {res['leak']['mj_token_1pct'] * 1e3:.0f} uJ at 1 % utilisation")
    res['no_cache'] = dict(mj=r['e']['array'] + r['e']['attention'], x=s['e']['sum'] / (r['e']['array'] + r['e']['attention']))
    print(f"   if the cache traffic were also removed: {res['no_cache']['mj']:.2f} mJ per token, {res['no_cache']['x']:.0f}x below fetched (a bound, no such tile here)")
    json.dump(res, open(os.path.join(ROOT, 'sim', 'results', 'prove_resident.json'), 'w'), indent=1)
