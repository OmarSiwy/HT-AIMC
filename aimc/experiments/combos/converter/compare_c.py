"""compare7's sizing rule with the converter combinations, each assumption switchable so a waterfall can be printed. Imports compare7 for constants, cint and BASE; edits nothing there. usage: compare_c.py (runs the gate: compare7's c06 must come back as 25,413)
row: 'c7' = 16 FO4 + 30 ps and compare7's switch area; 'sim' = row2.json (two half phases + 3 FO4; switch size is a knob; reset and sample switches counted; ideal row wires and level buses).
cmp: 'c7' = gm/Id 12 with the 75 ps decision and 8 FO4 for logic and reset; 'sim' = gm/Id, decision and reset of ONE simulated circuit per corner (comp_scan2.json: input fins, tail, common mode and reset devices are knobs), max(8 FO4, reset) between decisions, clock-gate energy counted.
cf: 0 = 8 equal decisions; 1 = 5 coarse (C_int/16) + 4 fine = 9 cycles, one step of overlap, every channel its own fine comparator; 2 = same, m_f fine comparators shared by the n_il channels of a column and block (input gate loads C_h by charge sharing: the comparator is sized for the attenuated signal; mux 4 x 200 fins per channel).
Energy of 8 equal decisions is counted as 8 (compare7 counted 3 + 5/16 without paying the ninth cycle or the redundancy)."""
import json, math, os, sys
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H_, '..', '..', 'asap7')); import compare7 as C
def cint(sig, p): return 4*C.K*C.T*p['gamma']/(p['gmid']*p['dv']*sig*sig)      # closed form of compare7.cint (which bisects prim.comparator_noise)
J = lambda f: json.load(open(os.path.join(H_, f)))
CK = {'TT/27/0.7': 'TT', 'SS/-40/0.63': 'SS', 'FF/125/0.77': 'FF'}; COARSE = {'TT': 70.8/75.1, 'SS': 110.3/141.7, 'FF': 50.3/50.6}      # simulated: coarse (275 fF) at 400 uV over fine (4,400 fF) at 20 uV
ETA = '1-r'                                                      # '1-r' = compare7 (C_line includes C_h); 'share' = pair.py (C_h beside C_line): eta.py
FIN = 0.00146*1.3; CG = 0.066e-15; ROWF = float(os.environ.get('ROWF', '1'))
ROW = {}
if os.path.exists(os.path.join(H_, 'row2.json')):
    d_ = J('row2.json')
    for c in ('TT/27/0.7', 'SS/-40/0.63'): ROW[c] = {int(k)/41: v for k, v in d_['table'][c].items()}
    ROW['FF/125/0.77'] = {f/41: next(T for T, g, m in d_['rows'][f'FF/125/0.77 {f}'] if m <= 1.0) for f in (20, 29, 41, 61, 82, 123, 164)}      # FF: memory criterion only (the gain error has a 0.4 to 0.7 % floor that does not depend on the switch: unresolved)
SC = J('comp_scan2.json') if os.path.exists(os.path.join(H_, 'comp_scan2.json')) else None
def points(corner):
    k = CK[corner]; out = []
    for a, v in SC['op'].items():
        kf, tail, vcm = a.split(',')
        for rni in ('0.25', '0.5', '1.0'):
            r = SC['rst'][f'{kf},{rni}'][k]
            if r: out.append(dict(kf=int(kf), tail=float(tail), vcm=float(vcm), rni=float(rni), gmid=v[k][0], tdec=v[k][1]*1e-12, rst=r*1e-12))
    af = lambda q: (6+q['tail']+4*q['rni'])*q['kf']
    return [q for q in out if not any(o['gmid'] >= q['gmid'] and o['tdec']+o['rst'] <= q['tdec']+q['rst'] and af(o) <= af(q) and o is not q for o in out)]      # only points no other one beats in noise, time and area
