"""Time-domain family: every n03_tdac and c03_log_ramp parameter from the kit card.
  python3 derive.py [KIT_DIR]        writes params.json next to this file; no argument: flow/kit/sky130A. Self-check runs first.
Stage delays come from results/stage_sim.json (sim_stage.py corners) and data statistics from results/ncoh_*.json (ncoh.py).
a08_pwm_time is out: card.nvm says no RRAM/PCM device exists in this kit (its cells are the array)."""
import json, math, os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
AIMC = HERE.parents[1]
sys.path.insert(0, str(AIMC / 'flow'))
import prim
from sim_stage import cell_parts, EXP
K = prim.K
KIT = Path(sys.argv[1]) if len(sys.argv) > 1 else AIMC / 'flow/kit/sky130A'
CARD = json.load(open(KIT / 'card.json'))
SIM = json.load(open(HERE / 'results' / (sys.argv[2] if len(sys.argv) > 2 else 'stage_sim.json')))
TN = {-40: 'm40', 27: '27', 125: '125'}
CORNERS = ['tt', 'ss', 'ff', 'sf', 'fs']
TEMPS = [-40, 27, 125]
VDDS = [1.62, 1.8, 1.95, 1.98]
SQ = math.sqrt
NR, NC = 16, 4
# numbers that are not from the kit: cited or ASSUMED
PAPER = dict(R_tdc_tt_s=(4e-12, "A. Samarah, A. Chan Carusone, JSSC 48(8) 2013, doi 10.1109/JSSC.2013.2259031, p. 1829 and p. 1834: 4 ps EFFECTIVE, inferred from measured in-band "
                         "phase noise of a DPLL (2 ps was the design target), 0.13 um, 1.2 V"),
             A_tdc_um2=(27500.0, "same paper, Fig. 11 (die photo): TDC 27500 um^2, calibration logic separate (printed 700000, total active 0.43 mm^2: so probably 70000)"))
ASSUMED = dict(inl_resid_frac_R=0.25, ctrl_activity=0.25, margin_ncoh=1.2, dff_tx=20, sram_tx=6, nand_h=8, fa_gain_mult=64, e_adc_k1=100e-15, e_adc_k2=1e-18)
# ponytail: five corners have their own V_T sensitivities; any other point borrows the largest of the five
def interp(tab, v):
    ks = sorted(map(float, tab))
    g = lambda k: tab[f'{k:g}']
    lo = max([k for k in ks if k <= v] or [ks[0]]); hi = min([k for k in ks if k >= v] or [ks[-1]])
    return g(lo) if lo == hi else g(lo) + (g(hi) - g(lo)) * (v - lo) / (hi - lo)

def fo(fam, c, T, v, key='tp_fo4'):
    return interp({k: x[key] for k, x in CARD['logic'][fam]['fo'][c][TN[T]].items()}, v)

def latch_tau(fam, c, T, v):
    return interp({k: x['tau0_s'] for k, x in CARD['logic'][fam]['latch'][c][TN[T]].items()}, v)

def en_fo4(fam, c, T, v):
    return interp(CARD['logic'][fam]['energy_fo4_cycle_J'][c][TN[T]], v)

EDGES = ('tr_rise', 'tr_fall')

def stage(c, T, v):
    p = SIM['points'][f'{c}/{T}/{v}']
    out = {}
    for e in EDGES:
        t0, tm, tf = p['0'][e], p['49'][e], p['105'][e]
        y1, y2 = (tm - t0) / 49, (tf - t0) / 105
        # t = t0 + a p (1 + kn p/105): y1 = a (1 + kn 49/105), y2 = a (1 + kn) -> y2 - y1 = a kn (1 - 49/105)
        akn = (y2 - y1) / (1 - 49 / 105)
        a = y2 - akn
        out[e] = dict(t0=t0, tl=a, kn=akn / a)
    return out

