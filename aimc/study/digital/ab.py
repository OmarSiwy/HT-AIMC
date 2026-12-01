"""Values A (TOPS at 256 x 256) and B (TOPS/mm2 x 100 mm2, inclusive) of every digital row, with TOPS/W. python3 ab.py small | rows | table
small : block adders, output units, accumulators again, with the outer wires as long as a column block (EXT um) instead of the block's own side.
rows  : the 9 first-report architectures resized with every endpoint timed (5 seeds), the density winners, gate simulation and power of each, endpoint audit."""
import os, sys, json, math, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import dflow as DF, gen, opt, sta as S
RES, C6, K_ = opt.RES, DF.CORNERS, 64
J = lambda f: json.load(open(os.path.join(RES, f)))
EXT = 486.0                                                              # um, edge of the largest column block reported (sqrt of native_fast's 236209 um2): distance between neighbouring blocks
PLL = 0.05
class Far(DF.Design):
    inreg = False
    def ends(self, l):
        if not self.ends_on:
            return None
        cl = DF.C_UM * max(self.side, EXT) + 0.003                       # 3 fF: input pin of the next stage (syn.py's allowance)
        return dict(load=cl, wire_rc=0.69 * 0.5 * DF.R_UM * max(self.side, EXT) * cl)
    def port(self, l):
        if self.inreg:
            return -1e9, 0.05
        return S.port_timing(l, DF.C_UM, EXT, 0.01, DF.R_UM, clk_slew=self.cks(l))
class FarR(Far):
    inreg = True
def small_one(a):
    n, seg = a
    txt, top = {'outq17': (gen.outq(17, seg), 'outq'), 'outq13': (gen.outq(13, seg), 'outq'), 'add17': (gen.acc2(17, 3, seg), 'acc2'),
                'outq17r': (gen.outq(17, seg, inreg=True), 'outq'), 'outq13r': (gen.outq(13, seg, inreg=True), 'outq')}[n]
    r = []
    for Dp in (400, 4000):
        d = (FarR if n.endswith('r') or n == 'add17' else Far)(f'sm3_{n}', txt, top, 1, 0, Dp, seed=1, ends=True, passes=20)
        e = {}
        for c in C6:
            l, t = DF.lib(c), d.sta(c)
            e[c] = (S.Power(d.nl, l, t, {b: 0.5 for b in t.cap}, d.cks(l)).total + DF.clock_tree(d.nff, d.nl.area, l, d.density)['e_fj'])
        r.append(dict(block=n.rstrip('r'), inreg=n.endswith('r'), seg=seg, D=Dp, ff=d.nff, t={c: d.period(c)['t_clk'] for c in C6}, e=e,
                      area=opt.area_total(d) + (17 * opt.cell('buf_4') / d.density if n.startswith('outq') and not n.endswith('r') else 0)))   # the assumed input drivers are paid for
    return r
_S = None
def pick(block, t):
    """smallest that keeps up at every corner, else the fastest (then the tile clock is the block's)"""
    global _S
    _S = _S or J('ab_small.json')
    b = [r for r in _S if r['block'] == block]
    ok = [r for r in b if all(r['t'][c] <= t[c] for c in C6)]
    return min(ok, key=lambda r: r['area']) if ok else min(b, key=lambda r: max(r['t'][c] / t[c] for c in C6))

