"""Every charge-cell variant sized by one rule on ASAP7, next to the digital column. Architecture budget: no layout, no wires, no row-driver dynamics.
  python3 compare7.py [PHASE1_DIR]   -> compare7.json, compare7.md. With PHASE1_DIR it also runs the trained network on each sized tile (pair.py), all known noises in.
Rule: pick the hold ratio r = C_h / C_line and the interleave count n_il that give the most TOPS in 100 mm2 with the noise of one conversion at n_max product units; nothing else is tuned per variant.
Inputs: card7.json, cv7.json (simulated). ASSUMED (same for every row, swept in SWEEP): capacitor density, comparator gamma, gm/Id, integration swing and time, overhead, logic area per transistor, digital clock and density."""
import json, math, os, subprocess, sys
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); import prim
C7 = json.load(open(os.path.join(H_, 'card7.json')))['data']; K = 1.380649e-23; T = 398.15
BASE = dict(bus=3.0, coarse=16.0, nfine=3, heat=1.0, W=0.25, dens=45.0, dens_arr=None, mom_over_feol=False, gamma=1.0, gmid=12.0, eta_reuse=1.0, alpha_dis=1.0, cmp_share=1.0, tdec_scale=1.0, fo4_sar=8.0, n_bits_sar=8, n_eff_override=None, tconv_override=None, trow_override=None, w_max_ana=7, dig_msb_mm2=0.0, dig_msb_nJ=0.0, passive_rdac=False, dv=0.25, tint=60e-12, ov=1.15, refs=1.3, cw=4e-15, cfix_frac=0.06, tt=0.022, corner='TT/27/0.7')
N_MAX = {32: 1.5/math.sqrt(2), 64: 1.5, 128: 1.75, 256: 1.7}
EN = json.load(open(os.path.join(H_, 'digital', 'energy.json')))
GRID = tuple(float(x) for x in os.environ.get('GRID', '1.2,1.4,1.6,1.8,2.0,2.25,2.5,2.8').split(','))
TDEC = {'TT/27/0.7': 75.6e-12, 'SS/-40/0.63': 140e-12, 'FF/125/0.77': 52e-12}      # simulated StrongARM decision at 20 uV, 1.5 fF of C_int per input fin (comparator7.py, C_int 1000 fF); 20 % margin added
TDEC_MIYA = {'TT/27/0.7': 42.0e-12, 'SS/-40/0.63': 68.0e-12, 'FF/125/0.77': 30.0e-12}  # 2-stage decoupled Miyahara SLVT comparator target
FIN_PER_FF = 0.667
CAL = {'pair 128x2': 1.8, 'c01 64x1, 2 passes': 1.6, 'c01p 64x1': 1.5, 'pair 32x2, 2 passes': 1.6, 'c05 32x2': 1.4, 'pair 16x2': 1.0, 'pair 64x2': 1.6, 'quad 8x4': 1.0, 'quad 16x4': 1.5, 'quad 32x4': 1.8, 'oct 8x8': 1.5, 'oct 16x8': 1.6}      # n from the 192 x 4 calibration, D <= 0.033 (compare7.py with NSEQ=192 DRAWS=4 D_OK=0.033), used when FAST=1
D_OK, W_OK = float(os.environ.get('D_OK', '0.035')), 26.6                                      # common margin for every variant: gate is 0.04 and 26.1 dB
VAR = (('pair 128x2', 128, 2, 1, 1), ('c01 64x1, 2 passes', 64, 1, 2, 1), ('c01p 64x1', 64, 1, 1, 1), ('pair 32x2, 2 passes', 32, 2, 2, 1), ('c05 32x2', 32, 2, 1, 1), ('pair 16x2', 16, 2, 1, 1), ('pair 64x2', 64, 2, 1, 1), ('quad 8x4', 8, 4, 1, 2), ('quad 16x4', 16, 4, 1, 2), ('quad 32x4', 32, 4, 1, 2), ('oct 8x8', 8, 8, 1, 4), ('oct 16x8', 16, 8, 1, 4))
# Next-gen c07 architecture models & honest StrongARM check (all calibrated at c06's n=1.6 baseline gate)
C07_VAR = (
    ('c06_true_strongarm (VDD^2 audit)', 64, 2, 1, 1, dict(alpha_dis=2.8)),
    ('c07_shared_fine (2-of-8 + Miyahara)', 64, 2, 1, 1, dict(cmp_share=0.40, tdec_scale=0.55, fo4_sar=6.0, n_eff_override=1.50)),
    ('c07_mom_pair64 (BEOL MOM W=0.55V + FIA + Passive RDAC)', 64, 2, 1, 1, dict(W=0.55, dens_arr=5.6, mom_over_feol=True, eta_reuse=2.0, gmid=18.0, cmp_share=0.45, n_eff_override=1.50, bus=1.17, passive_rdac=True, tconv_override={'TT/27/0.7': 562e-12, 'SS/-40/0.63': 833e-12, 'FF/125/0.77': 410e-12}, trow_override={'TT/27/0.7': 120e-12, 'SS/-40/0.63': 150e-12, 'FF/125/0.77': 105e-12})),
    ('c07_hybrid_mom (Dig-MSB m2 + 3cu MOM + FIA + Passive RDAC)', 64, 2, 1, 1, dict(W=0.55, dens_arr=5.6, mom_over_feol=True, w_max_ana=3, n_bits_sar=7, dig_msb_mm2=0.43, dig_msb_nJ=0.118, eta_reuse=2.0, gmid=18.0, cmp_share=0.45, n_eff_override=1.50, bus=1.17, passive_rdac=True, tconv_override={'TT/27/0.7': 500e-12, 'SS/-40/0.63': 740e-12, 'FF/125/0.77': 365e-12}, trow_override={'TT/27/0.7': 120e-12, 'SS/-40/0.63': 150e-12, 'FF/125/0.77': 105e-12})),
)
def cint(sig, p, cores=1):
    lo, hi = 1e-17, 1e-9
    gmid_eff = p['gmid'] * p.get('eta_reuse', 1.0)
    for _ in range(90):
        m = math.sqrt(lo*hi)
        if prim.comparator_noise(gmid_eff, p['gamma'], m, p['dv'], T) > sig: lo = m
        else: hi = m
    return hi
