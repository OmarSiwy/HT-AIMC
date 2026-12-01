"""TOPS/mm2 optimisation (study/AREA.md). python3 opt.py small | stage1 | stage2 | final   (in this order; results/opt_*.json)
All designs: ends=True (every register endpoint timed). Objective, fixed before stage 1 was run: passes x t_clk x inclusive area, at each corner separately.
small : library of block adders, output units and multi-pass accumulators at several pipeline depths; a design uses the smallest set that keeps up at every corner.
stage1: seed 1, word formats bx = 5 (1 pass), 3 (2), 2 (3), 1 (5); trees; abc targets; period targets T = {fastest, 1.15, 1.35, 1.7 x fastest}.
stage2: best of stage 1 per corner and tile kind, plus x registers shared by 2 and 4 columns (seed 1). final: 5 seeds (1..5), median; fresh seeds 11..15 on the winners."""
import os, sys, json, math, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dflow as DF, gen, sta as S, syn
RES = os.path.join(DF.HERE, 'results')
C6 = DF.CORNERS
SEG = {1: 2, 2: 4, 3: 6, 4: 8, 0: None}
PASSES = {5: 1, 3: 2, 2: 3, 1: 5}                                         # 5 magnitude bits, bx per pass
TX = (0, 1.15, 1.35, 1.7)
def area_total(d):
    return (d.nl.area + DF.clock_tree(d.nff, d.nl.area, DF.lib('tt_25'), d.density)['area']) / d.density

def design(tag, cfg, seed, ncol=1, Tx=TX):
    """[(tx, {corner: t_clk}, area per column um2 placed, ff per column, design)] for each period target; the placement is shared, the sizing starts from the same netlist"""
    bx, s, m, l, f, Dp = cfg
    K = 64
    txt, ow, st = gen.column(K, bx, 3, s, m, l, f, cpaseg=SEG[l]) if ncol == 1 else gen.shared_cols(K, bx, 3, s, m, l, f, ncol, cpaseg=SEG[l])
    d0 = DF.Design(tag, txt, 'col', K, bx, Dp, xfield=bx + 1, seed=seed, ends=True, quick=True)
    l_ = DF.lib('ss_m40')
    for rd in range(2):                                                  # the same two timing-driven refinements as Design() makes
        d0.nl.order_cache = d0.nl.order()
        pa = d0.port(l_)
        a = S.STA(d0.nl, l_, d0.L, DF.C_UM, DF.R_UM, d0.cks(l_), pa[0], pa[1], xo_wire=DF.C_UM * d0.side, ends=d0.ends(l_))
        sl = a.slacks(a.worst)
        d0.L = S.refine(d0.pst, {b: 1 + 6 * max(0.0, 1 - x / (0.35 * a.worst)) for b, x in sl.items()}, seed=100 * seed + rd + 2, moves=600, t0=0.01)
    types, L0, side0, out, tmin = dict(d0.nl.cells), d0.L, d0.side, [], None
    for tx in Tx:
        d = copy.copy(d0); d.nl = copy.copy(d0.nl); d.nl.cells = dict(types); d.L, d.side = L0, side0
        pa = d.port(l_)
        bt = S.resize(d.nl, l_, d.L, DF.C_UM, DF.R_UM, DF.EX, (tx * tmin if tx else 0.0), passes=30, clk_slew=d.cks(l_), port_arr=pa[0], port_slew=pa[1], xo_wire=DF.C_UM * d.side, ends=d.ends(l_))
        tmin = tmin or bt
        k = math.sqrt(S.nl_area(d.nl, DF.lib('tt_25')) / d.a0)
        d.L, d.side = {b: v * k for b, v in L0.items()}, side0 * k
        out.append((tx, {c: d.period(c)['t_clk'] for c in C6}, area_total(d) / ncol, d.nff / ncol, d, ow))
    return out

