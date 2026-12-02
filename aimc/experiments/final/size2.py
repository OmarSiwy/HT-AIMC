"""size.py with four corrections (track + reset inside the converter cycle, comparator clock energy, density applied to line and hold capacitors, speed objective key="A" = fastest worst corner that still meets the digital bar everywhere).
One sizing for c06 (nd 0) and c06 + digital top bit (nd 1), any MOS window W, every correction found by the combination study. Hardware is sized once and evaluated at TT/27/0.7, SS/-40/0.63, FF/125/0.77; the design maximises the WORST ratio to the digital bar over the three.
Signal: array Ca with cw and cfix in it, C_h beside it (share). Noise: 2 kT/C_h + comparator. Row phase: combo-converter's simulated half phases (compare_c.thalf, PMOS slvt); other switch: size scaled by its resistance (K, ksw), T-gate = two devices per position.
Comparator: gm/Id, decision and reset of one simulated circuit per corner (comp_scan2.json). Digital half: combos/digital_msb (placement wires, 3-corner period factors). usage: size.py (prints nothing; imported by run.py)"""
import json, math, os, sys
H_ = os.path.dirname(os.path.abspath(__file__)); C_ = os.path.join(H_, '..', 'combos')
for d in ('converter', 'digital_msb', 'capacitor'): sys.path.insert(0, os.path.join(C_, d))
sys.path.insert(0, os.path.join(H_, '..', 'asap7')); import compare_c as CC, msb, combo as CB
C7 = CC.C; K, T, P = C7.K, C7.T, C7.BASE; FIN = CC.FIN; MEAS = msb.MEAS; NILS = (4, 5, 6, 8, 10)
CORN = {'TT/27/0.7': 'typ', 'SS/-40/0.63': 'slow', 'FF/125/0.77': 'fast'}; BAR = {'typ': 25508, 'slow': 20687, 'fast': 28496}; DIGK = {'TT/27/0.7': 1.0, 'SS/-40/0.63': 1.40, 'FF/125/0.77': 0.90}
KP = {'TT/27/0.7': 2.2, 'SS/-40/0.63': 2.4, 'FF/125/0.77': 2.2}                        # R of the PMOS slvt row switch of combo-converter's deck over the card (its record, section 8)
def pts(corner):
    return {k: next((dict(q, k=k) for q in CC.points(corner) if (q['kf'], q['tail'], q['vcm'], q['rni']) == k), None) for k in {(q['kf'], q['tail'], q['vcm'], q['rni']) for q in CC.points(corner)}}
PTS = {c: pts(c) for c in CORN}; COMMON = [k for k in PTS['TT/27/0.7'] if all(PTS[c].get(k) for c in CORN)]
def geom(nd, W, dev, top, r, f, n):
    """array, unit, hold capacitor, window swing for noise of n product units (7-step scale of the whole weight)"""
    u, y = 7 >> nd, 8.0*MEAS[nd]; Ca = 5e-12
    for _ in range(300):
        phi = (Ca*(1-P['cfix_frac'])-64*P['cw'])/Ca
        if phi <= 0.02: return None
        g = (1-r)*phi; Vt = W/(1+256*y*g/(7*u*64*math.sqrt(2))); unit = Vt*g/(7*u*64); nv = n*unit; Ch = 2*K*T/(f*nv*nv); new = Ch*(1-r)/r
        if abs(new/Ca-1) < 1e-10: break
        Ca = math.sqrt(Ca*new)
    scm = math.sqrt(1-f)*nv; return dict(u=u, nd=nd, W=W, dev=dev, top=top, r=r, f=f, n=n, Ca=Ca, Ch=Ch, cu=phi*Ca/(u*64), Vt=Vt, unit=unit, scm=scm)
def sw_r(dev, Vt, corner, W, top):
    """row-switch resistance over the card and area multiplier; PMOS cell: PMOS slvt from VDD down to VDD - Vt (like combo-converter's deck, extrapolated by its KP trend for Vt > 0.2); NMOS: slvt T-gate, 2 fins per position"""
    if dev[0] == 'p': return KP[corner]*(1+1.2*max(0, Vt-0.185)), 1.0
    return CB.ksw(dev, Vt, top, corner)/1.0, 2.0
def ev(g, corner, nil, fr, pk, copies, dig):
    card = C7.C7[corner]; fo4 = card['fo4_s']; pt = PTS[corner][pk]; kr, _ = sw_r(g['dev'], g['Vt'], corner, g['W'], g['top'])
    half = CC.thalf(corner, fr*KP[corner]/kr) if 0 else CC.thalf(corner, min(4.0, fr*KP[corner]/kr)); trow = 2*half+3*fo4
    tdec = pt['tdec']*1.2*P.get('ktd', 1.0); trst = max(8*fo4, pt['rst']*P.get('ktd', 1.0)); trow = trow*P.get('krow', 1.0)+P.get('drow', 0.0); t = max(trow, (trow+8*(tdec+trst))/nil)      # C_h stays on the line for the whole row phase (its reset half clears it), then 8 decisions: both belong to the channel's cycle
    if dig: t = max(t, dig['period_ps']*1e-12*DIGK[corner]/copies)
    return t, trow
