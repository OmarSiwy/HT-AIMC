"""Projection of the co-designed views to one LLM-size layer (K = N = 4096, 8-bit activations)
and to system level (weight traffic and reuse). First-order, array level.

The energy model is the tiles' own e_op equation; it is checked against the
executed Verilog-A results in results/codesign.json before it is extrapolated.
Every constant in ASSUME is an assumption, not a measurement: 3 nm-class
guesses for analog area, a gate-count model for digital calibrated to TSMC's
published 3 nm digital-CIM macros, and an assumed HBM fetch energy.
"""
import json, math, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KT = 1.380649e-23 * 300.15
V = 0.8
E_ADC8 = (100e-15 * 8 + 1e-18 * 4 ** 8) * V * V          # J per 8-bit conversion (tile model)

ASSUME = dict(
    nominal=dict(cell_um2=0.5, adc_um2=400.0, dac_um2=150.0, e_scale=1.0, t_iss_ns=1.0, n_il=2),
    pessimistic=dict(cell_um2=1.2, adc_um2=800.0, dac_um2=300.0, e_scale=2.0, t_iss_ns=1.5, n_il=2),
    dig_mtr_mm2=110.0,       # placed-and-routed logic density, million transistors per mm2
    dig_aj_per_t=15.1,       # aJ per transistor per MAC at 0.8 V: 16 fJ / 2720 T at 0.5 V (TSMC 3 nm INT8 DCIM), scaled by V^2
    dig_ghz=2.0,
    e_fetch_pj_bit=3.0,      # HBM read + transport per bit: ASSUMED (range 1 to 4)
    e_wr_fj_bit=1.5,
    cols_per_dac=512,
)
# transistor counts per MAC of a weight-stationary adder tree: AND/XOR 6-8 T, full adder 28 T, flop 24 T, SRAM 6 T
DIG_T = dict(tern_x8=590, int4_x8=1448, int8_x8=2720)

STATS = dict(  # E|m| in units, E[f^2] of the row drive
    uniform=dict(em=56 / 15.0, ef2=21.5 / 64, p_x=15 / 16.0),      # the testbench hash codes
    gauss=dict(em=1.86, ef2=1 / 3.3 ** 2, p_x=1.0),                # rotated basis, clip near 3.3 sigma
)

def quiet(blk, c_cell):
    s_line = math.sqrt(2 * KT / (blk * c_cell))
    s_cmp = min(0.5 * s_line, 300e-6)
    return 0.0 if s_cmp >= 300e-6 else (3.0 / 8.0) * 5e-15 * (300e-6 / s_cmp) ** 2

def e_c01(kseg, ncol, stats, cols_per_dac=None, e_dac=15e-15, n_reuse=1024):
    """J per MAC of c01, the tile's e_op equation."""
    st = STATS[stats]
    cu, crow = 0.15e-15, 0.05e-15
    cols = min(ncol, cols_per_dac or ncol)
    cell = st['em'] * cu * V * V * st['ef2']
    row = st['p_x'] * e_dac / cols + 2 * crow * V * V * st['ef2']
    conv = (E_ADC8 + 8 * quiet(kseg, 1.15e-15) + 5e-15) / kseg
    wr = 4 * 1.5e-15 / n_reuse
    return dict(cell=cell, row=row, conv=conv, wr=wr, total=cell + row + conv + wr)

def e_c03(kseg, stats='gauss'):
    """J per MAC of c03: strobes and ramp taps replace the row DAC."""
    st = STATS[stats]
    cell = 1e-15 * V * V * st['ef2'] ** 2
    strobe = st['p_x'] * 0.15e-15 * V * V
    taps = 14 * 0.04e-15 * V * V * 0.2                      # 14 tap wires per column, 0.04 fF per cell pitch
    conv = (E_ADC8 + 8 * quiet(kseg, 1.1e-15)) / kseg
    return dict(cell=cell, row=strobe + taps, conv=conv, wr=4 * 1.5e-15 / 1024, total=cell + strobe + taps + conv)