# ------------------------------------------------------------------ small blocks
def small_one(a):
    n, seg = a
    txt, top = {'outq17': (gen.outq(17, seg), 'outq'), 'outq13': (gen.outq(13, seg), 'outq'), 'add17': (gen.acc2(17, 3, seg), 'acc2'), 'cs17_1': (gen.csacc(17, 1, seg), 'csacc'),
                'cs17_2': (gen.csacc(17, 2, seg), 'csacc'), 'cs17_3': (gen.csacc(17, 3, seg), 'csacc')}[n]
    r = []
    for Dp in (400, 4000):
        d = DF.Design(f'sm2_{n}', txt, top, 1, 0, Dp, seed=1, ends=True, T=0.0, passes=20)
        r.append(dict(block=n, seg=seg, D=Dp, area=area_total(d), ff=d.nff, t={c: d.period(c)['t_clk'] for c in C6}))
    return r
def small():
    import multiprocessing as mp
    with mp.Pool(3) as p:
        R = sum(p.map(small_one, [(n, s) for n in ('outq17', 'outq13', 'add17', 'cs17_1', 'cs17_2', 'cs17_3') for s in (2, 3, 5, 9, 17)], chunksize=1), [])
    json.dump(R, open(os.path.join(RES, 'opt_small.json'), 'w'), indent=1)
    for r in R:
        print(r['block'], r['seg'], r['D'], round(r['area']), r['ff'], {c: round(r['t'][c], 2) for c in ('tt_25', 'ss_m40', 'ff_m40')})
_SM = None
def small_pick(block, t):
    """smallest version that meets the column's period at every corner; None if there is none"""
    global _SM
    _SM = _SM or json.load(open(os.path.join(RES, 'opt_small.json')))
    ok = [r for r in _SM if r['block'] == block and all(r['t'][c] <= t[c] for c in C6)]
    return min(ok, key=lambda r: r['area']) if ok else None

# ------------------------------------------------------------------ inclusive area of the 256 x 256 tile
def cell(n):
    return DF.lib('tt_25').cells['sky130_fd_sc_hd__' + n]['area']
def inclusive(kind, bx, col, t, ncol=1):
    """study/AREA.md's lines, um2 placed at density 0.70. col = placed area of one 64-row column (weights, multipliers, x registers, tree, column clock tree). None if an output unit cannot keep up."""
    P, dens = PASSES[bx], DF.DENSITY
    add, oq = small_pick('add17', t), small_pick('outq17' if kind == 'native' else 'outq13', t)
    acc = small_pick(f'cs17_{bx}', t) if (kind == 'native' and P > 1) else None
    if add is None or oq is None or (kind == 'native' and P > 1 and acc is None):
        return None
    B = 256 * 4
    L = dict(columns=B * col)
    L['output_round_shift_saturate'] = (256 if kind == 'native' else B) * oq['area']                                # line 5: power-of-two range, programmable
    L['block_adders'] = 256 * 3 * add['area']                                                                        # line 6
    L['pass_recombination'] = 256 * (acc['area'] if acc else 0) if kind == 'native' else (256 * add['area'] if P > 1 else 0)
    # estimates (nothing synthesised): weight write, input distribution and output deskew, top clock
    L['est_weight_write'] = B * (64 * cell('buf_1') + 4 * 4 * cell('buf_4')) / dens                                  # one repeater per word line and column, 16 repeaters on the 4 data lines
    bits, g = 256 * (bx + 1), 16                                                                                     # x arrives by a registered tree at 16 groups of 16 columns, then runs column to column
    W = math.sqrt(B * col)                                                                                           # tile edge, um
    L['est_input_tree'] = (bits * (2 * g - 2) * cell('dfxtp_1') + bits * 4 * W / 2 / 400.0 * cell('buf_4')) / dens    # nodes + one buf_4 per 400 um over 4 levels of half a tile edge
    L['est_output_deskew'] = g * (16 / ncol) * (16 / ncol - 1) / 2 * ncol * 8 * cell('dfxtp_1') / dens               # 8-bit codes, triangular, within a group of 16 columns
    L['est_top_clock'] = B * 2 * cell('clkbuf_16') / dens                                                            # H-tree buffers above the 1024 column trees
    return dict(total=sum(L.values()), lines=L, small=dict(add=add, oq=oq, acc=acc))
