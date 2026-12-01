"""Finals of the TOPS/mm2 optimisation: python3 opt_final.py seeds | fresh | power  -> results/opt_final.json, opt_fresh.json, opt_power.json
Finalists: the best 3 of stage 1 + 2 (seed 1) per kind and corner. seeds: placement seeds 1..5, the median TOPS/mm2 at each corner decides. fresh: seeds 11..15, used in no selection, on the winners.
power: gate simulation (exact output check of every column) and energy of each winner's median-seed design; hold check."""
import os, sys, json, math, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import dflow as DF, opt, sta as S, gsim
RES, C6 = opt.RES, opt.C6
J = lambda f: json.load(open(os.path.join(RES, f)))
key = lambda r: (tuple(r['cfg']), r['ncol'], r['tx'])
def finalists(n=3):
    seen, R = set(), []
    for r in opt.ranked(J('opt_stage1.json') + J('opt_stage2.json')):       # the two abc targets often give the same netlist: keep one
        u = (r['kind'], r['ncol'], round(r['col'], 3), round(r['t']['ss_m40'], 6))
        if u not in seen:
            seen.add(u); R.append(r)
    k = {}
    for kind in ('native', 'd01'):
        for c in C6:
            for r in sorted((r for r in R if r['kind'] == kind), key=lambda r: -r['sc'][c])[:n]:
                k.setdefault((kind,) + key(r), 1)
    return list(k)
def one(a):
    cfg, ncol, txs, seed = a
    Tx = (0,) + tuple(t for t in txs if t)
    o = []
    for tx, t, ar, ff, d, ow in opt.design(f'fo_{os.getpid()}', cfg, seed, ncol, Tx):
        if tx in txs:
            o.append(dict(cfg=list(cfg), ncol=ncol, tx=tx, seed=seed, t=t, col=ar, ff=ff))
    return o
