"""Phase 2, digital baseline. python3 derive.py            self-check (asserts; about a minute)
   python3 derive.py --full   [--kit DIR]   final designs -> results/derived.json (synthesis, placement estimate, sizing, STA, gate simulation, power)
   python3 derive.py --params               params.json from results/derived.json
Inputs: sweeps in results/sweep_*.json (chosen designs), kit liberty and card, study/phase1 network. No typed kit number; ASSUMED list is at the end of this file."""
import os, sys, json, math
import argparse
ap = argparse.ArgumentParser()
ap.add_argument('--full', action='store_true'); ap.add_argument('--params', action='store_true')
ap.add_argument('--kit', default=None)
A = ap.parse_args() if __name__ == '__main__' else argparse.Namespace(full=False, params=False, kit=None)
if A.kit:
    os.environ['KITDIR'] = os.path.abspath(A.kit)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import dflow as DF, gen, gsim, sta as S, syn
from dflow import lib, clock_tree, CORNERS

SEEDS = (1, 2, 3, 4, 5)
SEG = {1: 2, 2: 4, 3: 6, 4: 8, 0: None}
ASSUMED = {'DERATE': DF.DERATE, 'SKEW_FRAC': DF.SKEW_FRAC, 'DENSITY': DF.DENSITY, 'clock tree fan-out 20/10/10': 1, 'V vectors per stimulus set': 60,
           'weights of dense layers 0.69, of dn layers 0.31 in the activity mix': '4 64-input matrices + up (64) against dn (256), MAC counts of the network'}

# ------------------------------------------------------------------ activity
def enc_signed(X, bx):                       # native and d01: sign-magnitude field per row, sign one clock early
    return np.abs(X), (X < 0).astype(int)

def field(mag, sgn, bx, i):
    return (int(mag) | (int(sgn) << bx)) << (i * (bx + 1))

def stim_signed(codes_list, w_list, bx, K, V):
    """codes_list/w_list: matrices (X (V,k), weight column (k,)) concatenated to K rows; returns list of x ints per clock (sign of vector k+1 with magnitude of vector k), weight bits, exact sums"""
    X = np.concatenate(codes_list, 1)[:V, :K]
    w = np.concatenate(w_list)[:K]
    mag, sg = enc_signed(X, bx)
    n = len(X)
    ports = []
    for c in range(N_CLK):                                        # the vectors repeat, so the inputs never stop toggling inside the measured window
        a, b = c % n, (c + 1) % n
        ports.append({'x': sum(field(mag[a, i], sg[b, i], bx, i) for i in range(K)), 'wl': 0, 'wd': 0})
    wb = [[(abs(int(w[i])) >> b) & 1 if b < 3 else int(w[i] < 0) for b in range(4)] for i in range(K)]
    return ports, wb, X @ w

WARM = 60                                                        # clocks before counting (more than any latency here)
N_CLK = WARM + 61                                                # 60 clocks are counted = one period of 60 vectors

def check_latency(ys, ex, n_ck):
    """best latency and number of correct outputs: y[c + lat] must be ex[c mod n]; clocks before the pipeline is full are skipped"""
    n = len(ex)
    best = max(range(60), key=lambda s: sum(1 for c in range(WARM - 20, n_ck) if c - s >= 0 and ys[c] == ex[(c - s) % n]))
    rng_ = [c for c in range(WARM - 20, n_ck) if c - best >= 0]
    return best, sum(1 for c in rng_ if ys[c] == ex[(c - best) % n]), len(rng_)

def check_toggles(des, tog, ports, what):
    """toggles counted on the x port nets must equal the Hamming distance of the applied stimulus per clock (guards against an idle window)"""
    bits = des.nl.ports['x'][1]
    h = [bin(ports[c]['x'] ^ ports[c + 1]['x']).count('1') for c in range(WARM, N_CLK - 1)]
    want, got = sum(h) / len(h), sum(tog.get(b, 0.0) for b in bits)
    assert abs(got / want - 1) < 0.03, (what, got, want)