def score(kind, bx, col, t, ncol=1):
    I = inclusive(kind, bx, col, t, ncol)
    return (I, {c: 2 * 65536 / (PASSES[bx] * t[c] * 1e-9) / 1e12 / (I['total'] / 1e6) for c in C6}) if I else (None, None)

# ------------------------------------------------------------------ stages
CFG = [(bx, 'csa', m, l, f, D) for bx in (5, 3, 2, 1) for m, ls in (('heap', (1, 2)), ('cs2', (1, 2, 3, 4)), ('cpa', (1, 2, 3, 4))) for l in ls for f in (None, True) for D in (900, 4000) if not (bx == 1 and m == 'cs2')]
CFG += [(bx, 'rca', 'cpa', l, False, D) for bx in (5, 3, 2, 1) for l in (1, 2) for D in (900, 4000)]
def s1(a):
    i, cfg, ncol = a
    rows, tag = [], f'op_{os.getpid()}_{i}_{ncol}'
    try:
        for tx, t, ar, ff, d, ow in design(tag, cfg, 1, ncol):
            rows.append(dict(cfg=list(cfg), ncol=ncol, tx=tx, t=t, col=ar, ff=ff))
    except Exception as e:
        rows = [dict(cfg=list(cfg), ncol=ncol, error=repr(e)[:200])]
    for f in os.listdir(S.SCR):                                           # numbers only: this point's own netlist, log and sources go (disk)
        if f.startswith((f'syn_{tag}_', f'{tag}_')):
            os.remove(os.path.join(S.SCR, f))
    return rows
def ranked(rows):
    out = []
    for r in rows:
        if 'error' in r:
            continue
        for kind in ('native', 'd01') if r['cfg'][0] == 3 else ('native',):
            I, sc = score(kind, r['cfg'][0], r['col'], r['t'], r['ncol'])
            if I:
                out.append(dict(r, kind=kind, mm2=I['total'] / 1e6, sc=sc))
    return out
def show(R, n=4):
    for kind in ('native', 'd01'):
        for c in C6:
            print(kind, c)
            for r in sorted((r for r in R if r['kind'] == kind), key=lambda r: -r['sc'][c])[:n]:
                print('    %.3f TOPS/mm2  bx %d %s %s lvl %d fa %s D %d ncol %d tx %s  t %.2f  col %.0f  mm2 %.1f' % (r['sc'][c], *r['cfg'][:4], r['cfg'][4], r['cfg'][5], r['ncol'], r['tx'], r['t'][c], r['col'], r['mm2']))
def pool(jobs, out):
    import multiprocessing as mp
    with mp.Pool(3, maxtasksperchild=8) as p:
        R = sum(p.imap_unordered(s1, jobs, chunksize=1), [])
    R.sort(key=lambda r: (str(r['cfg']), r['ncol'], r.get('tx', 0)))
    json.dump(R, open(os.path.join(RES, out), 'w'), indent=1)
    print(len(R), 'rows', sum('error' in r for r in R), 'errors', [r for r in R if 'error' in r][:2])
    return R
def top(R, n):
    keys = {}
    for kind in ('native', 'd01'):
        for c in C6:
            for r in sorted((r for r in R if r['kind'] == kind), key=lambda r: -r['sc'][c])[:n]:
                keys.setdefault((tuple(r['cfg']), r['ncol']), 0)
    return list(keys)
if __name__ == '__main__':
    what = sys.argv[1]
    if what == 'small':
        small()
    elif what == 'stage1':
        show(ranked(pool([(i, c, 1) for i, c in enumerate(CFG)], 'opt_stage1.json')))
    elif what == 'stage2':
        R1 = json.load(open(os.path.join(RES, 'opt_stage1.json')))
        bases = [k[0] for k in top(ranked(R1), 6)]
        R2 = pool([(i, c, n) for i, c in enumerate(bases) for n in (2, 4)], 'opt_stage2.json')
        show(ranked(R1 + R2))
