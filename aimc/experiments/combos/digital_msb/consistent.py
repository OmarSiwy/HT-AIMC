"""compare7's rule with the C_line inconsistency removed, for c06 (nd 0) and the hybrid (nd 1, nd 2): Ca = array of one line (cells + cw + cfix), C_h beside it, r = C_h/(Ca+C_h), unit = Vt (Ca/(Ca+C_h)) phi/(7 u seg) with phi = cell fraction of Ca (cw, cfix in), noise = 2 kT/C_h + cmp^2 exactly (pair.py's equipartition). Area counts Ca and 8 C_h. Same grid of n for every nd. usage: consistent.py cal | table"""
import json, math, os, sys, msb
from concurrent.futures import ThreadPoolExecutor
c7, K, T = msb.c7, msb.K, msb.T; P = c7.BASE; RS = (0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4); FILE = os.path.join(msb.HERE, 'consistent.json')
def solve(r, f, n, nd, p=P, seg=64, H=2):
    u, y = 7 >> nd, 8.0*msb.MEAS[nd]; Ca = 5e-12
    for _ in range(300):
        phi = (Ca*(1-p['cfix_frac'])-seg*p['cw'])/Ca
        if phi <= 0.02: return None
        g = (1-r)*phi; Vt = p['W']/(1+256*y*g/(7*u*seg*math.sqrt(H))); unit = Vt*g/(7*u*seg); nv = n*unit; Ch = 2*K*T/(f*nv*nv); new = Ch*(1-r)/r
        if abs(new/Ca-1) < 1e-10: break
        Ca = math.sqrt(Ca*new)
    scm = math.sqrt(1-f)*nv; return dict(Ca=Ca, Ch=Ch, cu=phi*Ca/(u*seg), Vt=Vt, unit=unit, nv=nv, scm=scm, Ci=c7.cint(scm, p), r=r, f=f, n=n, nd=nd, seg=seg, H=H, bits=8, Cl=Ca, u=u)
def full(a, nil, p=P):
    card = c7.C7[p['corner']]; B = a['seg']*a['H']; blocks = 256/B; conv = blocks*256*nil; nl = blocks*256*a['H']
    cap = (nl*a['Ca']+conv*2*(a['Ch']+a['Ci']))*1e15/p['dens']; logic = 65536*48*p['tt']+conv*900*p['tt']+256*264*p['tt']*(256/a['seg']); trow = 16*card['fo4_s']+30e-12; rfin = 1/(1/card['ronn']+1/card['ronp'])
    dac = 62*65536*a['u']*a['cu']*4.9*rfin/(0.5*trow)*0.00146*1.3; cmpa = conv*9*c7.FIN_PER_FF*a['Ci']*1e15*0.00146*1.3; return p['ov']*(p['refs']*cap+logic+dac+cmpa)/1e6, max(trow, 8*(c7.TDEC[p['corner']]*1.2+8*card['fo4_s'])/nil)
def best(nd, n, p=P, r=None, fl='RVT', wire='geo'):
    out = None
    for rr in ((r,) if r else RS):
        for f in (0.3, 0.5, 0.7):
            a = solve(rr, f, n, nd, p)
            if a is None: continue
            for nil in (1, 2, 4, 8):
                area, t = full(a, nil, p)
                for d in ([None] if nd == 0 else [o for o in msb.opts() if o['flavour'] == fl and o['wire_fF'] == wire and o['nbits'] == nd]):
                    for c in ((0,) if d is None else range(1, 9)):
                        tt = t if d is None else max(t, d['period_ps']*1e-12*msb.FO4(p)/c); ar = area+(0 if d is None else msb.um2(d)*65536*c/0.70*1.05e-6); B = 131.072/(tt*1e9)/ar*100
                        if out is None or B > out['B']: out = dict(a, B=B, A=131.072/(tt*1e9), area=ar, area_a=area, nil=nil, copies=c, dig=d)
    return out
HOT = dict(tdec_c06=104e-12, tdec_h=109e-12)                       # simulated at SS/125/0.63, 20 uV, 4400 and 800 fF (comparator7.py)
def corner(x, c, tdec=None, ratio=None):
    """hardware fixed at the typical sizing. ratio: measured digital period ratio, else the card's FO4."""
    card = c7.C7[c]; t = max(16*card['fo4_s']+30e-12, 8*((tdec or c7.TDEC[c])*1.2+8*card['fo4_s'])/x['nil'])
    if x['dig']: t = max(t, x['dig']['period_ps']*1e-12*(ratio or card['fo4_s']/c7.C7['TT/27/0.7']['fo4_s'])/x['copies'])
    return 131.072/(t*1e9), 131.072/(t*1e9)/x['area']*100
if __name__ == '__main__':
    if sys.argv[1] == 'cal':
        G = [1.2+0.1*i for i in range(12)]; jobs = [(nd, round(n, 2), s) for nd in (0, 1, 2) for n in G for s in (1.0, 1.25)]
        def go(j):
            nd, n, s = j; x = best(nd, n)
            if x is None: return j, None
            D, W, _ = msb.accuracy(x, f'c{nd}_{n}', 192, 4, [f'nscale={s}']); return j, (D, W, x['r'], x['f'], x['nil'])
        R = {}
        with ThreadPoolExecutor(5) as ex:
            for j, v in ex.map(go, jobs): R['%d|%s|%s' % j] = v; json.dump(R, open(FILE, 'w'), indent=0)
    R = json.load(open(FILE)); ns = sorted({float(k.split('|')[1]) for k in R})
    for nd in (0, 1, 2):
        ok = [n for n in ns if R[f'{nd}|{n}|1.0'] and R[f'{nd}|{n}|1.0'][0] <= 0.033 and R[f'{nd}|{n}|1.0'][1] >= 26.6]; st = [n for n in ok if R[f'{nd}|{n}|1.25'][0] <= 0.04 and R[f'{nd}|{n}|1.25'][1] >= 26.1]
        print('nd', nd, [(n, R[f'{nd}|{n}|1.0'][:2], R[f'{nd}|{n}|1.25'][:2]) for n in ns if R[f'{nd}|{n}|1.0'] and R[f'{nd}|{n}|1.0'][0] < 0.05])
        for lab, n in (('margin', max(ok, default=None)), ('+25 % noise', max(st, default=None))):
            if n is None: continue
            x = best(nd, n); row = {c: tuple(round(v) for v in corner(x, c)) for c in ('TT/27/0.7', 'SS/-40/0.63', 'FF/125/0.77')}; row['SS/125/0.63'] = tuple(round(v) for v in corner(x, 'SS/125/0.63', HOT['tdec_h' if nd else 'tdec_c06'], 1.44))
            print('  ', lab, 'n', n, 'r', x['r'], 'f', x['f'], 'n_il', x['nil'], 'area %.2f (analog %.2f)' % (x['area'], x['area_a']), 'copies', x['copies'], '(A, B) fixed hardware:', row)