def tile(kind, bx, P, col, ff_col, t, e_col=None, leak=None, clk_ff=None):
    """values A, B, TOPS/W and the area lines of one design at every corner. kind native | d01 | a10 (16-row blocks)"""
    nb = {'native': 4, 'd01': 4, 'a10': 16}[kind]
    add, oq = pick('add17', t), pick('outq17' if kind == 'native' else 'outq13', t)
    n_oq, n_add = (1 if kind == 'native' else nb), (nb - 1) + (P - 1)       # block adders + pass recombination (native has one pass)
    dens, B = DF.DENSITY, 256 * nb
    rows = 256 // nb
    tc = {c: max(t[c], add['t'][c], oq['t'][c]) for c in C6}
    bits, W, g = 256 * (4 if kind == 'a10' else bx + 1), math.sqrt(B * col), 16
    L = dict(columns=B * col, output_units=256 * n_oq * oq['area'], block_and_pass_adders=256 * n_add * add['area'],
             est_weight_write=B * (rows * opt.cell('buf_1') + 16 * opt.cell('buf_4')) / dens,
             est_input_tree=(bits * (2 * g - 2) * opt.cell('dfxtp_1') + bits * 4 * W / 2 / 400.0 * opt.cell('buf_4')) / dens,
             est_output_deskew=g * g * (g - 1) / 2 * 8 * opt.cell('dfxtp_1') / dens, est_top_clock=B * 2 * opt.cell('clkbuf_16') / dens, est_clock_generator=PLL * 1e6)
    if kind == 'a10':
        L['est_row_skew'] = nb * rows * (rows - 1) / 2 * 4 * opt.cell('dfxtp_1') / dens
    mm2 = sum(L.values()) / 1e6
    o = {}
    for c in C6:
        A = 131.072 / (P * tc[c])
        o[c] = dict(t_vec=P * tc[c], A=A, B=A / mm2 * 100)
        if e_col:
            reg = sum(L.get(k, 0) for k in ('est_input_tree', 'est_output_deskew', 'est_row_skew')) * dens / opt.cell('dfxtp_1')
            ev = P * (B * e_col[c] + 256 * (n_oq * oq['e'][c] + n_add * add['e'][c]) + reg * clk_ff[c] * 1.35) * 1e-15
            o[c].update(tops_w=131072 / (ev + B * leak[c] * 1e-9 * P * tc[c] * 1e-9) / 1e12, e_vec_nJ=ev * 1e9)
    return dict(mm2=mm2, lines=L, limited_by_block=[c for c in C6 if tc[c] > t[c] + 1e-9], v=o, small=dict(add=add['seg'], oq=oq['seg']))

def audit(d):
    """every flop D pin and every output bit must have a timed arrival; returns the classes of those that have none"""
    a = d.sta('ss_m40'); x = set(d.nl.ports['x'][1]); n, bad = 0, {}
    for c in d.nl.seq:
        t, con = d.nl.cells[c]
        if d.nl.lib.cells[t]['seq'][0] != 'ff':
            continue
        n += 1; b = con['D']
        if isinstance(b, str) or max(a.arr.get(b, [-1e9])) < -1e8:
            k = 'constant' if isinstance(b, str) else 'x port (timed at the xo endpoint of the previous column)' if b in x else 'UNTIMED'
            bad[k] = bad.get(k, 0) + 1
    out = [b for p, (q, bits) in d.nl.ports.items() if q == 'output' for b in bits if not isinstance(b, str)]
    u = [b for b in out if b not in a.su]
    return dict(flops=n, untimed=bad, output_bits=len(out), output_bits_untimed=len(u))

SEG = {1: 2, 2: 4, 3: 6, 4: 8, 0: None}; FA = {'None': None, 'True': True, 'False': False}
def build(r, seed):
    s, m, l, f, Dp = r['cfg']
    txt = gen.sa_column(r['K'], m)[0] if s == 'sa' else gen.column(r['K'], r['bx'], 3, s, m, int(l), FA[f], cpaseg=SEG[int(l)])[0]
    return DF.Design('fin_' + r['name'], txt, 'col', r['K'], r['bx'], int(Dp), xfield=r['bx'] + 1 if s != 'sa' else 4, seed=seed, ends=True)
def seeds1(a):
    r, s = a
    d = build(r, s)
    return dict(name=r['name'], seed=s, t={c: d.period(c)['t_clk'] for c in C6}, col=opt.area_total(d), ff=d.nff)
def sim(a):
    """gate simulation (exact check + stimulus-rate check), power per column at every corner, audit"""
    import derive as DV
    tag, r, seed, mode = a
    d = build(r, seed)
    tt = d.sta('tt_25')
    sets = DV.stimulus_sets(6)
    if r['kind'] == 'a10':
        tog, ok, n = (DV.activity_sa if mode != 'split' else sa_split)(d, tt, sets, r['K'], 60)
    else:
        tog, ok, n = DV.activity(d, r['kind'], r['bx'], r['K'], tt, sets, 60)
    assert ok == n and n > 0, (tag, ok, n)
    return dict(tag=tag, checked=[ok, n], audit=audit(d), **energy(d, tog, 1))
