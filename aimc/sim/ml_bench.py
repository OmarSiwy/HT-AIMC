"""Workload benchmark: one Llama-70B-class model, energy per token and tokens per second,
for the array models of this study next to published GPU, TPU and ASIC figures.

Three levels are kept apart, because they differ by an order of magnitude each:
  array    energy per multiply-accumulate of the arithmetic alone (this study; published CIM macros)
  chip     datasheet peak arithmetic divided by chip power (GPU, TPU)
  system   measured tokens per second of a server on a benchmark, divided by its power (MLPerf)
The projection from our array level to a token adds what a chip must also do: fetch
weights from HBM, run attention (activation times activation, digital here), read the
key/value cache, and pay chip and system overheads. Every constant is in ASSUME.

Reads sim/results/scale_codesign.json. Writes sim/results/ml_bench.json.
"""
import json, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SC = json.load(open(os.path.join(ROOT, 'sim', 'results', 'scale_codesign.json')))

# ---------------------------------------------------------------- workload: Llama 2 70B shapes
M = dict(layers=80, d=8192, d_ff=28672, d_kv=1024, vocab=32000)       # 8 key/value heads of 128 (grouped-query attention)
LIN = M['layers'] * (2 * M['d'] ** 2 + 2 * M['d'] * M['d_kv'] + 3 * M['d'] * M['d_ff']) + M['d'] * M['vocab']
MIXES = [
    dict(key='chat', name='Chat, 512 in / 294 out, output tokens counted', n_in=512, n_out=294, count='out',
         note='294 output tokens is the MLPerf Llama 2 70B mean; the 512-token prompt is assumed'),
    dict(key='prefill', name='Prefill-heavy, 2048 in / 128 out, all tokens counted', n_in=2048, n_out=128, count='all',
         note="the mix of Etched's Sohu claim"),
]
ASSUME = dict(
    e_hbm_pj_bit=SC['assume']['e_fetch_pj_bit'],   # HBM read incl. PHY, assumed
    e_wr_fj_bit=SC['assume']['e_wr_fj_bit'],       # write of one weight bit into an array cell
    bw_tb_s=8.0,                                   # HBM bandwidth per accelerator, B200 class
    kv_bits=8,                                     # key/value cache precision
    e_attn_fj=SC['layer']['digital'][2]['fj'],     # attention products: digital INT8 x 8 b tree
    chip_overhead=1.5,                             # clocks, control, normalisation, I/O on the accelerator (assumed)
    system_overhead=1.5,                           # host, power conversion, cooling inside the server (assumed)
    t_row_write_ns=2.0,                            # one array row of weights written
    t_vec_ns=SC['assume']['nominal']['t_iss_ns'],  # one activation vector through a loaded array
    array_rows=4096, array_cols=4096,
)
E_C01 = SC['reuse']['resident']['c01']
E_C01_P = SC['layer']['analog']['pessimistic'][-1]['fj'] if SC['layer']['analog']['pessimistic'][-1]['name'].startswith('c01') else 2 * E_C01
for r in SC['layer']['analog']['pessimistic']:
    if r['name'].startswith('c01') and '4096' in r['name']:
        E_C01_P = r['fj']
DESIGNS = [
    dict(key='dig8', name='Digital ASIC, 8-bit weights (INT8 x 8 b tree)', e=SC['reuse']['resident']['dig8'], wbits=8, traffic=1.0, analog=False),
    dict(key='dig4', name='Digital ASIC, 4-bit weights (INT4 x 8 b tree)', e=SC['reuse']['resident']['dig4'], wbits=4, traffic=1.0, analog=False),
    dict(key='c01s', name='Analog c01, weights streamed from HBM', e=E_C01, e_pess=E_C01_P, wbits=4, traffic=1.0, analog=True),
    dict(key='c04', name='Analog c04, base resident, low-rank border streamed', e=SC['reuse']['resident']['c04'],
         e_pess=2 * SC['reuse']['resident']['c04'], wbits=4, traffic=SC['reuse']['border_fraction'], analog=True, resident=True),
    dict(key='c01r', name='Analog c01, all weights resident', e=E_C01, e_pess=E_C01_P, wbits=4, traffic=0.0, analog=True, resident=True),
]
BATCHES = [1, 64, 256, 1024]

