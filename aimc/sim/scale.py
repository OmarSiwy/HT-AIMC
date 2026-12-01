"""First-order projection of every tile to a K x N MVM (default 256 x 256).

Timing and energy use each tile's own parameter values (read from its .va
through vamini), with the same equations the tile's header states, extended by:
  - bitline time constants grow with rows: tau(K) = tau(16) * (0.5 + 0.5 K / 16)
  - charge-share lines grow with rows: C_line(K) = K WMAX c_u + c_par (gain only, timing unchanged)
  - bit-serial tiles keep their 8-bit per-plane ADC (an exact plane needs
    ceil(log2(K WMAX)) + 1 bits; the shortfall is reported as clipping risk)
  - the systolic baseline is K x N PEs at the same clock
Area uses the placeholder constants in AREA (16 nm-class guesses, replace with
PDK data). Everything here is a projection, not a measurement.
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from run_mirror import tile, ARCHS, ROOT
from vamini import Exec

VDD = 0.8
def E_ADC(b):
    return (100e-15 * b + 1e-18 * 4.0 ** b) * VDD * VDD

AREA = dict(  # um^2, placeholders
    rram=0.03, flash=0.05, gain=0.06, mtj=0.06,
    sram_cap7=1.0, sram_cap3=0.6, dcdl=2.5, pe=80.0, dig_bit=1.5,
    tia=200.0, integ=200.0, sh=30.0, cco=400.0, tdc=300.0, neuron=150.0, cc=20.0,
    dac1=5.0, dac4=50.0, pwm=20.0, sa=50.0)
def A_SAR(b, fast=False):
    return (300.0 + 3.0 * 2 ** b) * (3.0 if fast else 1.0)

EX = 56 / 15.0            # E|w| for w uniform in -7..7
EX2 = 0.3111              # E[(x/15)^2], x uniform 0..15
EXF = 0.5                 # E[x/15]
EB = 0.5                  # E[bit]

def proj(a, p, K=256, N=256):
    r = dict(K=K, N=N)
    tk = lambda tau: tau * (0.5 + 0.5 * K / 16.0)
    MAC = K * N
    clip = None
    if a in ('a01_xbar_tia', 'n02_pingpong', 'n06_abft'):
        t_on = p['t_dac'] + p['n_tau'] * tk(p['tau_bl'])
        g_avg = p['g_max'] * EX / 7
        e_cells = MAC * g_avg * p['v_rd'] ** 2 * EX2 * t_on
        if a == 'a01_xbar_tia':
            nconv, t_lat = N, t_on + 8 * p['t_bit']
            t_iss = t_lat
            e = K * p['e_dac'] + e_cells + N * (p['p_tia'] * t_on + E_ADC(8))
            area = 2 * MAC * AREA['rram'] + N * (AREA['tia'] + A_SAR(8)) + K * AREA['dac4']
        elif a == 'n02_pingpong':
            msh = 4                                   # columns per shared ADC, as in the tile
            nconv = N
            t_lat = t_on + msh * p['t_conv']
            t_iss = max(t_on, msh * p['t_conv'])
            e = K * p['e_dac'] + e_cells + N * (p['p_tia'] * t_on + p['e_sh'] + p['e_conv_x'] * E_ADC(8))
            area = 2 * MAC * AREA['rram'] + N * (AREA['tia'] + 2 * AREA['sh']) + N / msh * A_SAR(8, True) + K * AREA['dac4']
        else:
            nconv = N + 1
            t_lat = t_on + p['nbit_c'] * p['t_bit_fast'] + p['t_chk'] + 0.05 * p['nbit_c'] * p['t_bit']
            t_iss = t_lat
            e = K * p['e_dac'] + e_cells * (1 + 1.0 / N) + (N + 1) * p['p_tia'] * t_on \
                + N * E_ADC(8) * 1.05 + E_ADC(p['nbit_c'])
            area = 2 * (MAC + K) * AREA['rram'] + (N + 1) * (AREA['tia'] + A_SAR(8)) + K * AREA['dac4']
        r['ir_drop'] = p['r_wire'] * g_avg * K * K / 2 * EXF
    elif a == 'a02_xbar_isaac':
        t_rd = p['t_dac'] + p['n_tau'] * tk(p['tau_bl'])
        nsh = 128                                     # ISAAC: one 1.28 GS/s ADC per 128 bitlines
        P = max(t_rd, nsh * p['t_conv'])
        t_lat = t_rd + 3 * P + nsh * p['t_conv']
        t_iss = t_lat
        nconv = 4 * N
        g_avg = p['g_max'] * EX / 7
        e = 4 * (MAC * g_avg * p['v_rd'] ** 2 * EB * t_rd + K * EB * p['e_dac'] + N * p['e_sh']) \
            + nconv * (E_ADC(8) + p['e_sa'])
        area = 2 * MAC * AREA['rram'] + N * AREA['sh'] + N / nsh * A_SAR(8, True) + K * AREA['dac1'] + N * AREA['sa']
        clip = math.ceil(math.log2(K * 7)) + 1
        r['ir_drop'] = p['r_wire'] * g_avg * K * K / 2 * EB
    elif a == 'a03_xbar_cco':
        t_w = 2 ** p['nbit'] * p['t_cco']
        t_lat = t_w + p['t_rst']
        t_iss = t_lat
        nconv = N
        g_avg = p['g_max'] * EX / 7
        e = MAC * g_avg * p['v_rd'] ** 2 * EXF * t_w + K * p['e_pwm'] + N * p['p_cco'] * t_w
        area = 2 * MAC * AREA['rram'] + N * AREA['cco'] + K * AREA['pwm']
        r['ir_drop'] = p['r_wire'] * g_avg * K * K / 2 * EXF
    elif a == 'a04_flash_subvt':
        t_pl = p['t_dac'] + p['n_tau'] * tk(p['tau_bl'])
        t_lat = 4 * (t_pl + p['nbit'] * p['t_bit'])
        t_iss = t_lat
        nconv = 4 * N
        e = 4 * (MAC * EB * p['i_lsb'] * EX * 2 * p['vd'] * t_pl + K * EB * p['e_dac']) + nconv * (E_ADC(8) + p['e_sa'])
        area = 2 * MAC * AREA['flash'] + N * (A_SAR(8) + AREA['sa']) + K * AREA['dac1']
        clip = math.ceil(math.log2(K * 7)) + 1
    elif a == 'a05_cap_sram':
        t_lat = 4 * (p['t_cmp'] + p['t_sh'] + p['nbit'] * p['t_bit'])
        t_iss = t_lat
        nconv = 4 * N
        e = 4 * MAC * EB * EX * p['c_u'] * VDD ** 2 + nconv * (E_ADC(8) + p['e_sa'])
        area = MAC * AREA['sram_cap7'] + N * (A_SAR(8) + AREA['sa']) + K * AREA['dac1']
        clip = math.ceil(math.log2(K * 7)) + 1
    elif a == 'a06_vmode_rram':
        tau = 100e-15 * (K / 16) / (2 * K * p['g_c'])     # C_BL grows with K, so does sum G
        t_pl = p['t_dac'] + p['n_tau'] * tau
        t_lat = 4 * (t_pl + p['nbit'] * p['t_bit'])
        t_iss = t_lat
        nconv = 4 * N
        e = 4 * (MAC * 2 * p['g_c'] * p['v_rd'] ** 2 * EB * t_pl + K * EB * p['e_dac']) + nconv * (p['e_neu'] + p['e_sa'])
        area = 2 * MAC * AREA['rram'] + N * (AREA['neuron'] + AREA['sa']) + K * AREA['dac1']
        r['v_unit_uV'] = 1e6 * p['v_rd'] * p['g_d'] / (K * p['g_c'])
        clip = math.ceil(math.log2(K * 7)) + 1
    elif a == 'a07_mram_rsum':
        t_lat = 4 * (p['t_pre'] + K * p['r_l'] * (1 + p['tmr']) * p['c_s'] * math.log(2) + p['t_tdc'])
        t_iss = t_lat
        nconv = 4 * 6 * N
        e = nconv * (p['c_s'] * VDD ** 2 * (K / 16) + p['e_tdc'] + p['e_sa'])
        area = 6 * MAC * AREA['mtj'] * 2 + 6 * N * AREA['tdc'] + K * AREA['dac1']
    elif a == 'a08_pwm_time':
        t_lat = 15 * p['t_pwm'] + 2 ** p['nbit'] * p['t_tdc'] + p['t_rst']
        t_iss = t_lat
        nconv = N
        g_avg = p['g_max'] * EX / 7
        e = MAC * g_avg * p['v_rd'] ** 2 * EXF * 15 * p['t_pwm'] + K * p['e_dtc'] + N * (p['e_tdc'] + p['p_int'] * 15 * p['t_pwm'])
        area = 2 * MAC * AREA['rram'] + N * (AREA['integ'] + AREA['tdc']) + K * AREA['pwm']
        r['ir_drop'] = p['r_wire'] * g_avg * K * K / 2 * EXF
    elif a == 'a09_gain_cell':
        t_pl = p['t_dac'] + p['n_tau'] * tk(p['tau_bl'])
        t_lat = 4 * (t_pl + p['nbit'] * p['t_bit'])
        t_iss = t_lat
        nconv = 4 * N
        e = 4 * (MAC * EB * p['i_lsb'] * EX * p['vd'] * t_pl + K * EB * p['e_dac']) + nconv * (E_ADC(8) + p['e_sa']) \
            + 2 * MAC * p['e_wr'] * t_iss / p['t_ref']
        area = 2 * MAC * AREA['gain'] + N * (A_SAR(8) + AREA['sa']) + K * AREA['dac1']
        clip = math.ceil(math.log2(K * 7)) + 1
    elif a == 'a10_sa_ref':
        t_lat = (K + N) * p['t_clk']
        t_iss = p['t_clk']
        nconv = 0
        e = MAC * p['e_mac'] + (K + N) * p['e_io']
        area = MAC * AREA['pe']
    elif a in ('n01_ascpa', 'n08_casp'):
        n_st = K // 16                                # 16 rows per stage at scale (tile: 4)
        hy = a == 'n08_casp'
        t_lat = n_st * p['t_hop'] + p['nbit'] * p['t_bit'] + (p['t_add'] if hy else 0)
        if hy:
            t_iss = max(p['t_hop'], p['nbit'] * p['t_bit'] / p['n_il'], p['nbit_r'] * p['t_bit'] / (p['n_il'] * p['ref_every']))
        else:
            t_iss = max(p['t_hop'], p['nbit'] * p['t_bit'] / p['n_il'])
        nconv = N + (1.0 / p['ref_every'] if hy else 0)
        lsbw = 1.5 if hy else EX                      # mean analog weight units per cell
        e = K * EXF * 2 * p['e_dac'] + MAC * EXF * lsbw * p['c_u'] * VDD ** 2 \
            + n_st * (2 * N + (1 if hy else 0)) * p['e_hop'] + N * E_ADC(p['nbit']) \
            + ((MAC * p['e_dmac'] + E_ADC(p['nbit_r']) / p['ref_every']) if hy else 0)
        area = MAC * (AREA['sram_cap3'] + AREA['dig_bit'] if hy else AREA['sram_cap7']) \
            + n_st * (2 * N + 1) * 2 * AREA['sh'] + N * p['n_il'] * A_SAR(p['nbit']) + K * AREA['dac4'] \
            + ((p['n_il'] * A_SAR(p['nbit_r']) + K * AREA['sram_cap3']) if hy else 0)
        r['hops'] = n_st
    elif a == 'n03_tdac':
        stage = p['tau0'] + p['tau_lsb'] * 15 * EX / 2
        t_lat = K * stage + p['t_tdc']
        t_iss = max(p['tau0'] + p['tau_lsb'] * 105, p['t_tdc_dead'],
                    128 * 4.0 * math.sqrt(K / 16) * p['tau_lsb'] / p['n_tdc'],
                    p['n_coh'] * p['tau_lsb'] * math.sqrt(K))      # edge-arrival spread across columns
        nconv = N
        e = 2 * MAC * (p['e_st0'] + p['e_stl'] * 15 * EX / 4) + N * p['e_tdc'] * math.sqrt(K / 16)
        area = MAC * AREA['dcdl'] + N * p['n_tdc'] * AREA['tdc']
        r['tdc_range_ns'] = 1e9 * K * p['tau_lsb'] * 105 / 2
        r['jitter_lsb'] = math.sqrt(2 * K) * p['sigma_j'] / (4.0 * math.sqrt(K / 16) * p['tau_lsb'])
    elif a == 'n04_hybrid_msb':
        t_lat = p['t_cmp'] + p['t_sh'] + p['t_cc'] + p['nbit'] * p['t_bit'] + p['t_add']
        t_iss = max(p['t_cmp'] + p['t_sh'] + p['t_cc'], p['nbit'] * p['t_bit'])
        nconv = N * 0.9
        e = K * EXF * 2 * p['e_dac'] + MAC * (p['e_dmac'] + EXF * 1.5 * p['c_u'] * VDD ** 2) + N * (p['e_cc'] + 0.9 * E_ADC(p['nbit']))
        area = MAC * (AREA['sram_cap3'] + AREA['dig_bit']) + N * (2 * A_SAR(p['nbit']) + AREA['cc']) + K * AREA['dac4']
    elif a == 'n05_os_accum':
        grp_rows = 16 // p['n_grp']
        n_grp = K // grp_rows
        t_int = p['t_dac'] + p['n_tau'] * p['tau_g']
        t_lat = n_grp * t_int + p['nbit'] * p['t_bit']
        t_iss = t_lat
        nconv = N
        g_avg = p['g_max'] * EX / 7
        e = K * p['e_dac'] + MAC * g_avg * p['v_rd'] ** 2 * EX2 * t_int + N * (p['p_int'] * n_grp * t_int + E_ADC(8))
        area = 2 * MAC * AREA['rram'] + N * (AREA['integ'] + A_SAR(8)) + K * AREA['dac4']
        r['ir_drop'] = p['r_wire'] * g_avg * grp_rows * grp_rows / 2 * EXF
    elif a == 'n07_cap_bp_pipe':
        t_lat = p['t_cmp'] + p['t_sh'] + p['nbit'] * p['t_bit']
        t_iss = max(p['t_cmp'] + p['t_sh'], p['nbit'] * p['t_bit'])
        nconv = N
        e = K * EXF * 2 * p['e_dac'] + MAC * EXF * EX * p['c_u'] * VDD ** 2 + N * E_ADC(p['nbit'])
        area = MAC * AREA['sram_cap7'] * 2 + N * A_SAR(p['nbit']) + K * AREA['dac4']   # two cap banks
        r['v_unit_uV'] = 1e6 * VDD * p['c_u'] / (15 * (K * 7 * p['c_u'] + p['c_par']))
    else:
        raise KeyError(a)
    ops = 2.0 * MAC
    r.update(t_lat_ns=1e9 * t_lat, t_iss_ns=1e9 * t_iss, nconv=nconv, conv_per_mac=nconv / MAC,
             e_mvm_nJ=1e9 * e, fj_per_mac=1e15 * e / MAC, tops=ops / t_iss / 1e12,
             tops_w=ops / e / 1e12, area_mm2=area / 1e6, tops_mm2=ops / t_iss / 1e12 / (area / 1e6),
             plane_bits_needed=clip)
    return r

def params_of(a):
    m, _ = tile(a, False)
    ex = Exec(m)
    return {d.name: ex.env[d.name] for d in m.decls.values() if d.typ.startswith('param')}

if __name__ == '__main__':
    out = {}
    for K, N in ((16, 4), (256, 256), (1024, 256)):
        for a in ARCHS:
            out.setdefault(a, {})[f'{K}x{N}'] = proj(a, params_of(a), K, N)
    json.dump(out, open(os.path.join(ROOT, 'sim', 'results', 'scale.json'), 'w'), indent=1)
    print(f"{'arch':16s} {'TOPS':>8s} {'TOPS/W':>8s} {'mm2':>7s} {'TOPS/mm2':>9s} {'fJ/MAC':>7s} {'conv/MAC':>9s} {'lat ns':>7s}  (256 x 256)")
    for a in ARCHS:
        r = out[a]['256x256']
        print(f"{a:16s} {r['tops']:8.2f} {r['tops_w']:8.1f} {r['area_mm2']:7.3f} {r['tops_mm2']:9.1f} "
              f"{r['fj_per_mac']:7.2f} {r['conv_per_mac']:9.5f} {r['t_lat_ns']:7.1f}"
              + (f"  ir {r['ir_drop']:.2f}" if 'ir_drop' in r else '')
              + (f"  plane ADC needs {r['plane_bits_needed']}b" if r['plane_bits_needed'] else ''))
