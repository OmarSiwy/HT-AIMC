"""Sizing of the pair of 64-row lines with the real capacitor window, and calibration of n on the network. compare7.py's rule (same area, time, energy formulas), with: the hold node counted in the signal (share=1) or as compare7 has it (share=0), capacitor density from cv7.json for the window used, metal over the MOS (dens added per block), and the excursion allowance ymax.
  combo.py sweep        sweep of the window for each device, n calibrated at 192 x 4 (D <= 0.033, worst >= 26.6)  -> sweep.json
size() returns compare7's dict. compare7.py itself is imported, not changed."""
import json, math, os, sys
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H_, '..', '..', 'asap7')); sys.path.insert(0, H_)
import compare7 as C7, tile
K, T = C7.K, C7.T; BASE = C7.BASE
def dens_of(dev, W, top, ymax, base='mean'):                                       # fF/um2 at TT/27, mean over the row window; hold: at the line common mode; scaled so that C(0.7) = 45 is compare7's number
    e = (W-vt(W, 0.76, ymax))/2; f = tile.curve(dev, 'TT/27'); hi, lo = top-e, top-e-vt(W, 0.76, ymax); ref = float(tile.curve('pmos_slvt', 'TT/27')(0.7)); return 45*f.integrate(lo, hi)/(hi-lo)/ref*1.0, 45*float(f(hi))/ref
TG = json.load(open(os.path.join(H_, 'tgate.json')))
def ksw(dev, Vt, top, corner):                                                      # worst T-gate (slvt, one n and one p fin, tgate.json) resistance over the row levels, against compare7's ronn || ronp. PMOS cells: levels top - Vt .. top; NMOS cells: 0 .. Vt
    t = TG[corner+'/slvt']; lo, hi = (top-Vt, top) if dev[0] == 'p' else (0.0, Vt); R = [r for l, r in zip(t['levels'], t['ohm']) if lo-.025 <= l <= hi+.025]; return max(R)/t['card_ohm']