def area(g, nil, fr, pk, copies, dig):
    dl, dh = CB.dens_of(g['dev'], g['W'], g['top'], 8.0*MEAS[g['nd']]); pt = PTS['TT/27/0.7'][pk]; tt = C7.C7['TT/27/0.7']; _, tg = sw_r(g['dev'], g['Vt'], 'TT/27/0.7', g['W'], g['top'])
    dl, dh = dl*P['dens']/45, dh*P['dens']/45; Ci = CC.cint(g['scm'], dict(P, gmid=pt['gmid'])); Cl = g['Ca']; conv = 2*256*nil; nline = 1024; af = (6+pt['tail']+4*pt['rni'])*pt['kf']
    cap = (nline*Cl/dl+conv*(2*g['Ch']/dh+2*Ci/P['dens']))*1e15; cu = g['cu']; rfin = 1/(1/tt['ronn']+1/tt['ronp']); dac = tg*fr*62*65536*g['u']*cu*4.9*rfin/(0.5*160e-12)*FIN
    sw = (conv*2*2000*g['Ch']/2.83e-12+nline*25000*Cl/14.14e-12)*FIN; cmpa = conv*af*C7.FIN_PER_FF*Ci*1e15*FIN; logic = 65536*48*P['tt']+conv*900*P['tt']+256*264*P['tt']*4
    ar = P['ov']*(P['refs']*cap+logic+dac+cmpa+sw)/1e6; ad = msb.um2(dig)*65536*copies/0.70*1.05e-6 if dig else 0.0
    eA = 65536*0.5*(g['u']/2)*cu*0.3*g['Vt']*0.7*P['bus']+512*8*(2*Ci*0.7*P['dv']+(pt['tail']+4*pt['rni'])*pt['kf']*C7.FIN_PER_FF*Ci*1e15*CC.CG*0.49)+512*8*40e-15; eD = msb.jrow(dig)*65536+msb.EBC if dig else 0.0
    return dict(area=ar+ad, area_d=ad, caps=P['refs']*cap/1e6, dac=P['ov']*dac/1e6, cmp=P['ov']*cmpa/1e6, Ci=Ci, e=eA+eD)
def pareto(L): return [o for o in L if not any(q is not o and q['period_ps'] <= o['period_ps'] and msb.um2(q) <= msb.um2(o) and (q['period_ps'] < o['period_ps'] or msb.um2(q) < msb.um2(o)) for q in L)]
def best(nd, W, dev, top, n, key='min', frs=(1.0, 1.5, 2.0, 3.0, 4.0), extra=0.0):
    out = None; opts = [None] if nd == 0 else pareto([o for o in msb.opts() if o['flavour'] == 'RVT' and o['wire_fF'] == 'geo' and o['nbits'] == nd])
    for r in (0.15, 0.2, 0.25, 0.3, 0.4):
        for f in (0.5, 0.7):
            g = geom(nd, W, dev, top, r, f, n)
            if g is None: continue
            for pk in COMMON:
                for nil in NILS:
                    for fr in frs:
                        for dig in opts:
                            for cp in ((0,) if dig is None else range(1, 6)):
                                a = area(g, nil, fr, pk, cp, dig); rr = {}
                                for c, nm in CORN.items():
                                    t, tr = ev(g, c, nil, fr, pk, cp, dig); t += extra*1e-12; A = 131.072/(t*1e9); rr[nm] = (A, A/a['area']*100)
                                m = min(v[1]/BAR[k] for k, v in rr.items())
                                if key == 'A': m = min(v[0] for v in rr.values())/1e4 if m >= 1.0 else m-10
                                if out is None or m > out['m']: out = dict(m=m, g=g, a=a, nil=nil, fr=fr, pk=pk, copies=cp, dig=dig, rr=rr, tw=131.072/(a['e']*1e9))
    return out
def acc_opts(o):
    g = o['g']; return dict(dev=g['dev'], W=g['W'], top=g['top'], Vtop=g['Vt'], base='hi', cu=g['cu'], cfix=P['cfix_frac']*g['Ca'], ch=g['Ch'], cmp=g['scm'], osv=0.3*g['unit'], nd=g['nd'], scu=0.008*math.sqrt(18.42e-15/g['cu']))
