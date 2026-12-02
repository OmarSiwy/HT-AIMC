"""c06 with the top `nd` weight bits digital: sizing by compare7's rule (copied formulas, u = 7 >> nd units per cell) plus the digital half (dig.py option table). Network accuracy by pair_msb.py.
usage: msb.py cal CFG N1,N2,...   (CFG = nd:bits:seg:H; runs pair_msb at NSEQ/DRAWS of the environment, default 192/4)      msb.py table  (final table, needs cal_*.json)
Cost rules as compare7 except: cell units 7 -> u, output range y = 8 x MEAS[nd] (measured |y|max ratio), 8 -> b converter decisions; digital area = um2/row x 65536 x copies / 0.70 util x 1.05; issue interval = max(row phase, b t_bit / n_il, T_dig / copies). compare7's BASE and SWEEP and TDEC are used as they are."""
import importlib.util, json, math, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); EXP = os.path.join(HERE, '..', '..'); sys.path.insert(0, os.path.join(EXP, 'asap7')); sys.argv0 = sys.argv[0]
import compare7 as c7
EBC = 1.44e-10      # J per MVM, row broadcast wires of x and ~x: 256 rows x 12 nets x 0.5 toggles x (256 cells x 0.75 fF gate+wire) x 0.49 V^2, shared by the digital copies [derived, activity assumed]
MEAS = {0: 1.0, 1: 904/2026, 2: 363/2026}; K, T = c7.K, c7.T
FO4 = lambda p: c7.C7[p['corner']]['fo4_s']/c7.C7['TT/27/0.7']['fo4_s']
OPT_FILE = os.environ.get('OPTS', os.path.join(HERE, 'opts.json')); OPTS = None
def opts():
    global OPTS
    if OPTS is None: OPTS = [o for o in json.load(open(OPT_FILE))]
    return OPTS