def sens_mis(c, T, v):
    """Vt mismatch sensitivity from the characterised corner (exact) else the largest over characterised corners."""
    key = f'{c}/{T}/{v}'
    pts = {k: x for k, x in SIM['points'].items() if 'sens' in x}
    use = [key] if key in pts else list(pts)
    best = None
    sz = SIM['sz']                                          # of the loaded file, not of import time: search.py swaps SIM
    for k in use:
        s = pts[k]['sens']
        W = {'AN': sz['wa'], 'AP': sz['r'] * sz['wa'], 'BN': sz['wb'], 'BP': sz['r'] * sz['wb']}
        sv, sb = {}, {}
        for d in W:
            dev = 'nfet_01v8' if d[1] == 'N' else 'pfet_01v8'
            m = prim.avt_at(CARD['mismatch'][dev], W[d], 0.15)
            wl = SQ(W[d] * 0.15)
            sv[d] = m['avt_single_Vum'] / wl
            sb[d] = m['abeta_single_um'] / wl
        for e in EDGES:
            nom = pts[k]['0'][e]; tl = (pts[k]['105'][e] - nom) / 105
            # Vt parts
            v0 = SQ(sum((s[f'{d}/0/{e}'] * sv[d]) ** 2 for d in W)) / nom
            v1 = SQ(sum(((s[f'{d}/105/{e}'] - s[f'{d}/0/{e}']) * sv[d]) ** 2 for d in W)) / 105 / tl
            # beta parts: product-dependent delay belongs wholly to A's active device; A-B share 50/50 of tau0
            act = 'AN' if e == 'tr_rise' else 'AP'
            b1 = sb[act]
            b0 = SQ(0.25 * (sb['AN' if e == 'tr_rise' else 'AP'] ** 2 + sb['BP' if e == 'tr_rise' else 'BN'] ** 2))
            r = (SQ(v0 ** 2 + b0 ** 2), SQ(v1 ** 2 + b1 ** 2))
            if best is None or r[1] > best[1]:
                best = r + (k,)
    return best

def jitter(c, T, v, load):
    """rms delay noise of one stage (two inverters), white noise only. Derived here, same steps as prim.comparator_noise: noise current integrated
    over t_d gives sigma_v^2 = 2kT gamma gm t_d/C^2, the start node has kT/C, slope = I/C, gm = 2 I/V_ov ->
    sigma_t^2 = 4kT gamma t_d/(I V_ov) + kT C/I^2. V_ov = V_DD/2 and I = C V_DD/(2 t_d) are conservative simplifications; C from simulated charge; gamma from
    the card (nfet L 0.15). Subject: A. Abidi, JSSC 41(8) 2006, doi 10.1109/JSSC.2006.876206 (bibliography checked, equations not read). No flicker, no supply noise."""
    Tk = T + 273.15
    gam = CARD['gamma']['data']['nfet_01v8']['0.15']['gamma']
    s = SIM['points'][f'{c}/{T}/{v}']
    best = 0
    for e in EDGES:
        td = s[load][e]
        C = max(-s[load]['eop2'] / 4 / 2 / v, 1e-16)      # charge per stage edge (stage count 4, two edges) / V
        C = C / 2                                          # per inverter
        td2 = td / 2
        I = C * v / (2 * td2)
        s2 = 4 * K * Tk * gam * td2 / (I * v / 2) + K * Tk * C / I ** 2
        best = max(best, 2 * s2)
    return SQ(best)

def ncoh_of(tl, D, t_upd):
    return (ASSUMED['margin_ncoh'] * D * tl + t_upd) / (SQ(NR) * tl)

def ncdata(enc):
    d = json.load(open(HERE / f'results/ncoh_{enc}.json'))
    return d['quantiles_D_units_tau_lsb']['1.0'], d['ylsb_max']

