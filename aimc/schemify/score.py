"""Scorecard of the corrected Free tile from the block benches' results (row_results.json, col_results.json, sar_results.json).
Prints and writes score.json/score.md: issue interval, TOPS at 256 x 256, energy per MVM, TOPS/W, area (two ways), TOPS/mm2, TOPS in 100 mm2, noise n, against the digital bar.
usage: python3 score.py"""
import json, math, os
import design as D

H = os.path.dirname(os.path.abspath(__file__))
K_B = 1.380649e-23
FIN = 0.00146*1.3            # um2 per analog fin incl. spacing [assumed, the prompt's rule]
LOGIC_T = 0.022              # um2 per logic transistor [assumed]
SRAM_BIT = 0.03              # um2 per 6T bit [assumed: ASAP7 HD 6T is reported near 0.027 um2]
OV = 1.15                    # routing and layout overhead on everything [assumed]
ROWS, COLS, BLOCKS = 256, 256, 4
CH_TOTAL = COLS*BLOCKS*D.NCH
ADDER_J = 256*4*30e-15       # 4-block column adders and range shifts per MVM [assumed: 30 fJ per block result]
CLK_J = 0.1e-12*CH_TOTAL/D.NCH   # clock distribution per MVM [assumed: 0.1 pJ per column block]


def load(n):
    p = os.path.join(H, n)
    return json.load(open(p)) if os.path.exists(p) else None


def main():
    R, C, S = load('row_results.json'), load('col_results.json'), load('sar_results.json')
    miss = [n for n, x in (('row', R), ('col', C), ('sar', S)) if x is None]
    if miss: print('missing results:', miss)
    if miss: return
    out, L = {}, []
    # area: cell array (MOM over the cell's FEOL), row drivers, column switches, channels
    cell_feol = C['cell_feol_fins']*FIN + 4*SRAM_BIT + 42*LOGIC_T           # switches + 4 bits + static decode (42 T, the proposal's count)
    cell_mom = C['mom_F_per_cell']*1e15/D.MOM_DENS
    arr_stacked = ROWS*COLS*max(cell_feol, cell_mom)*1e-6
    arr_side = ROWS*COLS*(cell_feol+cell_mom)*1e-6
    ch_cap = (2*C['ch_F']*1e15/(D.MOS_DENS if C.get('ch_kind') == 'mos' else D.MOM_DENS))*CH_TOTAL*1e-6
    rows = ROWS*(R['fins_per_row']*FIN + R['decap_F_per_row']*1e15/D.MOS_DENS)*1e-6
    colsw = COLS*BLOCKS*C['fins_per_block']*FIN*1e-6
    chans = CH_TOTAL*(S['fins_per_channel']*FIN + S.get('logic_transistors_per_channel', 0)*LOGIC_T + S['mos_cap_F_per_channel']*1e15/D.MOS_DENS + S['mom_F_per_channel']*1e15/D.MOM_DENS)*1e-6
    for nm, arr in (('stacked (proposal)', arr_stacked), ('side by side', arr_side)):
        out.setdefault('area_mm2', {})[nm] = OV*(arr+rows+colsw+chans+ch_cap)
    out['area_split_mm2'] = dict(array_stacked=OV*arr_stacked, array_side=OV*arr_side, row_drivers=OV*rows, column_switches=OV*colsw, hold_caps=OV*ch_cap, channels=OV*chans)
    for k, (lib, T, vdd, vcm) in D.CORNERS.items():
        r, c, s = R['corners'][k], C['corners'][k], S['corners'][k]
        t_row = r['t_row_s']; t_ch = t_row + s['t_conv_s'] + s.get('t_ch_reset_s', 0.0)
        t_iss = max(t_row, t_ch/D.NCH); A = 131.072/(t_iss*1e9)
        E = ROWS*r['E_row_J'] + COLS*BLOCKS*(c['E_col_J'] + s['E_conv_J']) + ADDER_J + CLK_J
        kT = K_B*(T+273.15); nz = math.sqrt(2*kT/C['ch_F'] + s['sigma_cmp_V']**2 + (c['err_rms_units']*c['vu_V'])**2 + s.get('lsb_V', 0.0)**2/12)/c['vu_V']      # thermal on C_h, comparator, residual nonlinearity, quantisation
        row = dict(t_row_ps=t_row*1e12, t_channel_ps=t_ch*1e12, t_issue_ps=t_iss*1e12, limited_by='row' if t_row >= t_ch/D.NCH else 'converter', TOPS=A, E_MVM_pJ=E*1e12, TOPS_W=131072/(E*1e12),
                   n_units=nz, n_limit=1.5, W_per_mm2=A/(131072/(E*1e12))/out['area_mm2']['stacked (proposal)'])
        for nm, a in out['area_mm2'].items(): row[f'TOPS_mm2 {nm}'] = A/a; row[f'TOPS_100mm2 {nm}'] = 100*A/a
        row['digital_TOPS'], row['digital_100mm2'] = D.BAR[k]; out.setdefault('corners', {})[k] = row
    json.dump(out, open(os.path.join(H, 'score.json'), 'w'), indent=1)
    L += ['| corner | t_row ps | t_issue ps | limited by | TOPS 256x256 (digital) | TOPS in 100 mm2 stacked / side by side (digital) | pJ per MVM | TOPS/W | n (limit 1.5) |', '|'+'---|'*9]
    for k, x in out['corners'].items():
        L.append(f"| {k} | {x['t_row_ps']:.0f} | {x['t_issue_ps']:.0f} | {x['limited_by']} | {x['TOPS']:.0f} ({x['digital_TOPS']}) | {x['TOPS_100mm2 stacked (proposal)']:,.0f} / {x['TOPS_100mm2 side by side']:,.0f} ({x['digital_100mm2']:,}) | {x['E_MVM_pJ']:.0f} | {x['TOPS_W']:.1f} | {x['n_units']:.2f} |")
    L += ['', 'Area (mm2, with 15 % overhead): ' + ', '.join(f'{a} {v:.3f}' for a, v in out['area_split_mm2'].items()) + '; total ' + ', '.join(f'{a} {v:.3f}' for a, v in out['area_mm2'].items())]
    L += ['Assumed, not simulated: fin pitch rule, SRAM bit 0.03 um2, decode 42 T per cell, 15 % overhead, column adders 30 fJ per block result, clock 0.1 pJ per column block, MOM 5 fF/um2, MOS 45 fF/um2. Noise n: 2kT/C_h + comparator (bench) + residual linearity error (bench) + quantisation LSB^2/12 (bench LSB).']
    open(os.path.join(H, 'score.md'), 'w').write('\n'.join(L)+'\n'); print('\n'.join(L))


if __name__ == '__main__':
    main()