PT = {}
def size(seg, H, cores, p, r, nil, f, n, row, cmp_, cf, fr=1.0, pt=None, m_f=None):
    c = p['corner']; card = C.C7[c]; fo4 = card['fo4_s']; B = seg*H; eta = 1-r if ETA == '1-r' else 1/(1+r); Vt = p['W']/(1+256*8.0*eta/(49*seg*math.sqrt(H))); vu = Vt*eta/(49*seg); nv = n*vu; nodes = lines = max(H, 2)
    Ch = C.K*C.T*(nodes*(1-r)+lines*r)/(f*nv*nv); Cl = Ch/r; scm = math.sqrt(1-f)*nv; blocks = 256/B; conv = blocks*256*nil; nline = blocks*256*H
    if cmp_ == 'c7': tdec, trst, gm, af, clk = C.TDEC[c]*1.2, 8*fo4, p['gmid'], 9.0, 0.0; kf = 1
    else: tdec, trst, gm, kf = pt['tdec']*1.2, max(8*fo4, pt['rst']), pt['gmid']*p['gmid']/C.BASE['gmid'], pt['kf']; af = (6+pt['tail']+4*pt['rni'])*kf; clk = (pt['tail']+4*pt['rni'])*kf*C.FIN_PER_FF
    Ci = cint(scm/math.sqrt(cores), dict(p, gmid=gm))
    if cmp_ == 'sim':
        for _ in range(12):
            cg = kf*C.FIN_PER_FF*Ci*1e15*CG
            if cg > Ch: return None                                # the shared comparator's own gate attenuates faster than a larger capacitor helps: no solution
            att = Ch/(Ch+cg) if cf == 2 else 1.0; Ci = cint(scm*att/math.sqrt(cores), dict(p, gmid=gm))
        cg = kf*C.FIN_PER_FF*Ci*1e15*CG
        if cg > 0.3*Ch: return None                                # the input gate would be a third of the hold capacitor: not credible
    tbf, tbc = tdec+trst, tdec*COARSE[CK[c]]+trst; tconv = 5*tbc+4*tbf if cf else 8*tbf
    trow = 16*fo4+30e-12 if row == 'c7' else 2*thalf(c, fr)+3*fo4; nf = nil
    tiss = max(trow, tconv/nil)
    if cf == 2: nf = max(1, min(nil, m_f)); tiss = max(tiss, 4*tbf/nf)
    nfine = blocks*256*nf*cores; ncoarse = conv*cores if cf else 0; ctot = Ci*(nfine+ncoarse/16); capi = 2*ctot; cmpa = af*C.FIN_PER_FF*ctot*1e15*FIN
    cap = (nline*Cl+conv*nodes*Ch+capi)*1e15/p['dens']; logic = 65536*48*p['tt']+conv*900*p['tt']*cores+256*264*p['tt']*(256/seg); cu = (Cl*(1-p['cfix_frac'])-seg*p['cw'])/(7*seg); rfin = lambda k: 1/(1/k['ronn']+1/k['ronp'])
    if row == 'c7': dac = 62*(65536*7*cu)*4.9*rfin(card)/(0.5*trow)*FIN; sw = 0
    else: tt = C.C7['TT/27/0.7']; dac = fr*62*(65536*7*cu)*4.9*rfin(tt)/(0.5*(16*tt['fo4_s']+30e-12))*FIN; sw = (conv*nodes*2000*Ch/2.83e-12+nline*25000*Cl/14.14e-12+(conv*nodes*400 if cf == 2 else 0))*FIN
    area = p['ov']*(p['refs']*cap+logic+dac+cmpa+sw)/1e6; A = 131.072/(tiss*1e9)
    cyc = (4+5/16) if cf else 8; cyc_e = (8-(8-p['nfine'])*(1-1/p['coarse'])) if cmp_ == 'c7' and not cf else cyc
    e = 65536*0.5*3.5*cu*0.3*Vt*0.7*p['bus']+blocks*256*cyc_e*cores*(2*Ci*0.7*p['dv']+clk*Ci*1e15*CG*0.49)+blocks*256*(9 if cf else 8)*40e-15; ov = p['ov']/1e6
    return dict(B100=A/area*100, A=A, tops_w=131.072/(e*1e9), area_mm2=area, line=ov*p['refs']*nline*Cl*1e15/p['dens'], hold=ov*p['refs']*conv*nodes*Ch*1e15/p['dens'], integ=ov*p['refs']*capi*1e15/p['dens'], dac=ov*dac, cmp=ov*cmpa, switches=ov*sw, logic=ov*logic, nil=nil, m_f=nf if cf == 2 else None, r=r, f=f, f_rel=fr, pt=pt, t_row_ps=trow*1e12, t_bit_ps=tbf*1e12, t_bit_coarse_ps=tbc*1e12, t_conv_ps=tconv*1e12, t_iss_ps=tiss*1e12, C_line_fF=Cl*1e15, C_h_fF=Ch*1e15, C_int_fF=Ci*1e15, unit_uV=vu*1e6, sig_cmp_uV=scm*1e6, Vtop_mV=Vt*1e3, seg=seg, H=H, cores=cores, n=n)
def thalf(c, f):
    t = ROW[c]; ks = sorted(t)
    for a, b in zip(ks, ks[1:]):
        if f <= b+1e-9: w = (math.log(max(f, a))-math.log(a))/(math.log(b)-math.log(a)); return ROWF*math.exp(math.log(t[a])*(1-w)+math.log(t[b])*w)*1e-12
    return ROWF*t[ks[-1]]*1e-12
def best(seg, H, cores, p, n, row='sim', cmp_='sim', cf=0, nils=(1, 2, 3, 4, 6, 8), rs=(0.1, 0.15, 0.2, 0.3), key='B100'):
    c = p['corner']
    if cmp_ == 'sim' and c not in PT: PT[c] = points(c)
    frs = (1.0,) if row == 'c7' else (0.5, 0.71, 1.0, 1.5, 2.0, 3.0, 4.0); out = None
    for r in rs:
        for nil in nils:
            for f in ((0.3, 0.5, 0.7) if cmp_ == 'c7' else (0.5, 0.7)):
                for fr in frs:
                    for pt in ((None,) if cmp_ == 'c7' else PT[c]):
                        for m in (range(1, nil+1) if cf == 2 else (None,)):
                            d = size(seg, H, cores, p, r, nil, f, n, row, cmp_, cf, fr, pt, m)
                            if d and (out is None or d[key] > out[key]): out = d
    return out
if __name__ == '__main__':
    d = best(64, 2, 1, dict(C.BASE), 1.6, 'c7', 'c7', 0, nils=(8,), rs=(0.05, 0.1, 0.15, 0.2, 0.3, 0.4)); print('gate: compare7 25413, here', round(d['B100']), 'TOPS/W', round(d['tops_w'])); assert abs(d['B100']-25413) < 2
    print('row table', {c: {round(k, 2): v for k, v in t.items()} for c, t in ROW.items()})