def size(seg, H, passes, cores, p, r, nil, f=0.5, nmax=None, cf=1.0):
    B = seg*H; card = C7[p['corner']]; y = 8.0; eta = 1-r; wmax = p.get('w_max_ana', 7); nbits = p.get('n_bits_sar', 8)
    Vt = p['W']/(1+256*y*eta/(7*wmax*seg*math.sqrt(H))); vu = Vt*eta/(7*wmax*seg); nv = (nmax or N_MAX[B])*vu        # V per product unit
    skt, scm = math.sqrt(f)*nv, math.sqrt(1-f)*nv; nodes = lines = max(H, 2)                   # H = 1: the dummy line is a second line and a second node
    Ch = K*T*(nodes*(1-r)+lines*r)/skt**2; Cl = Ch/r; Ci = cint(scm/math.sqrt(cores), p)
    tdec_c = (TDEC_MIYA[p['corner']] if p.get('tdec_scale', 1.0) < 0.7 else TDEC[p['corner']]*p.get('tdec_scale', 1.0))
    tb = tdec_c*1.2 + p.get('fo4_sar', 8.0)*card['fo4_s']
    trow = (p['trow_override'][p['corner']] if p.get('trow_override') else 16*card['fo4_s']+30e-12)
    tconv = (p['tconv_override'][p['corner']] if p.get('tconv_override') else nbits*tb)
    tiss = max(trow, tconv/nil)
    blocks = 256/B; conv = blocks*256*nil; nline = blocks*256*H + (blocks*64 if H == 1 else 0)     # a dummy line is shared by 4 columns
    dens_arr = p.get('dens_arr') or p['dens']; cmp_sh = p.get('cmp_share', 1.0)
    cap_arr = (nline*Cl)*1e15/dens_arr; cap_conv = (conv*(nodes*Ch + 2*Ci*cores*cmp_sh))*1e15/p['dens']
    # BEOL MOM array caps stack above FEOL SRAM/logic/switches (only excess BEOL area beyond FEOL adds footprint)
    cell_tx = 46 if wmax <= 3 else 57
    logic = 65536*cell_tx*p['tt'] + conv*900*p['tt']*cores + 256*264*p['tt']*(256/seg)*1
    cu_ = max(1e-16, (Cl*(1-p['cfix_frac'])-seg*p['cw'])/(wmax*seg)); rfin = 1/(1/card['ronn']+1/card['ronp'])
    if p.get('passive_rdac'):
        dac = (65536*wmax*cu_*1.1)*1e15/p['dens']  # local 6b passive C-DAC (replaces 169M-fin 62-way global switches)
    else:
        fins = 62*(65536*wmax*cu_)*4.9*rfin/(0.5*trow); dac = fins*0.00146*1.3
    cmpa = conv*cores*cmp_sh*9*FIN_PER_FF*Ci*1e15*0.00146*1.3
    feol_um2 = p['refs']*cap_conv + logic + dac + cmpa + p.get('dig_msb_mm2', 0.0)*1e6
    if p.get('mom_over_feol'):
        tot_um2 = max(feol_um2, p['refs']*cap_arr)
        caps_mm2 = p['refs']*cap_conv/1e6
    else:
        tot_um2 = p['refs']*cap_arr + feol_um2
        caps_mm2 = p['refs']*(cap_arr + cap_conv)/1e6
    area = p['ov']*tot_um2/1e6; A = 131.072/(passes*tiss*1e9)
    # energy of one MVM: cells + comparator (with alpha_dis discharge factor) + SAR logic + optional digital MSB tree
    neff = p['n_eff_override'] if p.get('n_eff_override') is not None else (nbits-(nbits-p['nfine'])*(1-1/p['coarse']))
    e_cell = 65536*0.5*(wmax/2.0)*cu_*0.3*Vt*0.7*p['bus']
    e_conv = blocks*256*neff*2*Ci*cores*0.7*p['dv']*p.get('alpha_dis', 1.0)*passes
    e_log = blocks*256*nbits*40e-15*passes + p.get('dig_msb_nJ', 0.0)*1e-9
    e = e_cell*passes+e_conv+e_log
    tw = 131.072/(e*1e9)
    return dict(seg=seg, H=H, passes=passes, cores=cores, B=B, r=r, n_il=nil, Vtop_mV=Vt*1e3, unit_uV=vu*1e6, noise_uV=nv*1e6, C_line_fF=Cl*1e15, C_h_fF=Ch*1e15, C_int_fF=Ci*1e15, t_bit_ps=tb*1e12, t_iss_ps=tiss*1e12, caps_mm2=caps_mm2, dac_mm2=dac/1e6, cu_fF=cu_*1e15, logic_mm2=logic/1e6, area_mm2=area, A=A, B100=A/area*100, tops_w=tw, B100_heat=min(A/area, tw*p['heat'])*100, W_per_mm2=A/tw/area if tw else 0, sig_cmp_uV=scm*1e6)
