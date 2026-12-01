"""Table and params.json from results/derived.json + results/small.json + results/spicecheck.json. python3 final.py small | python3 final.py params"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
RES = os.path.join(HERE, 'results')
MAC = 256 * 256
OPS = 2 * MAC / 1e12

def small():
    """output rounding unit and the pass/block accumulator: area, energy per result (inputs toggling with probability 1/2: ASSUMED), period"""
    import dflow as DF, gen, sta as S
    out = {}
    for name, txt, top in (('outq17', gen.outq(17, 2), 'outq'), ('outq13', gen.outq(13, 2), 'outq'), ('outq12', gen.outq(12, 2), 'outq'), ('acc17', gen.acc2(17, 3, 2), 'acc2')):
        d = DF.Design('sm_' + name, txt, top, 1, 0, 400, xfield=0, passes=12)
        r = dict(area_cells=d.nl.area, ff=d.nff, area_total=(d.nl.area + DF.clock_tree(d.nff, d.nl.area, DF.lib('tt_25'), d.density)['area']) / d.density, corners={})
        for c in DF.CORNERS:
            l = DF.lib(c)
            a = d.sta(c)
            tog = {b: 0.5 for b in a.cap}
            P = S.Power(d.nl, l, a, tog, d.cks(l))
            r['corners'][c] = dict(d.period(c), e_fj=P.total + DF.clock_tree(d.nff, d.nl.area, l, d.density)['e_fj'], leak_nw=P.leak_nw)
        out[name] = r
        print(name, round(r['area_cells']), r['ff'], {c: round(v['t_clk'], 2) for c, v in r['corners'].items()})
    # weight write: energy per latch bit (one GATE pulse, output toggling half the time) and leakage of one latch
    w = {}
    for c in DF.CORNERS:
        l = DF.lib(c)
        cell = l.cells['sky130_fd_sc_hd__dlxtp_1']
        g = cell['pins']['GATE']
        e = [S.flut(x['t']['rise_power'], .1, None) + S.flut(x['t']['fall_power'], .1, None) for x in g['pw'] if 'rise_power' in x['t']]
        q = [(S.flut(x['t']['rise_power'], .1, .01) + S.flut(x['t']['fall_power'], .1, .01)) / 2 for x in cell['pins']['Q']['pw'] if 'rise_power' in x['t']]
        w[c] = 1e3 * ((sum(e) / len(e) if e else 0) + g['cap'] * l.v ** 2 + 0.5 * sum(q) / max(1, len(q)) + 0.5 * cell['pins']['D']['cap'] * l.v ** 2)
    out['e_wr_per_bit_fJ'] = w
    json.dump(out, open(os.path.join(RES, 'small.json'), 'w'), indent=1)

def rows():
    D = {r['name']: r for r in json.load(open(os.path.join(RES, 'derived.json')))['designs'] if 'error' not in r}
    sm = json.load(open(os.path.join(RES, 'small.json')))
    sp = json.load(open(os.path.join(RES, 'spicecheck.json')))['leak'] if os.path.exists(os.path.join(RES, 'spicecheck.json')) else {}
    L100, L125 = sp.get('ff/100/1.95', {}), sp.get('ff/125/1.95', {})
    k125 = sum(L125['spice'].values()) / sum(L100['spice'].values()) if L125 else None
    ksp = sum(L100['spice'].values()) / sum(L100['liberty'].values()) if L100 else None
    fl = json.load(open(os.path.join(RES, 'spicecheck_flop.json')))
    kclk = {c: fl[k]['spice_idle_fJ'] / fl[k]['liberty_clk_idle_fJ'] for c, k in (('ss_m40', 'ss/-40/1.6'),)}
    kclk_d = fl['tt/25/1.8']['spice_idle_fJ'] / fl['tt/25/1.8']['liberty_clk_idle_fJ']
    sw = [(x['spice_fJ'], x['liberty_fJ']) for x in json.load(open(os.path.join(RES, 'spicecheck.json')))['switch'] if x['corner'].startswith('tt')]
    kint = sum(a for a, _ in sw) / sum(b for _, b in sw)
    out = []
    for n, r in D.items():
        kind = r['kind']
        passes6 = {'native': 1, 'd01': 2, 'a10': 2}[kind]
        blocks = 256 // r['K']                                       # column blocks that the digital periphery adds up
        n_oq = 1 if kind == 'native' else blocks                     # native: exact block sums are added, one output unit per column
        oq = sm[{'native': 'outq17', 'd01': 'outq13', 'a10': 'outq12'}[kind]]
        acc = sm['acc17']
        # whole 256 x 256: column area x (blocks x 256) + output unit per column and block + accumulator per column (block adds and pass recombination)
        col_area, oq_area, acc_area = r['area_total'], oq['area_total'], acc['area_total']
        a_mvm = 256 * (blocks * col_area + n_oq * oq_area) + (256 * acc_area * max(1, blocks) if passes6 > 1 or blocks > 1 else 0)
        for c, v in r['corners'].items():
            t = max(v['t_clk'], oq['corners'][c]['t_clk'], acc['corners'][c]['t_clk'])     # the output units must keep up
            e_col = v['e_total'] * blocks * 256
            e_oq = (256 * n_oq) * oq['corners'][c]['e_fj']
            e_acc = 256 * blocks * acc['corners'][c]['e_fj'] if passes6 > 1 or blocks > 1 else 0
            e_vec = passes6 * (e_col + e_oq + e_acc) * 1e-15
            leak = 256 * (blocks * (v['leak_nw'] + sm['acc17']['corners'][c]['leak_nw']) + n_oq * oq['corners'][c]['leak_nw']) * 1e-9
            f_sp = (v['e_clkpin'] * kclk.get(c, kclk_d) + v['e_int'] * kint + v['e_sw'] + v['e_dpin'] + v['e_tree']) / v['e_total']
            out.append(dict(tops_w_spice=OPS * 1e12 / (f_sp * e_vec) / 1e12, name=n, kind=kind, corner=c, t_clk=t, passes=passes6, t_vec=passes6 * t, tops=OPS / (passes6 * t * 1e-9), area_mm2=a_mvm / 1e6,
                            tops_mm2=OPS / (passes6 * t * 1e-9) / (a_mvm / 1e6), e_vec_nJ=e_vec * 1e9, leak_W=leak, pw_W=e_vec / (passes6 * t * 1e-9) + leak,
                            fj_mac=e_vec / MAC * 1e15, tops_w=OPS * 1e12 / (e_vec / (passes6 * t * 1e-9) + leak) / (passes6 * t * 1e-9) / 1e12, t_ol=v['t_clk_ol'],
                            leak125_W=(leak * k125 if (k125 and c == 'ff_100') else None), leak125_spice_W=(leak * k125 * ksp if (k125 and ksp and c == 'ff_100') else None),
                            sens=r['sens'].get('iso_wire', {}).get(c)))
    return D, sm, out

def table():
    D, sm, R = rows()
    print('| design | corner | t_clk ns | t_vec ns | TOPS | area mm2 | TOPS/mm2 | fJ/MAC | TOPS/W liberty | TOPS/W spice-scaled (no parasitics) | leak W | t_clk with 0.25 ns skew | iso-wire t_clk |')
    for r in R:
        if r['corner'] in ('tt_25', 'ss_m40', 'ff_m40', 'ff_100'):
            print(f"| {r['name']} | {r['corner']} | {r['t_clk']:.2f} | {r['t_vec']:.2f} | {r['tops']:.1f} | {r['area_mm2']:.1f} | {r['tops_mm2']:.3f} | {r['fj_mac']:.0f} | {r['tops_w']:.2f} | {r['tops_w_spice']:.2f} | {r['leak_W']:.3f} {('ff125: %.2f (liberty x SPICE ratio)' % r['leak125_W']) if r['leak125_W'] else ''} | {r['t_ol']:.2f} | {('%.2f' % r['sens']) if r['sens'] else '-'} |")

VIEWC = {'tt/27/1.8': 'tt_25', 'ss/-40/1.62': 'ss_m40', 'ff/-40/1.95': 'ff_m40', 'ff/125/1.95 (energy and leakage; liberty ff/100/1.95)': 'ff_100'}

def e_io_fj(l):
    """J per skew/deskew register stage per vector of a10, fJ: average of 4 input bits and 12 output bits, register clock-pin energy plus Q toggles at 0.25 (ASSUMED activity)"""
    import sta as S
    c = l.cells['sky130_fd_sc_hd__dfxtp_1']
    ck = c['pins']['CLK']['pw'][0]['t']
    e = S.flut(ck['rise_power'], .1, None) + S.flut(ck['fall_power'], .1, None)
    q = [x['t'] for x in c['pins']['Q']['pw'] if 'rise_power' in x['t']][0]
    e += 0.25 * ((S.flut(q['rise_power'], .1, .01) + S.flut(q['fall_power'], .1, .01)) / 2)
    return 8 * 1e3 * e

def params():
    import dflow as DF
    D, sm, R = rows()
    lib = {c: DF.lib(c) for c in DF.CORNERS}
    P = dict(_note='values per liberty corner; source of every entry: results/derived.json (evaluate in derive.py) and results/small.json; liberty files named in each corner', views={})
    def put(view, design, nr, e_name):
        r = D[design]
        V = {}
        for k, c in VIEWC.items():
            v = r['corners'][c]
            oq = sm['outq13' if view == 'd01_dig_tree' else 'outq12']['corners'][c]
            p = dict(t_clk=max(v['t_clk'], oq['t_clk'], sm['acc17']['corners'][c]['t_clk']) * 1e-9, e_mac=v['e_total'] / r['K'] * 1e-15)
            if view == 'd01_dig_tree':
                p.update(e_out=(oq['e_fj'] + sm['acc17']['corners'][c]['e_fj']) * 1e-15, e_wr=sm['e_wr_per_bit_fJ'][c] * 1e-15)
            else:
                p.update(e_io=e_io_fj(lib[c]) * 1e-15)
            V[k] = dict(liberty=c, vdd_nom=lib[c].v, params=p, path_ns=(v['t_clk'] - v['skew']) / DF.DERATE, derate=DF.DERATE, skew_ns=v['skew'], t_clk_with_0p25ns_skew=v['t_clk_ol'] * 1e-9)
        oq_a = sm['outq13' if view == 'd01_dig_tree' else 'outq12']['area_total']
        tile = 4 * (r['area_total'] + oq_a) + 4 * sm['acc17']['area_total'] / (256 // nr)
        cells = r['area_total'] / r['K']
        P['views'][view] = dict(design=design, config=r['cfg'], nr=nr, corners=V, area_um2_per_tile=tile, area_um2_per_mac_cell=cells,
                                breakdown_um2_per_tile=dict(columns_cells_and_weight_latches=4 * r['area_total'], output_round_saturate=4 * oq_a,
                                                            recombine_and_block_add_share=4 * sm['acc17']['area_total'] / (256 // nr),
                                                            weight_latches_inside=4 * r['latch_area'] / r['density'], density=r['density'],
                                                            clock_tree=4 * r['area_tree'] / r['density']),
                                source='derive.py evaluate(): yosys/abc synthesis, sta.py timing and power on the liberty of each corner; card wires: met2 dense C; weights stored in dlxtp_1 (15.01 um2 each)')
    put('d01_dig_tree', 'd01_fast', 64, 'e_mac')
    put('a10_sa_ref', 'a10_fast', 16, 'e_mac')
    n = {}
    for d in ('native_fast', 'native_dense', 'native_cool'):
        r = D[d]
        oq_a = sm['outq17']['area_total']
        n[d] = dict(config=r['cfg'], nr=64, nc=4, passes_6bit=1, area_um2_per_tile=4 * (r['area_total'] + oq_a / 4 + sm['acc17']['area_total']), area_um2_per_mac_cell=r['area_total'] / r['K'],
                    corners={k: dict(liberty=c, t_vec=max(r['corners'][c]['t_clk'], sm['outq17']['corners'][c]['t_clk'], sm['acc17']['corners'][c]['t_clk']) * 1e-9, e_mac=r['corners'][c]['e_total'] / r['K'] * 1e-15,
                                     e_out=sm['outq17']['corners'][c]['e_fj'] * 1e-15, leak_W_per_tile=4 * r['corners'][c]['leak_nw'] * 1e-9) for k, c in VIEWC.items()})
    P['native_6b_word_tile'] = n
    P['assumed'] = json.load(open(os.path.join(RES, 'derived.json')))['assumed']
    P['assumed']['activity 0.5 in output and recombination units, 0.25 in a10 skew registers'] = 'ASSUMED'
    P['missing_liberty_corners'] = ['sf', 'fs (any)', '125 C (any)', '27 C (25 C used)', '1.62 V (1.60 V used)', '1.98 V (1.95 V used)']
    json.dump(P, open(os.path.join(HERE, 'params.json'), 'w'), indent=1)
    for v, p in P['views'].items():
        for k, c in p['corners'].items():
            print(v, k, {a: '%.4g' % b for a, b in c['params'].items()})

if __name__ == '__main__':
    if sys.argv[1] == 'small':
        small()
    elif sys.argv[1] == 'params':
        params()
    elif sys.argv[1] == 'table':
        table()