def sequence(mix):
    """Work of one sequence of the mix."""
    n = mix['n_in'] + mix['n_out']
    kvb = 2 * M['d_kv'] * M['layers'] * ASSUME['kv_bits']               # bits of K and V per cached token
    return dict(n=n, counted=mix['n_out'] if mix['count'] == 'out' else n,
                mac_lin=n * LIN,
                mac_attn=M['layers'] * M['d'] * n * (n + 1),             # scores and weighted values over the causal triangle
                kv_bits=kvb * (sum(range(mix['n_in'] + 1, n + 1)) + 2 * n),   # every decode step reads the cache; one write, one prefill read
                passes=1 + mix['n_out'])                                 # weight passes: one prefill, one per generated token

def token_energy(design, mix, B, pess=False):
    """mJ per counted token, by part."""
    s = sequence(mix)
    e = (design.get('e_pess', design['e']) if pess else design['e']) * 1e-15
    wbits = LIN * design['wbits'] * design['traffic']
    parts = dict(
        array=s['mac_lin'] * e,
        weights=s['passes'] * wbits * (ASSUME['e_hbm_pj_bit'] * 1e-12 + (ASSUME['e_wr_fj_bit'] * 1e-15 if design['analog'] else 0)) / B,
        attention=s['mac_attn'] * ASSUME['e_attn_fj'] * 1e-15,
        kv=s['kv_bits'] * ASSUME['e_hbm_pj_bit'] * 1e-12)
    parts = {k: 1e3 * v / s['counted'] for k, v in parts.items()}
    parts['sum'] = sum(parts.values())
    parts['system'] = parts['sum'] * ASSUME['chip_overhead'] * ASSUME['system_overhead']
    return parts

def throughput(design, mix, B):
    """Counted tokens per second of one accelerator with ASSUME['bw_tb_s'] of HBM, and what bounds it."""
    s = sequence(mix)
    bw = ASSUME['bw_tb_s'] * 8e12
    wbits = LIN * design['wbits'] * design['traffic']
    t_mem = (s['passes'] * wbits + B * s['kv_bits']) / bw
    out = dict(tok_s_mem=B * s['counted'] / t_mem, t_batch=t_mem, kv_share=B * s['kv_bits'] / (s['passes'] * wbits + B * s['kv_bits']))
    if not design['analog']:                                             # weights flow through: area follows the MAC rate alone
        dg = SC['layer']['digital'][2 if design['wbits'] == 8 else 0]
        out['array_mm2'] = out['tok_s_mem'] * s['mac_lin'] / s['counted'] / (dg['tops_mm2'] / 2 * 1e12)
    if design['analog']:
        cells = ASSUME['array_rows'] * ASSUME['array_cols']
        loads = LIN / cells                                              # array loads per weight pass
        t_wr = ASSUME['array_rows'] * ASSUME['t_row_write_ns'] * 1e-9 if design['traffic'] > 0 else 0.0
        vec = B * s['n'] * ASSUME['t_vec_ns'] * 1e-9                     # all vectors of the batch through one loaded array
        if design['traffic'] > 0 and not design.get('resident'):
            busy = loads * (s['passes'] * t_wr * design['traffic'] + vec)    # array-seconds per batch
            out['arrays'] = busy / t_mem
            out['duty'] = loads * vec / busy                             # share of array time spent computing rather than being written
            out['array_mm2'] = out['arrays'] * cells * SC['layer']['analog']['nominal'][-1]['um2'] * 1e-6
        else:
            out['arrays'] = loads
            out['array_mm2'] = SC['token']['resident_mm2']
    return out

# ---------------------------------------------------------------- published reference points
SYSTEMS = [   # measured or claimed on a 70B model; power is the system's rated maximum where given
    dict(name='8x H100 server', tok_s=24525, n=8, kw=10.2, bw=3.35, wbits=8, mix='chat', kind='measured',
         note='MLPerf Inference v4.1, Llama 2 70B, offline; DGX H100 maximum power'),
    dict(name='8x B200 server', tok_s=8 * 11264, n=8, kw=14.3, bw=8.0, wbits=4, mix='chat', kind='measured',
         note='MLPerf v4.1 per-GPU result x 8, FP4; DGX B200 maximum power'),
    dict(name='GB200 NVL72 rack', tok_s=869203, n=72, kw=120.0, bw=8.0, wbits=4, mix='chat', kind='unverified',
         note='NVIDIA, unverified MLPerf v4.1 run; rack power about 120 kW'),
    dict(name='8x Sohu server (Etched)', tok_s=500000, n=8, kw=None, bw=6.0, wbits=8, mix='prefill', kind='claim',
         note='vendor claim, Llama 3 70B FP8, 2048 in / 128 out; power not disclosed; 144 GB HBM3E per chip'),
]
CHIPS = [     # datasheet peak arithmetic; 1 MAC = 2 operations
    dict(name='H100, FP8 dense', tflops=1979, w=700, mm2=814),
    dict(name='B200, FP8 dense', tflops=4500, w=1000, mm2=1600),
    dict(name='B200, FP4 dense', tflops=9000, w=1000, mm2=1600),
    dict(name='B300, FP4 dense', tflops=14000, w=1100, mm2=None),
    dict(name='TPU v4, bf16', tflops=275, w=170, mm2=None),
    dict(name='TPU v7 Ironwood, FP8', tflops=4614, w=1085, mm2=None, note='power = 10 MW pod / 9,216 chips'),
]
MACROS = [dict(name=r['name'], fj=r['fj'], tops_mm2=r['tops_mm2']) for r in SC['layer']['published']]