def n03(c, T, v, enc):
    """All n03 parameters at one corner -> (params, info). Both edge polarities carry vectors (toggle): the slower one sets
    tau_lsb (timing), the faster one sets noise referred to product units (accuracy)."""
    st = stage(c, T, v)
    tl, tlmin = max(st[e]['tl'] for e in EDGES), min(st[e]['tl'] for e in EDGES)
    t0 = max(st[e]['t0'] for e in EDGES)
    kn = max(abs(st[e]['kn']) for e in EDGES)
    s0, s1, sens_src = sens_mis(c, T, v)
    sj = jitter(c, T, v, '105') * tl / tlmin
    f4, l4, l2 = fo('svt', c, T, v), fo('lvt', c, T, v), fo('lvt', c, T, v, 'tp_fo2')
    t_upd = prim.fo_delay(l2, l4, ASSUMED['nand_h']) + 2 * l4           # cap-control driver (lvt) + clk-to-q of the row register
    D, ymax = ncdata(enc)
    nco = ncoh_of(tl, D, t_upd)
    n_tdc = max(1, math.ceil(128 * ymax / (nco * SQ(NR))))              # range occupancy must not exceed the coherence interval
    R = PAPER['R_tdc_tt_s'][0] * f4 / fo('svt', 'tt', 27, 1.8)          # a Vernier step is a delay difference: scales with delay
    n_fine = math.ceil(f4 / R)
    n_coarse = math.ceil(2 * 128 * ymax * tl / f4)                      # +-128 LSB in FO4 steps
    sj1 = jitter(c, T, v, '0') / SQ(2) * SQ(f4 / (t0 / 2))              # random walk: one FO4-delay element
    sig_j = sj1 * SQ(2 * (n_coarse + n_fine))
    gam = CARD['gamma']['data']['nfet_01v8']['0.15']['gamma']
    cg = CARD['switch']['nfet_01v8']['caps']['0']['cgg_on_w']
    sig_arb = prim.comparator_noise(10, gam, 4 * cg, v / 2, T + 273.15) / (v / f4)        # gm/Id 10: where card.gamma was taken; C = 4 um gate
    s_tdc = SQ(R ** 2 / 12 + (ASSUMED['inl_resid_frac_R'] * R) ** 2 + sig_j ** 2 + sig_arb ** 2)
    tau = latch_tau('lvt', c, T, v)
    t_dead = prim.regen_time(tau, v, min(v / f4 * R / 2, v / 2)) + 2 * f4
    s = SIM['points'][f'{c}/{T}/{v}']
    e_el = en_fo4('svt', c, T, v) / 2
    cj = CARD['switch']['nfet_01v8']['caps']['0']
    Cc = sum(0.42 * 2 ** k * (2 * 0.265 * cj['cj_area']) * 2 for k in EXP)               # N and P cap source/drain junctions on the control wires
    p = dict(tau0=t0, tau_lsb=tl, sigma_t0=s0, sigma_tl=s1, kn=kn, sigma_j=sj, ocal=1, t_tdc=t_dead + (n_coarse + n_fine) * f4, t_tdc_dead=t_dead,
             n_tdc=n_tdc, n_coh=nco, sigma_tdc=s_tdc / (4.0 * tlmin), vdd_nom=v,
             e_st0=-s['0']['eop2'] * v / 2 / 4 + ASSUMED['ctrl_activity'] * Cc * v * v,
             e_stl=(s['0']['eop2'] - s['105']['eop2']) * v / 2 / 105,
             e_tdc=4 * (n_coarse + n_fine) * e_el + 2 * ASSUMED['fa_gain_mult'] * e_el)
    info = dict(R_tdc=R, n_coarse=n_coarse, n_fine=n_fine, t_upd=t_upd, sigma_tdc_time=s_tdc, sig_jit_tdc=sig_j, sig_arb=sig_arb, D=D, ylsb_max=ymax,
                tl_min=tlmin, tl_max=tl, kn_signed={e: st[e]['kn'] for e in EDGES}, sens_from=sens_src,
                t_iss_formula=max(t0 + tl * 105, t_dead, 128 * ymax * tl / n_tdc, nco * tl * SQ(NR)))
    return p, info

def area(p, info):
    """um^2 per tile instance (16 x 4) and per cell, card rule footprints only, no layout. `tile_silicon_tdc`: the same with the TDC area printed on the
    die photo of the cited 0.13 um TDC (Fig. 11, 27500 um^2, 1.2 V) in place of the counted one: the counted TDC is a lower bound."""
    P = cell_parts(SIM['sz'], CARD, ASSUMED['sram_tx'])
    A, m = P['dev'], P['dev'](P['wm'], P['lm'])
    cells = NR * NC * P['cell']
    dff = NR * 4 * ASSUMED['dff_tx'] * m
    stg = 2 * P['inv'](P['wm']) + (8 + ASSUMED['dff_tx']) * m           # 2 line inverters, NAND latch arbiter (8 T), output register
    tdc = NC * p['n_tdc'] * (info['n_coarse'] + info['n_fine']) * stg
    mult = NC * ASSUMED['fa_gain_mult'] * 28 * m
    tile = cells + dff + tdc + mult
    return dict(cell_um2=P['cell'], line_um2=P['line'], and_gates_per_line_um2=P['nand'], sram_per_cell_um2=P['sram'], row_registers_um2=dff, tdc_um2=tdc,
                gain_multiplier_um2=mult, tile_um2=tile, area_um2=tile, tile_silicon_tdc_um2=tile - tdc + NC * p['n_tdc'] * PAPER['A_tdc_um2'][0])