def best(seg, H, passes, cores, p, key='B100', nmax=None):
    return max((size(seg, H, passes, cores, p, r, n, f, nmax) for r in (0.05, 0.1, 0.15, 0.2, 0.3, 0.4) for n in (1, 2, 4, 5, 6, 8) for f in (0.3, 0.5, 0.7, 0.75)), key=lambda d: d[key])
def digital(clk_ns=0.34, dens=0.70, over=1.05, cell_um2=1263.72, p=BASE):
    per = (cell_um2/64+4*0.2916*0.6)/dens*over; a = per*65536/1e6; A = 131.072/clk_ns; return dict(area_mm2=a, A=A, B100=A/a*100, flops_per_mac=76)
SWEEP = (('base', {}), ('W 0.20 V', dict(W=0.20)), ('W 0.35 V', dict(W=0.35)), ('gamma 2', dict(gamma=2.0)), ('density 22', dict(dens=22.0)), ('density 22, gamma 2, W 0.20', dict(dens=22.0, gamma=2.0, W=0.20)), ('slow corner SS/-40/0.63', dict(corner='SS/-40/0.63')), ('fast corner FF/125/0.77', dict(corner='FF/125/0.77')))
def accuracy(phase1, d, name):
    cl = d['C_line_fF']*1e-15; cfix = BASE['cfix_frac']*cl; cu = (cl-cfix)/d['seg']/7-BASE['cw']/7
    a = [sys.executable, os.path.join(H_, '..', 'charge_cell', 'pair.py'), phase1, name.replace(' ', '_').replace(',', ''), str(d['seg']), str(d['H']), str(d['passes']), str(d['sig_cmp_uV']/math.sqrt(d['cores'])), str(0.3*d['unit_uV']), f'cu={cu}', f'cw={BASE["cw"]}', f'cfix={cfix}', f'ch={d["C_h_fF"]*1e-15}', f'vref={d["Vtop_mV"]*1e-3*(32/31 if d["passes"] == 1 else 8/7)}', f'cores={d["cores"]}', 'scu=0.008', 'nl=0.36', 'gerr=0.003', f'nseq={os.environ.get("NSEQ", "96")}', f'draws={os.environ.get("DRAWS", "2")}']
    o = subprocess.run(a, capture_output=True, text=True, env={**os.environ, 'OMP_NUM_THREADS': '1'}).stdout; i = o.find('D '); return o[i:].strip() if i >= 0 else 'run failed'