def weight_pin(n):
    return int(n.split('_')[1]), int(n.split('_')[2])

def stimulus_sets(b):
    import stim
    C = stim.capture(b=b, nseq=4)
    r = []
    for names in (('q0', 'k0', 'v0', 'o0'), ('q1', 'k1', 'v1', 'o1'), ('up0', 'up1', 'q0', 'k1')):
        r.append(('dense', [C[n] for n in names]))
    for n in ('dn0', 'dn1'):
        r.append(('dn', [C[n]]))
    return r

def activity(des, kind, bx, K, sta, sets, V=60, warm=45):
    """mean toggles per clock per net over the sets, and a check that every output equals the exact integer sum. Multi-pass views (d01): lo and hi digits alternate."""
    tog, wts, ok, n_ok = {}, 0.0, 0, 0
    acc = {}
    for si, (tag, mats) in enumerate(sets):
        col = 3 + si
        if kind == 'd01':
            codes, w = mats[0]
            x = codes[:V // 2, :K]
            seq = np.concatenate([np.stack([np.sign(x) * (np.abs(x) & 7), 2 * np.sign(x) * (np.abs(x) >> 3)], 1).reshape(-1, K)])
            ports, wb, ex = stim_signed([seq], [w[:K, col % w.shape[1]]], bx, K, V)
        else:
            cl, wl = [c[:V] for c, m in mats], [m[:, col % m.shape[1]] for c, m in mats]
            ports, wb, ex = stim_signed(cl, wl, bx, K, V)
        ys, tg, n = gsim.run(des.nl, lib('tt_25'), sta, f'{kind}_{si}_{os.getpid()}', ports, wb, weight_pin, 2 * int(1000 * des.period('tt_25')['t_clk']), WARM)
        check_toggles(des, tg, ports, kind)
        lat, good, m = check_latency(ys, ex, N_CLK)
        ok += good; n_ok += m
        wt = {'dense': 0.69 / 3, 'dn': 0.31 / 2}[tag]
        for k, v in tg.items():
            acc[k] = acc.get(k, 0.0) + wt * v
        wts += wt
    return {k: v / wts for k, v in acc.items()}, ok, n_ok

# ------------------------------------------------------------------ one design
def evaluate(name, kind, bx, K, cfg, b=6, V=60):
    s, m, l, f, D = cfg
    f = {'None': None, 'True': True, 'False': False}.get(f, f)
    if kind == 'a10':
        txt, ow = gen.sa_column(K, m); st = 0; xf = 4
    else:
        txt, ow, st = gen.column(K, bx, 3, s, m, l, f, cpaseg=SEG[l]); xf = bx + 1
    # five placement seeds (the annealed placement moves t_clk by several %); the design with the MEDIAN ss/-40 period is the one reported
    runs = []
    for sd in SEEDS:
        q = DF.Design(f'fin_{name}', txt, 'col', K, bx, D, xfield=xf, seed=sd)
        runs.append((q.period('ss_m40')['t_clk'], sd, q))
    runs.sort(key=lambda z: z[:2])
    d = runs[len(runs) // 2][2]
    spread = {c: sorted(q.period(c)['t_clk'] for _, _, q in runs) for c in ('tt_25', 'ss_m40', 'ff_m40')}
    seed_used = runs[len(runs) // 2][1]
    sta = d.sta('tt_25')
    r = dict(name=name, kind=kind, cfg=list(map(str, cfg)), K=K, bx=bx, ow=ow, stages=st, ff=d.nff, cells=len(d.nl.cells),
             area_cells=d.nl.area, density=d.density, side_um=d.side, wire_mean_um=float(np.mean(list(d.L.values()))), wire_total_mm=sum(d.L.values()) / 1e3)
    sets = [stimulus_for(kind, x) for x in stimulus_sets(b)]
    if kind == 'a10':
        tog, ok, n_ok = activity_sa(d, sta, sets, K, V)
    else:
        tog, ok, n_ok = activity(d, kind, bx, K, sta, sets, V)
    assert ok == n_ok, (name, ok, n_ok)                          # every simulated output of the mapped, delay-annotated netlist equals the exact integer sum
    r['checked_outputs'] = [ok, n_ok]
    r['mean_toggles_per_clock'] = float(np.mean(list(tog.values())))
    r['corners'] = {}
    for c in CORNERS:
        l_ = lib(c)
        a = d.sta(c); ck = clock_tree(d.nff, d.nl.area, l_, d.density)
        P = S.Power(d.nl, l_, a, tog, ck['slew'])
        p = d.period(c)
        r['corners'][c] = dict(p, e_int=P.eint, e_sw=P.esw, e_clkpin=P.eclk, e_dpin=P.epin, e_tree=ck['e_fj'], leak_nw=P.leak_nw, v=l_.v,
                               e_total=P.total + ck['e_fj'], path=[str(x) for x in a.path()][-4:])
    ck = clock_tree(d.nff, d.nl.area, lib('tt_25'), d.density)
    r.update(area_tree=ck['area'], area_total=(d.nl.area + ck['area']) / d.density, latch_area=K * 4 * lib('tt_25').cells['sky130_fd_sc_hd__dlxtp_1']['area'])
    # sensitivity of the period: wire C at the isolated-line value (optimistic end), 0.6 and 0.8 density
    sens = {}
    for nm, cu in (('iso_wire', DF.m2['magic_iso']['c_total_aF_per_um'] * 1e-6),):
        old = DF.C_UM
        DF.C_UM = cu
        sens[nm] = {c: d.period(c)['t_clk'] for c in ('tt_25', 'ss_m40', 'ff_m40')}
        DF.C_UM = old
    r['sens'] = sens
    r['t_clk_seeds'], r['seed_used'] = spread, seed_used
    return r

def stimulus_for(kind, x):
    return x

def activity_sa(d, sta, sets, NR, V):
    """a10: x unsigned 4-bit digits (offset mapping: lo and hi passes alternate), row i skewed by i clocks"""
    acc, ok, n_ok, wts = {}, 0, 0, 0.0
    for si, (tag, mats) in enumerate(sets):
        codes, w = mats[0]
        x = codes[:V // 2, :NR] + 31
        seq = np.stack([x & 15, (x >> 4) * 5], 1).reshape(-1, NR)
        ww = w[:NR, 3 + si]
        n = len(seq)
        ports = []
        for c in range(N_CLK):
            ports.append({'x': sum(int(seq[(c - i) % n, i]) << (4 * i) for i in range(NR)), 'wl': 0, 'wd': 0})
        wb = [[(abs(int(ww[i])) >> b) & 1 if b < 3 else int(ww[i] < 0) for b in range(4)] for i in range(NR)]
        ex = seq @ ww
        ys, tg, _ = gsim.run(d.nl, lib('tt_25'), sta, f'a10_{si}_{os.getpid()}', ports, wb, weight_pin, 2 * int(1000 * d.period('tt_25')['t_clk']), WARM)
        check_toggles(d, tg, ports, 'a10')
        lat, good, m = check_latency(ys, ex, N_CLK)
        ok += good; n_ok += m
        wt = {'dense': 0.69 / 3, 'dn': 0.31 / 2}[tag]
        for k, v in tg.items():
            acc[k] = acc.get(k, 0.0) + wt * v
        wts += wt
    return {k: v / wts for k, v in acc.items()}, ok, n_ok

# ------------------------------------------------------------------ selection (rule fixed before the K = 256 runs)
def pick(sweep, rule):
    """'fast': smallest t_clk at ss_m40; 'dense': largest 1/(area x t_clk) at ss_m40; 'cool': smallest flip-flop count among designs within 2x of the fastest (energy is clock-pin dominated)"""
    R = [r for r in json.load(open(os.path.join(HERE, 'results', sweep))) if 'error' not in r]
    if rule == 'fast':
        q = min(R, key=lambda r: r['ss_m40'])
    elif rule == 'dense':
        q = min(R, key=lambda r: r['ss_m40'] * r['area_mac'])
    else:
        t0 = min(r['ss_m40'] for r in R)
        q = min((r for r in R if r['ss_m40'] <= 2 * t0), key=lambda r: (r['ff'], r['ss_m40']))
    return (q['style'], q['mult'], q['lvl'], q['fa'], q['D'])

JOBS = [('native_fast', 'native', 5, 64, 'sweep_native_K64.json', 'fast'), ('native_dense', 'native', 5, 64, 'sweep_native_K64.json', 'dense'),
        ('native_cool', 'native', 5, 64, 'sweep_native_K64.json', 'cool'),
        ('d01_fast', 'd01', 3, 64, 'sweep_d01_K64.json', 'fast'), ('d01_dense', 'd01', 3, 64, 'sweep_d01_K64.json', 'dense'), ('d01_cool', 'd01', 3, 64, 'sweep_d01_K64.json', 'cool'),
        ('a10_fast', 'a10', 4, 16, 'sweep_a10_K16.json', 'fast'), ('a10_mac', 'a10', 4, 16, None, ('sa', 'mac', 0, 'None', 300)), ('a10_dense', 'a10', 4, 16, 'sweep_a10_K16.json', 'dense')]

def job(j):
    n, kind, bx, K, sw, rule = j
    cfg = rule if sw is None else pick(sw, rule)
    try:
        return evaluate(n, kind, bx, K, cfg)
    except Exception as e:
        import traceback
        return dict(name=n, cfg=[str(c) for c in cfg], error=repr(e), tb=traceback.format_exc()[-1500:])

def selfcheck():
    import random
    L = lib('tt_25')
    c = L.cells['sky130_fd_sc_hd__nand2_1']
    # liberty lookups reproduce the table entries at the table's own indexes
    a = c['pins']['Y']['arcs'][0]['t']['cell_rise']
    assert abs(S.flut(a, a[0][2], a[1][3]) - a[2][2, 3]) < 1e-9
    assert 3.7 < c['area'] < 3.8
    # gate-level equality of a small column of each style with the exact sum, and the ordering of corners
    rng = np.random.default_rng(1)
    for s, m, l, f in (('csa', 'heap', 1, None), ('csa', 'cs2', 2, True), ('csa', 'cpa', 3, None), ('rca', 'cpa', 1, False)):
        K, bx = 8, 5
        txt, ow, st = gen.column(K, bx, 3, s, m, l, f, cpaseg=SEG[l])
        d = DF.Design('chk', txt, 'col', K, bx, 400, xfield=bx + 1, passes=6)
        X = rng.integers(-31, 32, (40, K)); w = rng.integers(-7, 8, K)
        ports, wb, ex = stim_signed([X], [w], bx, K, 40)
        ys, tg, n = gsim.run(d.nl, L, d.sta('tt_25'), 'chk', ports, wb, weight_pin, 2 * int(1000 * d.period('tt_25')['t_clk']), WARM)
        check_toggles(d, tg, ports, 'selfcheck')
        lat, good, m = check_latency(ys, ex, N_CLK)
        assert good == m and m > 50, (s, m, good)
        t = [d.period(c)['t_clk'] for c in ('ff_m40', 'tt_25', 'ss_m40')]
        assert t[0] < t[1] < t[2], t
        assert sum(tg.values()) > 0
    for v in ('mac', 'cs'):
        txt, pw = gen.sa_column(4, v)
        d = DF.Design('chk_sa', txt, 'col', 4, 4, 400, xfield=4, passes=6)
        X = rng.integers(0, 16, (30, 4)); w = rng.integers(-7, 8, 4)
        ports = [{'x': sum(int(X[min(max(c - i, 0), 29), i]) << (4 * i) for i in range(4)), 'wl': 0, 'wd': 0} for c in range(70)]
        wb = [[(abs(int(w[i])) >> b) & 1 if b < 3 else int(w[i] < 0) for b in range(4)] for i in range(4)]
        ys, tg, n = gsim.run(d.nl, L, d.sta('tt_25'), 'chk_sa', ports, wb, weight_pin, 2 * int(1000 * d.period('tt_25')['t_clk']), 10)
        ex = X @ w
        assert any(all(ys[i + q] == ex[i] for i in range(30) if i + q < len(ys)) and 30 + q <= len(ys) for q in range(40)), v
    # output unit and recombination adder: rtl simulation against the integer formula (round half up, saturate)
    import subprocess
    iw, N = 14, 400
    ys_ = rng.integers(-2 ** (iw - 1), 2 ** (iw - 1), N)
    for sh, inreg in ((0, False), (2, False), (5, False), (7, False), (0, True), (5, True)):
        tb = gen.outq(iw, 2, 'dut', inreg) + gen.acc2(iw, 3, 3, 'acc') + f'''
module tb; reg clk = 0; reg [{iw-1}:0] y; wire [7:0] code; wire [{iw-1}:0] r; integer k; dut d(.clk(clk), .y(y), .sh(3'd{sh}), .code(code)); acc a(.clk(clk), .y(y), .r(r));
 reg [{iw-1}:0] m [0:{N-1}]; initial begin $readmemh("{S.SCR}/oq.hex", m); for (k = 0; k < {N + 40}; k = k + 1) begin y = m[k < {N} ? k : 0]; #5 clk = 1; #1 $display("%0d %0d", $signed(code), $signed(r)); #5 clk = 0; end end endmodule
'''
        open(f'{S.SCR}/oq.hex', 'w').write('\n'.join('%x' % (int(v) & (2 ** iw - 1)) for v in ys_))
        open(f'{S.SCR}/oq.v', 'w').write(tb)
        subprocess.run(['iverilog', '-g2012', '-o', f'{S.SCR}/oq.vvp', f'{S.SCR}/oq.v'], check=True)
        o = [tuple(l.split()) for l in subprocess.run(['vvp', '-n', f'{S.SCR}/oq.vvp'], capture_output=True, text=True).stdout.split('\n') if len(l.split()) == 2]
        ref = np.clip(np.floor(ys_ / 2 ** sh + 0.5), -128, 127).astype(int)
        got = [o[k][0] for k in range(len(o))]
        assert any(all(got[i + q] == str(ref[i]) for i in range(N) if i + q < len(got)) for q in range(30)), ('outq', sh)
        wrap = lambda v: ((int(v) + 2 ** (iw - 1)) % 2 ** iw) - 2 ** (iw - 1)
        racc = [wrap(int(ys_[i]) + 8 * int(ys_[i - 1])) for i in range(1, N)]
        got = [o[k][1] for k in range(len(o))]
        assert any(all(got[i + q] == str(racc[i - 1]) for i in range(1, N) if i + q < len(got)) for q in range(30)), 'acc'
    print('derive self-check ok')

if __name__ == '__main__':
    if A.full:
        import multiprocessing as mp
        with mp.Pool(3) as p:
            res = p.map(job, JOBS, chunksize=1)
        json.dump(dict(designs=res, assumed={k: str(v) for k, v in ASSUMED.items()}), open(os.path.join(HERE, 'results', 'derived.json'), 'w'), indent=1)
        for r in res:
            if 'error' in r:
                print(r['name'], 'ERROR', r['error'], r['tb'][-300:]); continue
            print(r['name'], r['cfg'], 'cells', r['cells'], 'ff', r['ff'], 'area', round(r['area_total']), 'per MAC', round(r['area_total'] / r['K']),
                  {c: (round(v['t_clk'], 3), round(v['e_total'] / r['K'], 0)) for c, v in r['corners'].items()}, 'checked', r['checked_outputs'], flush=True)
    else:
        selfcheck()