def c03(c, T, v, n_il=None):
    """Timing, area, energy of c03_log_ramp only: not measurable on the floor, so not ranked and no accuracy claim."""
    NRq, sw = 64, CARD['switch']
    f4, l4, tau = fo('svt', c, T, v), fo('lvt', c, T, v), latch_tau('lvt', c, T, v)
    cu = CARD['passives']['mim']['cap_mim_m3_1']['1x1']['C_F']
    g, W = CARD['rules'], CARD['rules']['nfet_wmin_std']['value']
    def ron(dev, w, vsig):                                              # ohm, log-interpolated over V_DD and signal level
        s = sw[dev]; q = lambda k: s['ron_w'][c][TN[T]][k]
        i = min(range(len(s['vsig_frac'])), key=lambda k: abs(s['vsig_frac'][k] - vsig))
        ks = sorted(q_ for q_ in s['ron_w'][c][TN[T]]); r = interp({k: math.log(q(k)[i]) for k in ks}, v)
        return math.exp(r) / w
    # lvt NMOS + lvt PMOS transmission gate, worst signal level of the swing 0..VDD
    tg = max(1 / (1 / ron('nfet_01v8_lvt', W, x / 12) + 1 / ron('pfet_01v8_lvt', 2 * W, x / 12)) for x in range(13))
    pitch = g['mim']['cap_mim_m3_1']['min_width']['value'] + g['mim']['cap_mim_m3_1']['min_space']['value']
    wire = CARD['wires']['met1']
    L = NRq * pitch
    c_tp = wire['magic_dense']['c_total_aF_per_um'] * 1e-18 * pitch
    nbit = 8
    t_sh = prim.settle_time(tg, cu, nbit) + prim.wire_delay(wire['r_per_um'], wire['magic_dense']['c_total_aF_per_um'] * 1e-18, L)
    v_ref = v / 2                                                       # both ramp polarities around mid-rail
    lsb = v_ref * cu / (NRq * (cu + c_tp)) * 0.0078125 * SQ(NRq)        # YLSB of format L (aimc_defs.vh)
    t_bit = prim.regen_time(tau, v, lsb / 2) + prim.settle_time(tg, cu * 2 ** (nbit - 1) / 2 ** (nbit - 1), nbit) + 2 * l4
    t_step = 2 * f4                                                     # one tapped-delay element per half octave; the jitter of it is not charged here
    fixed = n_il; n_il = n_il or 1
    while fixed is None and n_il < 8 and nbit * t_bit / n_il > 7 * t_step + t_sh: n_il += 1
    m = prim.device_area(W, g['poly_width_min']['value'], 0, g['poly_overhang_of_gate']['value'], g['sd_extension_end']['value'], g['diff_space']['value'], g['poly_space_min']['value'])
    cell = max(pitch ** 2, (16 + 4 * ASSUMED['sram_tx']) * m)           # 8:1 tap select in two polarities as 16 passes + 4 weight bits; MIM may sit on top
    adc = 2 ** nbit * pitch ** 2 + (nbit * ASSUMED['dff_tx'] + 20) * m
    tile = NRq * NC * cell + NC * n_il * adc
    lv2 = 2 * sum(2.0 ** (q - 7) for q in range(1, 8)) / 16             # mean of value^2 over the 16 codes
    cg = 2 * W * sw['nfet_01v8']['caps']['0']['cgg_on_w']
    e = NRq * NC * cu * v_ref ** 2 * lv2 ** 2 + NRq * 7 / 8 * NC * cg * v * v + NC * (ASSUMED['e_adc_k1'] * nbit + ASSUMED['e_adc_k2'] * 4 ** nbit) * v * v
    return dict(params=dict(c_u=cu, c_tp=c_tp, v_ref=v_ref, t_step=t_step, t_sh=t_sh, t_bit=t_bit, nbit=nbit, n_il=n_il, c_gate=cg, vdd_nom=v),
                t_iss=max(7 * t_step + t_sh, nbit * t_bit / n_il), e_op=e, area_um2=tile, cell_um2=cell, adc_um2=adc, lsb_V=lsb, r_tg_ohm=tg)