def references():
    out = dict(systems=[], chips=[], macros=MACROS)
    for s in SYSTEMS:
        mix = next(m for m in MIXES if m['key'] == s['mix'])
        q = sequence(mix)
        mac_tok = (q['mac_lin'] + q['mac_attn']) / q['counted']
        r = dict(s, per_acc=s['tok_s'] / s['n'], mac_per_token=mac_tok)
        if s['kw']:
            r['mj_token'] = 1e3 * s['kw'] * 1e3 / s['tok_s']
            r['fj_mac'] = r['mj_token'] * 1e-3 / mac_tok * 1e15
        # smallest batch that fits the memory bandwidth: weights once per pass
        passes_s = s['bw'] * 8e12 / (LIN * s['wbits'])
        r['min_batch'] = r['per_acc'] / (passes_s * q['counted'] / q['passes'])
        r['ptflops_used'] = r['per_acc'] * mac_tok * 2 / 1e15
        out['systems'].append(r)
    for c in CHIPS:
        out['chips'].append(dict(c, fj_mac=c['w'] / (c['tflops'] * 1e12 / 2) * 1e15, tops_w=c['tflops'] / c['w'],
                                 tops_mm2=c['tflops'] / c['mm2'] if c['mm2'] else None))
    return out

if __name__ == '__main__':
    res = dict(model=M, lin_mac=LIN, assume=ASSUME, mixes=[], refs=references(), designs=[{k: v for k, v in d.items()} for d in DESIGNS])
    print(f'linear multiply-accumulates per token: {LIN / 1e9:.1f} billion')
    for r in res['refs']['systems']:
        e = f"{r['mj_token']:7.1f} mJ/token  {r['fj_mac']:6.0f} fJ/MAC" if r.get('mj_token') else '      power not disclosed     '
        print(f"  {r['name']:26s} {r['per_acc']:9,.0f} tok/s per accelerator  {e}  batch >= {r['min_batch']:5.0f}  {r['ptflops_used']:.2f} PFLOPS used  [{r['kind']}]")
    for c in res['refs']['chips']:
        print(f"  {c['name']:26s} {c['fj_mac']:7.0f} fJ/MAC at chip peak   {c['tops_w']:5.1f} TOPS/W")
    for mix in MIXES:
        s = sequence(mix)
        rows = []
        print(f"\n{mix['name']}: {(s['mac_lin'] + s['mac_attn']) / s['counted'] / 1e9:.0f} billion MAC and {s['kv_bits'] / s['counted'] / 1e9:.2f} Gbit of cache traffic per counted token")
        for d in DESIGNS:
            for B in BATCHES:
                e, t = token_energy(d, mix, B), throughput(d, mix, B)
                row = dict(design=d['key'], name=d['name'], B=B, energy=e, thr=t)
                if d['analog']:
                    row['energy_pess'] = token_energy(d, mix, B, pess=True)
                rows.append(row)
                arr = f"  arrays {t['arrays']:7.1f} ({t['array_mm2']:8.0f} mm2)" if 'arrays' in t else f"  {t['array_mm2']:8.1f} mm2"
                print(f"  {d['name']:52s} B={B:5d}  array {e['array']:7.3f}  weights {e['weights']:8.3f}  attn {e['attention']:6.3f}  kv {e['kv']:6.3f}"
                      f"  sum {e['sum']:8.3f} mJ  system {e['system']:8.2f} mJ   {t['tok_s_mem']:10,.0f} tok/s{arr}")
        res['mixes'].append(dict(mix, seq=s, rows=rows))
    json.dump(res, open(os.path.join(ROOT, 'sim', 'results', 'ml_bench.json'), 'w'), indent=1)