def vt(W, eta, ymax): return W/(1+256*ymax*eta/(49*64*math.sqrt(2)))
def size(n, W, p, share=1, dev='pmos_slvt', top=0.70, ymax=8.0, dm_cell=0.0, dm_hold=0.0, dm_int=0.0, r=0.2, nil=8, f=0.5):
    card = C7.C7[p['corner']]; dl, dh = dens_of(dev, W, top, ymax); dl, dh = dl*p['dens']/45, dh*p['dens']/45; dc = p['dens']
    eta = 0.8
    for _ in range(12):
        Vt = vt(W, eta, ymax); vu = Vt*eta/(49*64); nv = n*vu; skt, scm = math.sqrt(f)*nv, math.sqrt(1-f)*nv
        Ch = 2*K*T/skt**2 if share else K*T*(2/(1+r)+2*r)/skt**2; Cl = Ch/r            # noise exactly as pair.py (share: kT/C_h per sampled node)
        cu7 = (Cl*(1-p['cfix_frac'])-64*p['cw'])/64; eta = 64*cu7/(Cl*(1+r)) if share else 64*cu7/Cl
    Ci = C7.cint(scm, p); tb = C7.TDEC[p['corner']]*1.2+8*card['fo4_s']; trow = 16*card['fo4_s']+30e-12; tiss = max(trow, 8*tb/nil); conv = 2*256*nil; nline = 1024
    # density of each block: MOS plus the metal stacked over it. The line's cells hold 'cu7' = MOS + metal; line metal fixed wires are in cfix.
    cap = (nline*Cl/(dl+dm_cell)+conv*(2*Ch/(dh+dm_hold)+2*Ci/(dc+dm_int)))*1e15; logic = 65536*48*p['tt']+conv*900*p['tt']+256*264*p['tt']*4
    cu_ = cu7/7; rfin = 1/(1/card['ronn']+1/card['ronp']); fins = 62*(65536*7*cu_)*4.9*rfin/(0.5*trow); dac = fins*0.00146*1.3; cmpa = conv*9*C7.FIN_PER_FF*Ci*1e15*0.00146*1.3
    dacs = dac*ksw(dev, Vt, top, p['corner']); area_sw = p['ov']*(p['refs']*cap+logic+dacs+cmpa)/1e6
    area = p['ov']*(p['refs']*cap+logic+dac+cmpa)/1e6; A = 131.072/(tiss*1e9)
    e_cell = 65536*0.5*3.5*cu_*0.3*Vt*0.7*p['bus']; e_conv = 2*256*(8-(8-p['nfine'])*(1-1/p['coarse']))*2*Ci*0.7*p['dv']; e_log = 2*256*8*40e-15; tw = 131.072/((e_cell+e_conv+e_log)*1e9)
    return dict(n=n, W=W, r=r, n_il=nil, f=f, Vtop_mV=Vt*1e3, unit_uV=vu*1e6, C_line_fF=Cl*1e15, C_h_fF=Ch*1e15, C_int_fF=Ci*1e15, cu_fF=cu_*1e15, t_iss_ps=tiss*1e12, sig_cmp_uV=scm*1e6, caps_mm2=p['refs']*cap/1e6, lines_mm2=p['refs']*nline*Cl*1e15/(dl+dm_cell)/1e6, hold_mm2=p['refs']*conv*2*Ch*1e15/(dh+dm_hold)/1e6, int_mm2=p['refs']*conv*2*Ci*1e15/(dc+dm_int)/1e6, dac_mm2=dac/1e6, logic_mm2=logic/1e6, cmp_mm2=cmpa/1e6, area_mm2=area, dac_sw_mm2=dacs/1e6, area_sw_mm2=area_sw, B100_sw=A/area_sw*100, A=A, B100=A/area*100, tops_w=tw, phi=dm_cell/(dl+dm_cell), hmet=dm_hold/(dh+dm_hold))
RGRID, FGRID, NGRID = (0.1, 0.15, 0.2, 0.3, 0.4, 0.6, 0.8, 1.0), (0.3, 0.5, 0.7), (1, 2, 4, 8)
def best(n, W, p=BASE, **kw): return max((size(n, W, p, r=r, f=f, nil=nl, **kw) for r in RGRID for f in FGRID for nl in NGRID), key=lambda d: d['B100'])
# mismatch of one unit scales with its area from compare7's 0.8 % at 18.4 fF (ASSUMED there)
def tileopt(d, dev, W, **kw): return dict(dev=dev, W=W, Vtop=d['Vtop_mV']*1e-3, cu=d['cu_fF']*1e-15, cfix=BASE['cfix_frac']*d['C_line_fF']*1e-15, ch=d['C_h_fF']*1e-15, cmp=d['sig_cmp_uV']*1e-6, scu=0.008*math.sqrt(18.42/d['cu_fF']), osv=0.3*d['unit_uV']*1e-6, phi=d['phi'], hmet=d['hmet'], **kw)
def calibrate(dev, W, corners, skw, tkw, nlo=0.9, nhi=2.8, tol=0.04):
    """largest n for which the worst of 'corners' gives D <= 0.033 and worst layer >= 26.6 dB at 192 x 4; bisection, every evaluation kept"""
    hist = []
    def ok(n):
        d = best(n, W, dev=dev, **skw); R = [tile.run(tileopt(d, dev, W, **{**tkw, 'cor': c})) for c in corners]; D, w = max(x['D'] for x in R), min(x['worst_dB'] for x in R); hist.append((round(n, 3), D, w, [round(float(x['gain_dev']), 4) for x in R])); return D <= 0.033 and w >= 26.6
    if not ok(nlo): return None, hist
    while nhi-nlo > tol:
        m = (nlo+nhi)/2
        if ok(m): nlo = m
        else: nhi = m
    return nlo, hist