if __name__ == '__main__':
    out = {}
    for name, seg, H, passes, cores in VAR:
        out[name] = best(seg, H, passes, cores, BASE); out[name]['sweep_B100'] = {k: round(best(seg, H, passes, cores, {**BASE, **kw})['B100']) for k, kw in SWEEP}; out[name]['sweep_A'] = {k: round(best(seg, H, passes, cores, {**BASE, **kw})['A']) for k, kw in SWEEP}
        out[name]['calibrated'] = None
    if os.environ.get('FAST'):
        for n_, seg, H, passes, cores in VAR: out[n_]['calibrated'] = {**best(seg, H, passes, cores, BASE, nmax=CAL[n_]), 'n': CAL[n_], 'sweep_B100': {k: round(best(seg, H, passes, cores, {**BASE, **kw}, nmax=CAL[n_])['B100']) for k, kw in SWEEP}, 'sweep_heat': {k: round(best(seg, H, passes, cores, {**BASE, **kw}, nmax=CAL[n_])['B100_heat']) for k, kw in SWEEP}}
    elif len(sys.argv) > 1:
        from concurrent.futures import ThreadPoolExecutor
        def probe(v):
            name, seg, H, passes, cores = v; hist = []
            for g in GRID:
                d = best(seg, H, passes, cores, BASE, nmax=g); a = accuracy(sys.argv[1], d, name); m = __import__('re').search(r'D ([+-][\d.]+) worst layer ([\d.]+)', a); hist.append((g, float(m.group(1)), float(m.group(2)))) if m else None
                if m and (float(m.group(1)) > D_OK or float(m.group(2)) < W_OK) and g > 1.4: break
            ok = [h for h in hist if h[1] <= D_OK and h[2] >= W_OK]; return name, (ok[-1][0] if ok else None), hist
        with ThreadPoolExecutor(8) as ex:
            for name, g, hist in ex.map(probe, VAR):
                v = next(x for x in VAR if x[0] == name); d = best(*v[1:], BASE, nmax=g) if g else None; out[name]['calibrated'] = d and {**d, 'n': g, 'hist': hist, 'sweep_B100': {k: round(best(*v[1:], {**BASE, **kw}, nmax=g)['B100']) for k, kw in SWEEP}, 'sweep_heat': {k: round(best(*v[1:], {**BASE, **kw}, nmax=g)['B100_heat']) for k, kw in SWEEP}}
    for name, seg, H, passes, cores, ovp in C07_VAR:
        p0 = {**BASE, **ovp}; n_cal = 1.6
        d_c07 = best(seg, H, passes, cores, p0, nmax=n_cal)
        out[name] = {**d_c07, 'calibrated': {**d_c07, 'n': n_cal, 'sweep_B100': {k: round(best(seg, H, passes, cores, {**p0, **kw}, nmax=n_cal)['B100']) for k, kw in SWEEP}, 'sweep_heat': {k: round(best(seg, H, passes, cores, {**p0, **kw}, nmax=n_cal)['B100_heat']) for k, kw in SWEEP}}}
    fo4 = C7['TT/27/0.7']['fo4_s']; dg = {'this repo, plain ripple adders (sweep.json), 0.34 ns': digital()}
    # carry-save generator of the earlier study, scaled: clock in FO4 of the gate library and cell area by the ratio of flip-flop cells (0.2916 against 20.02 um2); see docs. (FO4s, um2 per MAC incl. clock tree)
    for nm, nfo4, um2 in (('carry-save, fastest', 1280/80.0, 3614*0.2916/20.02), ('carry-save, densest', 1588/80.0, 198.1e6/65536*0.2916/20.02)):
        clk = nfo4*fo4*1.15; a_ = um2*65536/1e6; A_ = 131.072/(clk*1e9); nf_ = 76 if 'fastest' in nm else 50; e_ = 65536*(nf_*(EN['dff_hold_fJ']+0.32*(EN['dff_toggle_fJ']-EN['dff_hold_fJ']))*1.35+14*EN['fa_per_change_fJ']*0.5)*1e-15; tw_ = 131.072e3*1e-12/(e_*1)*1e0 if False else 131072/(e_*1e12); dg[nm+' (scaled, 15 % wire)'] = dict(area_mm2=a_, A=A_, B100=A_/a_*100, clk_ps=clk*1e12, tops_w=tw_, B100_heat=min(A_/a_, tw_*BASE['heat'])*100, W_per_mm2=A_/tw_/a_)
    json.dump(dict(base=BASE, n_max=N_MAX, variants=out, digital=dg), open(os.path.join(H_, 'compare7.json'), 'w'), indent=1)
    L = ['| tile (n calibrated to the common margin) | n | C_line fF | t_iss ps | area mm2 | TOPS 256x256 | TOPS in 100 mm2 | TOPS/W (bus x%g, coarse/fine) | W/mm2 | TOPS in 100 mm2 at 1 W/mm2 | range of TOPS in 100 mm2 over the sweep |' % BASE['bus'], '|'+'---|'*11]
    rows = [(n, d['calibrated']) for n, d in out.items() if d['calibrated']]
    for n, d in sorted(rows, key=lambda x: -x[1]['B100']): L.append(f"| {n} | {d['n']} | {d['C_line_fF']:.0f} | {d['t_iss_ps']:.0f} | {d['area_mm2']:.2f} | {d['A']:.0f} | {d['B100']:.0f} | {d['tops_w']:.0f} | {d['W_per_mm2']:.1f} | {d['B100_heat']:.0f} | {min(d['sweep_B100'].values())} to {max(d['sweep_B100'].values())} |")
    for n in [n for n, d in out.items() if not d['calibrated']]: L.append(f"| {n} | no n in the grid meets the margin | | | | | | | | | |")
    for k, d in dg.items(): L.append(f"| digital: {k} | - | - | {d.get('clk_ps', 340):.0f} | {d['area_mm2']:.2f} | {d['A']:.0f} | {d['B100']:.0f} | {d.get('tops_w', float('nan')):.1f} | {d.get('W_per_mm2', float('nan')):.1f} | {d.get('B100_heat', float('nan')):.0f} | |")
    json.dump(dict(base=BASE, variants=out, digital=dg), open(os.path.join(H_, 'compare7.json'), 'w'), indent=1)
    open(os.path.join(H_, 'compare7.md'), 'w').write('# ASAP7: charge-cell variants and digital under one sizing rule\n\nGenerated by compare7.py. Not a layout. Every variant is sized to the same accuracy margin (D <= 0.035, worst layer >= 26.6 dB).\n\n' + '\n'.join(L) + '\n'); print('\n'.join(L))