def energy(d, tog, ncol):
    e, lk, ck = {}, {}, {}
    for c in C6:
        l, a = DF.lib(c), d.sta(c); t = DF.clock_tree(d.nff, d.nl.area, l, d.density)
        p = S.Power(d.nl, l, a, tog, t['slew'])
        e[c], lk[c], ck[c] = (p.total + t['e_fj']) / ncol, p.leak_nw / ncol, (p.eclk + t['e_fj']) / d.nff
    return dict(e=e, leak=lk, clk_ff=ck)
def sa_split(d, sta, sets, NR, V):
    """a10 with the 'split' mapping: positive and negative part in separate passes, two 4-bit digits each (floor.py digits, b = 6: |x| & 15, and 15 x (|x| >> 4)); same checks as derive.activity_sa"""
    import derive as DV, gsim
    acc, ok, tot, wts = {}, 0, 0, 0.0
    for si, (tag, mats) in enumerate(sets):
        X, m = mats[0]; x = X[:V // 4, :NR]
        pos, neg = np.maximum(x, 0), np.maximum(-x, 0)
        seq = np.stack([pos & 15, (pos >> 4) * 15, neg & 15, (neg >> 4) * 15], 1).reshape(-1, NR); n = len(seq); w = m[:NR, 3 + si]
        ports = [{'x': sum(int(seq[(c - i) % n, i]) << (4 * i) for i in range(NR)), 'wl': 0, 'wd': 0} for c in range(DV.N_CLK)]
        wb = [[(abs(int(w[i])) >> b) & 1 if b < 3 else int(w[i] < 0) for b in range(4)] for i in range(NR)]
        ys, tg, _ = gsim.run(d.nl, DF.lib('tt_25'), sta, f'sp_{si}_{os.getpid()}', ports, wb, DV.weight_pin, 2 * int(1000 * d.period('tt_25')['t_clk']), DV.WARM)
        DV.check_toggles(d, tg, ports, 'a10 split')
        _, g, k = DV.check_latency(ys, seq @ w, DV.N_CLK); ok += g; tot += k
        f = {'dense': 0.69 / 3, 'dn': 0.31 / 2}[tag]; wts += f
        for q, v in tg.items():
            acc[q] = acc.get(q, 0.0) + f * v
    return {k: v / wts for k, v in acc.items()}, ok, tot
if __name__ == '__main__':
    import multiprocessing as mp
    if sys.argv[1] == 'small':
        with mp.Pool(3) as p:
            R = sum(p.map(small_one, [(n, s) for n in ('outq17', 'outq13', 'add17', 'outq17r', 'outq13r') for s in (2, 3, 5, 9, 17)], chunksize=1), [])
        json.dump(R, open(os.path.join(RES, 'ab_small.json'), 'w'), indent=1)
        old = {(r['block'], r['seg'], r['D']): r for r in J('opt_small.json')}
        for r in R:
            q = old[r['block'], r['seg'], r['D']] if not r['inreg'] else r
            print(r['block'], 'inreg' if r['inreg'] else '', r['seg'], r['D'], 'area %.0f -> %.0f' % (q['area'], r['area']), {c: '%.2f -> %.2f' % (q['t'][c], r['t'][c]) for c in ('tt_25', 'ss_m40', 'ff_m40')})
    elif sys.argv[1] == 'rows':
        R = J('derived.json')['designs']
        with mp.Pool(3) as p:
            raw = p.map(seeds1, [(r, s) for r in R for s in (1, 2, 3, 4, 5)], chunksize=1)
            json.dump(raw, open(os.path.join(RES, 'ab_seeds.json'), 'w'), indent=1)
            med = {r['name']: sorted((x for x in raw if x['name'] == r['name']), key=lambda x: x['t']['ss_m40'])[2] for r in R}
            jobs = [(r['name'], r, med[r['name']]['seed'], 'off') for r in R] + [(r['name'] + '|split', r, med[r['name']]['seed'], 'split') for r in R if r['kind'] == 'a10']
            pw = p.map(sim, jobs, chunksize=1)
        json.dump(pw, open(os.path.join(RES, 'ab_power.json'), 'w'), indent=1)
        for q in pw:
            print(q['tag'], 'checked', q['checked'], 'fJ per column and clock tt %.0f' % q['e']['tt_25'], 'audit', q['audit'], flush=True)