def selfcheck():
    global SIM
    ks = list(CARD['logic'])
    assert 1 < fo('svt', 'ss', -40, 1.62) / fo('svt', 'tt', 27, 1.8) < 4
    assert fo('svt', 'tt', 27, 1.95) < fo('svt', 'tt', 27, 1.8) and fo('svt', 'tt', 27, 1.95) > fo('svt', 'tt', 27, 1.98)
    s = stage('tt', 27, 1.8)
    for e in EDGES:
        pred = lambda p: s[e]['t0'] + s[e]['tl'] * p * (1 + s[e]['kn'] * p / 105)
        raw = SIM['points']['tt/27/1.8']
        assert abs(pred(49) / raw['49'][e] - 1) < 1e-9 and abs(pred(105) / raw['105'][e] - 1) < 1e-9
    assert sens_mis('tt', 27, 1.8)[1] < 0.1
    assert stage('ss', -40, 1.62)['tr_rise']['tl'] > stage('ff', 125, 1.98)['tr_rise']['tl']
    assert 1e-15 < jitter('tt', 27, 1.8, '0') < 5e-12
    for enc in ('split', 'off'):
        p, info = n03('tt', 27, 1.8, enc)
        assert p['tau_lsb'] == info['tl_max'] >= info['tl_min'] > 0 and p['e_stl'] > 0 and p['n_tdc'] in range(1, 9)
        assert area(p, info)['tile_um2'] > 64 * area(p, info)['cell_um2']
        assert abs(ncoh_of(1e-12, info['D'], 0) * 4 / info['D'] / ASSUMED['margin_ncoh'] - 1) < 1e-9
        assert info['t_iss_formula'] >= p['n_coh'] * p['tau_lsb'] * 4 * (1 - 1e-12)
    keep = SIM; SIM = {'sz': {**keep['sz'], 'wa': 2 * keep['sz']['wa']}, 'points': keep['points']}
    twice = sens_mis('tt', 27, 1.8)[1]; SIM = keep
    assert twice < sens_mis('tt', 27, 1.8)[1]               # a wider device must match better: guards against stale widths
    assert not CARD['nvm']['RRAM']['present'] and not CARD['nvm']['MTJ']['present']
    assert c03('ss', -40, 1.62)['t_iss'] > c03('tt', 27, 1.8)['t_iss']
    print('derive self-check ok')

if __name__ == '__main__':
    selfcheck()
    n, cc = {}, {}
    grid = [(c, T, v) for c in CORNERS for T in TEMPS for v in VDDS]
    for enc in ('split', 'off'):
        pi = {g: n03(*g, enc) for g in grid}
        hw = {k: max(x[1][k] for x in pi.values()) for k in ('n_coarse', 'n_fine')}       # counts are hardware: the worst corner sets them for every corner
        ntdc = max(x[0]['n_tdc'] for x in pi.values())
        for g, (p, info) in pi.items():
            p['n_tdc'] = ntdc
            n['/'.join(map(str, g)) + '/' + enc] = dict(params=p, info=info, area=area(p, {**info, **hw}))
    nil = max(c03(*g)['params']['n_il'] for g in grid)
    for g in grid: cc['/'.join(map(str, g))] = c03(*g, n_il=nil)
    out = dict(kit=KIT.name, ASSUMED=ASSUMED, PAPER=PAPER, sizing=SIM['sz'],
               views=dict(a08_pwm_time='OUT: RRAM/PCM cell absent (card.nvm.RRAM.present = false)', n03_tdac=n, c03_log_ramp=cc))
    json.dump(out, open(HERE / ('params.json' if len(sys.argv) <= 2 else 'results/params_' + sys.argv[2]), 'w'), indent=1)
    sp = {k: x for k, x in n.items() if k.endswith('split')}
    for key in ('tau0', 'tau_lsb', 'kn', 'sigma_t0', 'sigma_tl', 'sigma_j', 'sigma_tdc', 't_tdc_dead', 'n_coh', 'n_tdc', 'e_st0', 'e_stl', 'e_tdc'):
        k = max(sp, key=lambda q: sp[q]['params'][key]); print(f"{key:11s} worst {sp[k]['params'][key]:.4g} at {k}   tt {sp['tt/27/1.8/split']['params'][key]:.4g}")
    for enc in ('split', 'off'):
        w = max((k for k in n if k.endswith(enc)), key=lambda k: n[k]['info']['t_iss_formula'])
        for k in (f'tt/27/1.8/{enc}', w): print(k, 't_iss', n[k]['info']['t_iss_formula'], n[k]['info'], n[k]['area'])
    w = max(cc, key=lambda k: cc[k]['t_iss'])
    for k in ('tt/27/1.8', w): print('c03', k, cc[k])