def run(keys, seeds, out):
    import multiprocessing as mp
    grp = {}
    for kind, cfg, ncol, tx in keys:
        grp.setdefault((cfg, ncol), set()).add(tx)
    with mp.Pool(3) as p:
        R = sum(p.map(one, [(cfg, n, sorted(t), s) for (cfg, n), t in grp.items() for s in seeds], chunksize=1), [])
    res = []
    for kind, cfg, ncol, tx in keys:
        rr = [r for r in R if key(r) == (cfg, ncol, tx)]
        sc = [dict(seed=r['seed'], t=r['t'], col=r['col'], ff=r['ff'], I=opt.score(kind, cfg[0], r['col'], r['t'], ncol)) for r in rr]
        ok = [x for x in sc if x['I'][0]]
        if len(ok) < len(seeds):
            print('dropped (an output unit cannot keep up in some seed):', kind, cfg, ncol, tx, len(ok)); continue
        med = {c: st.median(x['I'][1][c] for x in ok) for c in C6}
        m = {c: sorted(ok, key=lambda x: x['I'][1][c])[len(ok) // 2] for c in C6}
        res.append(dict(kind=kind, cfg=list(cfg), ncol=ncol, tx=tx, median=med, lo={c: min(x['I'][1][c] for x in ok) for c in C6}, hi={c: max(x['I'][1][c] for x in ok) for c in C6},
                        t={c: m[c]['t'][c] for c in C6}, seed={c: m[c]['seed'] for c in C6}, mm2={c: m[c]['I'][0]['total'] / 1e6 for c in C6}, lines={c: m[c]['I'][0]['lines'] for c in C6}))
    json.dump(res, open(os.path.join(RES, out), 'w'), indent=1)
    return res
def winners(n=1):
    R = J('opt_final.json')
    return {(kind, c): sorted((r for r in R if r['kind'] == kind), key=lambda r: -r['median'][c])[:n] for kind in ('native', 'd01') for c in C6}
def line(r, c):
    return '%.3f (%.3f..%.3f) bx %d %s %s lvl %d fa %s D %d ncol %d tx %s  t_clk %.2f  %.1f mm2' % (r['median'][c], r['lo'][c], r['hi'][c], *r['cfg'], r['ncol'], r['tx'], r['t'][c], r['mm2'][c])

# ------------------------------------------------------------------ energy, exact-output check, hold
def stimulus(bx, K, ncol, b=6):
    """bx-bit passes of 6-bit codes, most significant first, continuous: ports per clock, weight bits by (K col + row, bit), exact per-pass sums per column"""
    import derive as DV
    sets = []
    for si, (tag, mats) in enumerate(DV.stimulus_sets(b)):
        X, m = mats[0]
        P = opt.PASSES[bx]
        x = X[:60 // P, :K]
        seq = np.stack([np.sign(x) * ((np.abs(x) >> (bx * (P - 1 - p))) & (2 ** bx - 1)) for p in range(P)], 1).reshape(-1, K)
        sg = np.repeat((x < 0).astype(int), P, 0)                             # the sign bit stays up even when a digit is 0
        n = len(seq)
        ports = [{'x': sum((int(abs(seq[c % n, i])) | int(sg[(c + 1) % n, i]) << bx) << (i * (bx + 1)) for i in range(K)), 'wl': 0, 'wd': 0} for c in range(DV.N_CLK)]
        W = [m[:K, (3 + si + c) % m.shape[1]] for c in range(ncol)]
        wb = [[(abs(int(w[i])) >> q) & 1 if q < 3 else int(w[i] < 0) for q in range(4)] for w in W for i in range(K)]
        sets.append((tag, ports, wb, [seq @ w for w in W], n))
    return sets
def wpin(K):
    def f(n):
        p = n.split('.')
        c = int(p[0][1:]) if len(p) > 1 else 0
        _, i, b = p[-1].split('_')
        return K * c + int(i), int(b)
    return f
def power(a):
    kind, cfg, ncol, tx, seed = a
    import derive as DV
    d, ow = [(q[4], q[5]) for q in opt.design(f'fw_{kind}_{cfg[0]}_{ncol}', tuple(cfg), seed, ncol, (0, tx) if tx else (0,)) if q[0] == tx][0]
    bx, K = cfg[0], 64
    tt, l = d.sta('tt_25'), DF.lib('tt_25')
    acc, wts, ok, tot = {}, 0.0, 0, 0
    for si, (tag, ports, wb, ex, n) in enumerate(stimulus(bx, K, ncol)):
        for outp in (('y', 'z') if ncol > 1 and si == 0 else ('y',)):
            ys, tg, _ = gsim.run(d.nl, l, tt, f'fw{os.getpid()}_{si}{outp}', ports, wb, wpin(K), 2 * int(1000 * d.period('tt_25')['t_clk']), DV.WARM, out_port=outp)
            for c in range(1 if outp == 'y' else ncol - 1):
                dec = [None if y is None else ((((y >> (ow * c)) & (2 ** ow - 1)) + 2 ** (ow - 1)) % 2 ** ow) - 2 ** (ow - 1) for y in ys]
                lat, g, m = DV.check_latency(dec, ex[c if outp == 'y' else c + 1], DV.N_CLK)
                ok += g; tot += m
            if outp == 'y':
                DV.check_toggles(d, tg, ports, (kind, cfg))
                w = {'dense': 0.69 / 3, 'dn': 0.31 / 2}[tag]
                for k, v in tg.items():
                    acc[k] = acc.get(k, 0.0) + w * v
                wts += w
    tog = {k: v / wts for k, v in acc.items()}
    e, hold = {}, {}
    for c in C6:
        lc, a = DF.lib(c), d.sta(c)
        ck = DF.clock_tree(d.nff, d.nl.area, lc, d.density)
        p = S.Power(d.nl, lc, a, tog, ck['slew'])
        e[c] = dict(col=(p.total + ck['e_fj']) / ncol, clk_per_ff=(p.eclk + ck['e_fj']) / d.nff, leak_nw=p.leak_nw / ncol)
        # hold, worst case over direct flop-to-flop nets: clk-to-q (max-edge tables, so optimistic by the edge difference) - hold - skew
        h = lc.cells['sky130_fd_sc_hd__dfxtp_1']['pins']['D']['arcs']
        ht = [x['t'] for x in h if x['type'] == 'hold_rising'][0]
        w = 1e9
        for n_ in d.nl.seq:
            t_, con = d.nl.cells[n_]
            b = con.get('D')
            if lc.cells[t_]['seq'][0] == 'ff' and b in d.nl.driver and lc.cells[d.nl.cells[d.nl.driver[b][0]][0]]['seq']:
                if max(a.arr[b]) > -1e8:
                    w = min(w, min(a.arr[b]) - max(S.flut(ht[k], ck['slew'], a.slew[b][q]) for q, k in ((0, 'rise_constraint'), (1, 'fall_constraint'))) - DF.SKEW_FRAC * ck['latency'])
        hold[c] = w if w < 1e8 else None
    return dict(kind=kind, cfg=cfg, ncol=ncol, tx=tx, seed=seed, checked=[ok, tot], mean_tog=float(np.mean(list(tog.values()))), e=e, hold_ns=hold)
if __name__ == '__main__':
    w = sys.argv[1]
    if w == 'seeds':
        F = finalists()
        print(len(F), 'finalists')
        run(F, (1, 2, 3, 4, 5), 'opt_final.json')
        for (k, c), rr in winners(4).items():
            print(k, c)
            for r in rr:
                print('   ', line(r, c))
    elif w == 'fresh':
        ks = {}
        for (k, c), rr in winners(1).items():
            ks.setdefault((k, tuple(rr[0]['cfg']), rr[0]['ncol'], rr[0]['tx']), 1)
        run(list(ks), (11, 12, 13, 14, 15), 'opt_fresh.json')
        FR = J('opt_fresh.json')
        for (k, c), rr in winners(1).items():
            q = [x for x in FR if x['kind'] == k and key(x) == key(rr[0])]
            print(k, c, 'selected seeds %.3f' % rr[0]['median'][c], 'fresh seeds %s' % ('%.3f (%+.1f %%)' % (q[0]['median'][c], 100 * (q[0]['median'][c] / rr[0]['median'][c] - 1)) if q else 'dropped'))
    elif w == 'power':
        import multiprocessing as mp
        ks = {}
        for (k, c), rr in winners(1).items():
            r = rr[0]
            ks.setdefault((k, tuple(r['cfg']), r['ncol'], r['tx']), r['seed'][c])
        with mp.Pool(3) as p:
            P = p.map(power, [(k, list(cfg), n, tx, s) for (k, cfg, n, tx), s in ks.items()], chunksize=1)
        json.dump(P, open(os.path.join(RES, 'opt_power.json'), 'w'), indent=1)
        for q in P:
            print(q['kind'], q['cfg'], q['ncol'], q['tx'], 'checked', q['checked'], 'tog %.3f' % q['mean_tog'], 'fJ/MAC/pass tt %.0f' % (q['e']['tt_25']['col'] / 64), 'hold slack ns', {c: (round(v, 3) if v is not None else None) for c, v in q['hold_ns'].items()})
            assert q['checked'][0] == q['checked'][1], 'a simulated output differs from the exact sum'