def merge(o): return (256//o['N']-1)*17/256.0      # bit-adders per row to add the 256/N partial sums of a column (17 bits each)
def um2(o): return o['um2_per_row']+merge(o)*(0.20412+3*0.2916)      # one FA and three flops per bit
def jrow(o): return o['J_per_row']+merge(o)*(0.865*1.5+3*1.6*1.35)*1e-15
def analog(seg, H, p, r, nil, f, n, nd, bits):
    u = 7 >> nd; y = 8.0*MEAS[nd]; B = seg*H; card = c7.C7[p['corner']]; eta = 1-r
    Vt = p['W']/(1+256*y*eta/(7*u*seg*math.sqrt(H))); vu = Vt*eta/(7*u*seg); nv = n*vu
    skt, scm = math.sqrt(f)*nv, math.sqrt(1-f)*nv; nodes = lines = max(H, 2)
    Ch = K*T*(nodes*(1-r)+lines*r)/skt**2; Cl = Ch/r; Ci = c7.cint(scm, p); cu_ = (Cl*(1-p['cfix_frac'])-seg*p['cw'])/(u*seg)
    if cu_ < 0.3e-15: return None
    tb = c7.TDEC[p['corner']]*1.2+8*card['fo4_s']; trow = 16*card['fo4_s']+30e-12; blocks = 256/B; conv = blocks*256*nil; nline = blocks*256*H
    cap = (nline*Cl+conv*(nodes*Ch+2*Ci))*1e15/p['dens']; logic = 65536*48*p['tt']+conv*900*p['tt']+256*264*p['tt']*(256/seg)
    rfin = 1/(1/card['ronn']+1/card['ronp']); dac = 62*(65536*u*cu_)*4.9*rfin/(0.5*trow)*0.00146*1.3; cmpa = conv*9*c7.FIN_PER_FF*Ci*1e15*0.00146*1.3
    area_a = p['ov']*(p['refs']*cap+logic+dac+cmpa)/1e6; tconv = max(trow, bits*tb/nil)
    e_cell = 65536*0.5*(u/2)*cu_*0.3*Vt*0.7*p['bus']; e_conv = blocks*256*(bits-(bits-p['nfine'])*(1-1/p['coarse']))*2*Ci*0.7*p['dv']; e_log = blocks*256*bits*40e-15
    return dict(area_a=area_a, caps=p['refs']*cap/1e6, dac=dac/1e6, logic=logic/1e6, cmpa=cmpa/1e6, tconv=tconv, e_a=e_cell+e_conv+e_log, e_cell=e_cell, e_conv=e_conv, Cl=Cl, Ch=Ch, Ci=Ci, cu=cu_, Vt=Vt, unit=vu, nv=nv, scm=scm, seg=seg, H=H, B=B, r=r, nil=nil, f=f, n=n, nd=nd, bits=bits)
def combine(an, dig, copies, p):
    """dig = option row (TT, fF wire in it), nd = 0 -> dig None"""
    t = an['tconv']; ad = 0.0; ed = 0.0; per = 0.0
    if dig is not None: per = dig['period_ps']*1e-12*FO4(p); t = max(t, per/copies); ad = um2(dig)*65536*copies/0.70*1.05*1e-6; ed = jrow(dig)*65536
    A = 131.072/(t*1e9); area = an['area_a']+ad; ed += EBC if dig is not None else 0.0; e = an['e_a']+ed; tw = 131.072/(e*1e9)
    return {**an, 'area_d': ad, 'area': area, 'A': A, 'B100': A/area*100, 'tops_w': tw, 'copies': copies, 'dig': dig, 't_iss': t, 'e_d': ed, 'W_mm2': A/tw/area, 'B100_heat': min(A/area, tw*p['heat'])*100}
def best(nd, bits, seg, H, p, n, fl='RVT', wire='geo', N=None, key='B100'):
    ds = [None] if nd == 0 else [o for o in opts() if o['flavour'] == fl and o['wire_fF'] == wire and (N is None or o['N'] == N) and o['nbits'] == nd]; out = None
    for r in (0.05, 0.1, 0.15, 0.2, 0.3, 0.4):
        for nil in (1, 2, 4, 8):
            for f in (0.3, 0.5, 0.7):
                a = analog(seg, H, p, r, nil, f, n, nd, bits)
                if a is None: continue
                for d in ds:
                    for c in ([0] if d is None else range(1, 9)):
                        x = combine(a, d, c, p)
                        if out is None or x[key] > out[key]: out = x
    return out
def digital_only(nd, p, fl='RVT', wire='geo', N=None):
    """all three weight bits digital, same generator and area rule: nothing analog (nd = 3)."""
    out = None
    for d in [o for o in opts() if o['flavour'] == fl and o['wire_fF'] == wire and (N is None or o['N'] == N) and o['nbits'] == 3]:
        for c in range(1, 9):
            per = d['period_ps']*1e-12*FO4(p)/c; a = (um2(d)+24*p['tt'])*65536*c/0.70*1.05*1e-6; A = 131.072/(per*1e9); e = jrow(d)*65536+EBC; tw = 131.072/(e*1e9)
            x = dict(A=A, area=a, B100=A/a*100, tops_w=tw, copies=c, dig=d, period_ps=per*1e12)
            if out is None or x['B100'] > out['B100']: out = x
    return out
def accuracy(d, tag, nseq, draws, extra=()):
    cl = d['Cl']; cfix = c7.BASE['cfix_frac']*cl; cu = d['cu']; a = [sys.executable, os.path.join(HERE, 'pair_msb.py'), os.path.join(EXP, 'accuracy_floor'), tag, str(d['seg']), str(d['H']), '1', str(d['scm']*1e6), str(0.3*d['unit']*1e6), f'cu={cu}', f'cw={c7.BASE["cw"]}', f'cfix={cfix}', f'ch={d["Ch"]}', f'vref={d["Vt"]*(32/31)}', 'scu=0.008', 'nl=0.36', 'gerr=0.003', f'nd={d["nd"]}', f'bits={d["bits"]}', f'nseq={nseq}', f'draws={draws}', *extra]
    o = subprocess.run(a, capture_output=True, text=True, env={**os.environ, 'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1', 'PYTHONDONTWRITEBYTECODE': '1'}); m = re.search(r'D ([+-][\d.]+) worst layer ([\d.]+)', o.stdout); return (float(m.group(1)), float(m.group(2)), o.stdout.strip()) if m else (None, None, o.stdout+o.stderr)
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'cal':
    from concurrent.futures import ThreadPoolExecutor
    nd, bits, seg, H = (int(x) for x in sys.argv[2].split(':')); grid = [float(x) for x in sys.argv[3].split(',')]; ns, dr = os.environ.get('NSEQ', '192'), os.environ.get('DRAWS', '4')
    def one(n):
        d = best(nd, bits, seg, H, c7.BASE, n); a = accuracy(d, f'nd{nd}b{bits}_{seg}x{H}_n{n}', ns, dr) if d else (None, None, 'infeasible'); return n, d, a
    with ThreadPoolExecutor(4) as ex:
        res = [(n, (dict(cu_fF=d['cu']*1e15, Cl_fF=d['Cl']*1e15, Ch_fF=d['Ch']*1e15, Ci_fF=d['Ci']*1e15, Vt_mV=d['Vt']*1e3, unit_uV=d['unit']*1e6, scm_uV=d['scm']*1e6, r=d['r'], nil=d['nil'], f=d['f'], tconv=d['tconv'], area_a=d['area_a']) if d else None), a) for n, d, a in ex.map(one, grid)]
    for n, d, a in res: print(n, a[0], a[1], '' if d is None else {k: round(v, 3) if isinstance(v, float) else v for k, v in d.items()}, flush=True)
    json.dump(res, open(os.path.join(os.environ.get('SCR', HERE), f'cal_nd{nd}b{bits}s{seg}x{H}.json'), 'w'))
CFG = [('c06 (nd 0, n 1.6, lead baseline)', 0, 8, 64, 2, 1.6), ('nd1 b8 n1.7 (common margin)', 1, 8, 64, 2, 1.7), ('nd1 b8 n1.5 (passes +25 % noise)', 1, 8, 64, 2, 1.5), ('nd1 b7 n1.5', 1, 7, 64, 2, 1.5), ('nd2 b8 n1.1', 2, 8, 64, 2, 1.1)]
def table(fl='RVT', cfg=CFG, wire='geo', extra_sweep=False):
    C = ('TT/27/0.7', 'SS/-40/0.63', 'FF/125/0.77'); out = {}
    for tag, nd, bits, seg, H, n in cfg:
        row = {}
        for c in C:
            p = {**c7.BASE, 'corner': c}; x = best(nd, bits, seg, H, p, n, fl, wire); row[c] = dict(B=round(x['B100']), A=round(x['A']), area=round(x['area'], 3), area_d=round(x['area_d'], 3), caps=round(x['caps']*1.15, 3), tw=round(x['tops_w'], 1), Wmm2=round(x['W_mm2'], 1), r=x['r'], nil=x['nil'], copies=x['copies'], heat=round(x['B100_heat']), dig=x['dig'] and (x['dig']['lv'], x['dig']['seg'], round(x['dig']['period_ps'])))
        row['sweep'] = {k: round(best(nd, bits, seg, H, {**c7.BASE, **kw}, n, fl, wire)['B100']) for k, kw in c7.SWEEP}
        out[tag] = row
    dg = {c: (lambda x: dict(B=round(x['B100']), A=round(x['A']), area=round(x['area'], 3), tw=round(x['tops_w'], 1), copies=x['copies'], per=round(x['period_ps'])))(digital_only(3, {**c7.BASE, 'corner': c}, fl, wire)) for c in C}
    return out, dg