def analog_row(name, e, kseg, a, extra_area=1.0, snr='27 dB thermal, at 20 dB format SQNR'):
    e_j = e['total'] * a['e_scale']
    area = (a['cell_um2'] + a['n_il'] * a['adc_um2'] / kseg + a['dac_um2'] / ASSUME['cols_per_dac']) * extra_area
    return dict(name=name, fj=1e15 * e_j, tops_w=2 / e_j / 1e12, um2=area,
                tops_mm2=2 / (a['t_iss_ns'] * 1e-9) / (area * 1e-6) / 1e12, note=snr)

def digital_row(name, t, volt=0.8, ghz=None, note='exact'):
    ghz = ghz or ASSUME['dig_ghz']
    e_j = t * ASSUME['dig_aj_per_t'] * 1e-18 * (volt / 0.8) ** 2
    area = t / ASSUME['dig_mtr_mm2']                        # um2: T / (MTr/mm2) = um2
    return dict(name=name, fj=1e15 * e_j, tops_w=2 / e_j / 1e12, um2=area,
                tops_mm2=2 * ghz * 1e9 / (area * 1e-6) / 1e12, note=note)

def main():
    out = {}
    # 1. model check against the executed tiles (4 columns, uniform codes)
    cs = json.load(open(os.path.join(ROOT, 'sim', 'results', 'codesign.json')))
    chk = []
    for r in cs:
        if r['arch'] == 'c01_tall_seg' and r['label'] in ('K = 16', 'K = 64', 'K = 256', 'K = 1024'):
            k = r['NR']
            mdl = 1e15 * e_c01(k, 4, 'uniform')['total']
            chk.append(dict(K=k, executed=r['fj_per_mac'], model=mdl, snr_db=r['snr_db']))
            assert abs(mdl / r['fj_per_mac'] - 1) < 0.03, (k, mdl, r['fj_per_mac'])
    out['check'] = chk

    # 2. energy per MAC against rows per conversion
    ks = [16, 32, 64, 128, 256, 512, 1024, 2048, 4096]
    out['curve'] = [dict(K=k,
                         socket=1e15 * e_c01(k, 4, 'uniform')['total'],
                         layer=1e15 * e_c01(k, 4096, 'gauss', ASSUME['cols_per_dac'], e_dac=60e-15)['total'],
                         parts={p: 1e15 * v for p, v in e_c01(k, 4096, 'gauss', ASSUME['cols_per_dac'], e_dac=60e-15).items()})
                    for k in ks]

    # 3. one 4096 x 4096 layer, INT4 weights, 8-bit activations
    tab = {}
    for case in ('nominal', 'pessimistic'):
        a = ASSUME[case]
        rows = []
        for kseg in (512, 2048, 4096):
            rows.append(analog_row(f'c01 tall array, {kseg} rows per conversion',
                                   e_c01(kseg, 4096, 'gauss', ASSUME['cols_per_dac'], e_dac=60e-15), kseg, a))
        rows.append(analog_row('c03 log-ramp array, 4096 rows per conversion', e_c03(4096), 4096,
                               dict(a, dac_um2=0), snr='27 dB thermal, at 17 dB format SQNR'))
        e4 = e_c01(4096, 4096, 'gauss', ASSUME['cols_per_dac'], e_dac=60e-15)
        e4 = dict(e4, total=e4['total'] * (1 + 64 / 4096.0) + 64 * 5e-15 / 4096)
        rows.append(analog_row('c04 base + rank-64 border, 4096 rows per conversion', e4, 4096, a, extra_area=1 + 64 / 4096.0))
        tab[case] = rows
    dig = [digital_row('Digital adder tree, INT4 x 8 b, 0.8 V, 2 GHz', DIG_T['int4_x8']),
           digital_row('Digital adder tree, INT4 x 8 b, 0.5 V, 0.4 GHz', DIG_T['int4_x8'], 0.5, 0.4),
           digital_row('Digital adder tree, INT8 x 8 b, 0.8 V, 2 GHz', DIG_T['int8_x8']),
           digital_row('Digital adder tree, ternary x 8 b, 0.8 V, 2 GHz', DIG_T['tern_x8'])]
    pub = [dict(name='TSMC 3 nm digital CIM, INT8, measured (VLSI 2025)', fj=2 / 124.6e12 * 1e15, tops_w=124.6, um2=None,
                tops_mm2=90.2, note='TOPS/W at 0.5 V, TOPS/mm2 at 1.1 V'),
           dict(name='TSMC 3 nm digital CIM, INT12, measured (ISSCC 2024)', fj=2 / 32.5e12 * 1e15, tops_w=32.5, um2=None,
                tops_mm2=55.0, note='measured')]
    out['layer'] = dict(analog=tab, digital=dig, published=pub)

    # 4. weight traffic: energy per MAC against the reuse factor R (vectors per weight load)
    ef, ew = ASSUME['e_fetch_pj_bit'] * 1e-12, ASSUME['e_wr_fj_bit'] * 1e-15
    e_a = e_c01(4096, 4096, 'gauss', ASSUME['cols_per_dac'], e_dac=60e-15)
    e_an = e_a['total'] - e_a['wr']
    e_d8 = DIG_T['int8_x8'] * ASSUME['dig_aj_per_t'] * 1e-18
    e_d4 = DIG_T['int4_x8'] * ASSUME['dig_aj_per_t'] * 1e-18
    frac = 64 * (4096 + 4096) / (4096.0 * 4096)             # border numbers per base weight, rank 64
    reuse = []
    for R in (1, 16, 256, 4096, 65536):
        reuse.append(dict(R=R,
                          c01=1e15 * (e_an + 4 * (ef + ew) / R),
                          c04=1e15 * (e4['total'] + frac * 4 * (ef + ew) / R),
                          dig4=1e15 * (e_d4 + 4 * ef / R),
                          dig8=1e15 * (e_d8 + 8 * ef / R)))
    out['reuse'] = dict(rows=reuse, resident=dict(c01=1e15 * e_an, c04=1e15 * e4['total'], dig4=1e15 * e_d4, dig8=1e15 * e_d8),
                        border_fraction=frac)

    # 5. a 70-billion-weight model: array-level energy per token and resident capacity
    macs = 70e9
    out['token'] = dict(
        c01_resident_uJ=1e6 * macs * e_an, c01_R256_uJ=1e6 * macs * (e_an + 4 * (ef + ew) / 256),
        c04_R256_uJ=1e6 * macs * (e4['total'] + frac * 4 * (ef + ew) / 256),
        dig8_R256_uJ=1e6 * macs * (e_d8 + 8 * ef / 256), dig8_resident_uJ=1e6 * macs * e_d8,
        resident_mm2=macs * ASSUME['nominal']['cell_um2'] / 1e6,
        dies_800mm2=macs * ASSUME['nominal']['cell_um2'] / 1e6 / (800 * 0.7))
    out['assume'] = ASSUME
    json.dump(out, open(os.path.join(ROOT, 'sim', 'results', 'scale_codesign.json'), 'w'), indent=1)

    print('model check (fJ/MAC, 4 columns):', [(c['K'], round(c['executed'], 2), round(c['model'], 2)) for c in chk])
    print('energy per MAC, 4096 columns, Gaussian statistics:')
    for c in out['curve']:
        p = c['parts']
        print(f"  K_seg {c['K']:5d}: {c['layer']:6.2f} fJ  (cell {p['cell']:.3f} row {p['row']:.3f} conv {p['conv']:.3f})   socket {c['socket']:6.2f}")
    for case in ('nominal', 'pessimistic'):
        print(case)
        for r in tab[case]:
            print(f"  {r['name']:55s} {r['fj']:6.2f} fJ  {r['tops_w']:7.0f} TOPS/W  {r['um2']:5.2f} um2  {r['tops_mm2']:6.0f} TOPS/mm2")
    for r in dig + pub:
        print(f"  {r['name']:55s} {r['fj']:6.2f} fJ  {r['tops_w']:7.0f} TOPS/W  {(r['um2'] or 0):5.2f} um2  {r['tops_mm2']:6.0f} TOPS/mm2")
    print('reuse (fJ per MAC incl. weight traffic):')
    for r in reuse:
        print(f"  R {r['R']:6d}: c01 {r['c01']:9.1f}  c04 {r['c04']:8.2f}  dig INT4 {r['dig4']:9.1f}  dig INT8 {r['dig8']:9.1f}")
    print('  resident:', {k: round(v, 2) for k, v in out['reuse']['resident'].items()})
    print('token:', {k: round(v, 1) for k, v in out['token'].items()})

if __name__ == '__main__':
    main()
