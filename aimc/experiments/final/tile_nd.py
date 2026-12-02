"""Pair-of-64 tile with the simulated capacitor: every cell is its real charge q(u) (cv7.json, splined), each line solves its own charge balance, network in the loop. Same noise, offset, range rule and mismatch as pair_head.py (pair.py at 158b647; d6be34e with share=0).
Row step: base -> level for a positive product, level -> base for a negative one (so the cells use W once, as compare7 counts it). Unused units sit at the base level.
run(cfg) -> dict. cfg keys: dev, W, top (highest gate voltage), base ('hi'|'lo': |V| of the base level), cor (corner of the silicon), tab ('TT27'|'die'|'each': corner the 31 levels were made for), trim (0: converter gain of TT/27, 1: gain of this corner),
cu, cw, cfix, ch (F, at TT), Vtop (V), cmp (V), osv (V), phi (share of linear metal in the cell), hmet (share of metal in C_h), share, noise (0/1), scu, gerr, lerr (V rms, fixed error of a level), nseq, draws, T, linear (1: ideal capacitor)."""
import json, math, os, sys, numpy as np
from scipy.interpolate import CubicSpline
H_ = os.path.dirname(os.path.abspath(__file__)); EXP = os.path.join(H_, '..'); sys.path.insert(0, os.path.join(EXP, 'accuracy_floor')); import net
from net import M
CV = json.load(open(os.path.join(EXP, 'moscap', 'cv7.json'))); VS = np.array(CV['vs']); K = 1.380649e-23
CORN = [f'{c}/{T}' for c in ('TT', 'SS', 'FF') for T in (-40, 27, 125)]
P = net.params(1); tr, va, V = net.data()
BASE = dict(dev='pmos_slvt', W=0.25, top=0.70, base='hi', cor='TT/27', tab='TT27', trim=1, cw=4e-15, phi=0.0, hmet=0.0, share=1, noise=1, scu=0.008, gerr=0.003, lerr=0.0, scp=0.05, nseq=192, draws=4, T=398.15, linear=0, nscale=1.0, nd=0, sd=0)
def curve(dev, cor): return CubicSpline(VS, CV['data'][f'{dev}/{cor}']['C_fF_per_100fins'])
def tabref(o): return {'TT27': 'TT/27', 'die': o['cor'].split('/')[0]+'/27', 'each': o['cor']}[o['tab']]
def cell(o, cor):
    """normalised C(u) of one unit: mean over the window at TT/27 is 1; returns q, c, c', c''"""
    e = (o['W']-o['Vtop'])/2; hi, lo = o['top']-e, o['top']-e-o['Vtop']; f = curve(o['dev'], cor); m = curve(o['dev'], 'TT/27'); mean = m.integrate(lo, hi)/(hi-lo)
    if o['linear']: return (lambda u: u*1.0), (lambda u: u*0+1.0), (lambda u: u*0.0), (lambda u: u*0.0), hi, lo
    F, d1, d2, a = f.antiderivative(), f.derivative(), f.derivative(2), (1-o['phi'])/mean
    return (lambda u: a*F(u)+o['phi']*u), (lambda u: a*f(u)+o['phi']), (lambda u: a*d1(u)), (lambda u: a*d2(u)), hi, lo
def levels(o):
    q, _, _, _, hi, lo = cell(o, tabref(o)); b, t = (hi, lo) if o['base'] == 'hi' else (lo, hi); g = np.linspace(min(lo, hi), max(lo, hi), 20001); tgt = q(b)+(q(t)-q(b))*np.arange(32)/31
    u = np.interp(tgt, q(g), g)
    if o['lerr']: u[1:] += o['lerr']*np.random.default_rng(5).standard_normal(31)
    return u
def tables(o):
    """per code 0..31: step charge (signed, positive with the code), and C, C', C'' at the level, units of cu"""
    u = levels(o); q, c, d1, d2, hi, lo = cell(o, o['cor']); sg = -1.0 if o['base'] == 'hi' else 1.0; return u, sg, sg*(q(u)-q(u[0])), c(u), d1(u), d2(u)
def hold(o, cor):                                     # C_h is the same device at the line's common mode (C at top - e), plus a metal share that does not move with the corner
    if o['linear']: return o['ch']
    e = (o['W']-o['Vtop'])/2; return o['ch']*((1-o['hmet'])*float(curve(o['dev'], cor)(o['top']-e)/curve(o['dev'], 'TT/27')(o['top']-e))+o['hmet'])
class Tile:
    def __init__(s, o):
        s.o = o = {**BASE, **o}; s.u, s.sg, s.g, s.c, s.d1, s.d2 = tables(o); s.ch = hold(o, o['cor']); s.ext = (64*o['cw']+o['cfix']+o['share']*s.ch)/o['cu']; s.U = 7 >> int(o['nd']); s.clTT = 64*(s.U*o['cu']+o['cw'])+o['cfix']
        s.lin = s.g[31]/31; ctot = 64*s.U*s.c[0]+s.ext; s.vu = s.lin/ctot                # small-signal volts per product unit at zero code (31 x 7 scale: code d in 0..31)
        cl, ch, T = s.clTT, o['ch'], o['T']; s.sig = o['nscale']*math.sqrt(o['cmp']**2+(2*K*T/ch if o['share'] else 2*K*T*cl/(ch*(cl+ch))+2*K*T/cl))        # share: line plus sampling noise of a node is kT/C_h (pair.py at 158b647)
    def line(s, d, w):
        """line voltage (before noise) of one line: d (n, R) signed codes, w (R, N) effective units. Taylor to third order in v around the levels, solved by Newton."""
        a, sn = np.abs(d), np.sign(d).astype(float); aw = np.abs(w); R0 = s.ext; tot = aw.sum(0); sg = s.sg
        S0 = (sn*s.g[a])@w; mk = lambda t: ((t[a]+t[0])/2)@aw+(sn*(t[a]-t[0])/2)@w+(64*s.U-tot)*t[0]
        C1, C2, C3 = mk(s.c), mk(s.d1), mk(s.d2)
        # base 'hi': a positive code lowers |u|; line deviation x counted so that x > 0 for a positive sum, and u_cell falls by -sg x
        x = S0/(C1+R0)
        for _ in range(3):
            f = S0-(C1+R0)*x+sg*C2*x*x/2-C3*x**3/6; x = x-f/(-(C1+R0)+sg*C2*x-C3*x*x/2)
        return x
def exact_line(t, d, w):
    """same, by bisection on the true charge, for the self-check: one vector d (R,), one column w (R,)"""
    o = t.o; q, *_ = cell(o, o['cor']); a, s = np.abs(d), np.sign(d); pos = s*np.sign(w) > 0; uf = np.where(pos, t.u[a], t.u[0]); ui = np.where(pos, t.u[0], t.u[a]); aw = np.abs(w); idle = 448-aw.sum()
    F = lambda x: t.sg*((aw*(q(uf-t.sg*x)-q(ui))).sum()+idle*(q(t.u[0]-t.sg*x)-q(t.u[0])))-t.ext*x
    lo, hi = -0.2, 0.2
    for _ in range(60):
        m = (lo+hi)/2; lo, hi = (m, hi) if F(m) > 0 else (lo, m)
    return (lo+hi)/2
def quant(X, W):
    rms = np.sqrt((X*X).mean(-1, keepdims=True))+1e-12; fs = np.minimum(np.abs(X).max(-1, keepdims=True), M.CLIP['int6']*rms)
    c = (np.rint(np.minimum(np.abs(X)/fs, 1)*31)*np.sign(X)).astype(int); Wq, wf = M.quant_w(W, 'int4'); return c, fs, np.clip(np.rint(Wq/wf*7), -7, 7).astype(int), wf
def forward(t, toks, tgt, mode, yl, rng, mm, st, gain):
    caps, o = {}, t.o if t else None
    def lin(name, X, W):
        sh = X.shape; c, fs, m, wf = quant(X.reshape(-1, sh[-1]), W); Kk, N = m.shape; nb = -(-Kk//128); ex = (c@m).astype(float)
        if mode == 'exact': Y = ex
        elif mode == 'cal': caps.setdefault(name, []).append((c, m, nb)); Y = ex
        else:
            if name not in mm: mm[name] = (rng.standard_normal((Kk, N)), rng.standard_normal((nb*2, N)), rng.standard_normal((nb, N)), rng.standard_normal((nb*2, N)))
            rnd, gpe, os_, ge = mm[name]; ma = np.sign(m)*(np.abs(m) & (7 >> int(o['nd']))); w = ma+o['scu']*np.sign(ma)*np.sqrt(np.abs(ma))*rnd; Y = (c@(m-ma)).astype(float); ng = 1.0 if o['noise'] else 0.0
            for b in range(nb):
                acc = np.zeros((len(c), N))
                for h in range(2):
                    l = b*128+h*64
                    if l >= Kk: continue
                    sgn = 1 if h == 0 else -1; v = sgn*t.line(sgn*c[:, l:l+64], w[l:l+64])
                    acc += v*(1+ng*(o['scp']*o['cw']*64/t.clTT*gpe[b*2+h]+o['gerr']*ge[b*2+h]))
                L = yl[(name, 0, b)]; exb = (c[:, b*128:b*128+128]@ma[b*128:b*128+128]).astype(float); st['_r'] = st.get('_r', np.zeros(2))+np.array([(exb*acc).sum(), (exb*exb).sum()]); st['_v'] = max(st.get('_v', 0.0), float(np.abs(acc).max()/2))
                q = (acc+ng*(o['osv']*os_[b]+t.sig*rng.standard_normal(acc.shape)))/gain/L if gain else None
                Y += (np.clip(np.floor(q+.5), -128, 127)*L if ng else q*L) if gain else exb
            s = st.setdefault(name, [0., 0.]); s[0] += (ex**2).sum(); s[1] += ((Y-ex)**2).sum()
        return (Y*(fs/31)*(wf/7)).reshape(sh[:-1]+(N,))
    lg, _ = M.forward(P, toks, lin=lin); l, _ = M.loss_fn(lg, tgt); return float(l), caps
_YL = {}; ND = 0
def ranges():
    if _YL: return _YL
    _, caps = forward(None, *M.batch(tr, 3, np.random.default_rng(77)), 'cal', None, None, {}, {}, 1)
    for n, v in caps.items():
        c = np.concatenate([a[0] for a in v])[:128]; m, nb = v[0][1], v[0][2]; N = m.shape[1]
        for b in range(nb):
            y = (c[:, 128*b:128*b+128]@(np.sign(m)*(np.abs(m) & (7 >> ND)))[128*b:128*b+128]).astype(float); L = np.array([max(4*math.sqrt((y[:, j:j+4]**2).mean())/128, .05) for j in range(0, N, 4)]); _YL[(n, 0, b)] = np.repeat(2.0**np.ceil(np.log2(L)), 4)[:N]
    return _YL
def gain_of(o):
    t = Tile({**o, 'noise': 0, 'scu': 0.0}); st = {}; forward(t, *M.batch(tr, 3, np.random.default_rng(78)), 'tile', ranges(), np.random.default_rng(1), {}, st, 0); return st['_r'][0]/st['_r'][1]
_EX = {}
def run(o):
    global ND
    o = {**BASE, **o}
    if ND != int(o['nd']): ND = int(o['nd']); _YL.clear()
    g0 = gain_of({**o, 'cor': 'TT/27'}); gc = gain_of(o); t = Tile(o); D, mn, v = [], [], 0.0
    for k in range(int(o['draws'])):
        tk, tg = M.batch(va, int(o['nseq']), np.random.default_rng(11+k+1000*int(o['sd']))); rng = np.random.default_rng(100+k+1000*int(o['sd'])); st = {}; l, _ = forward(t, tk, tg, 'tile', ranges(), rng, {}, st, gc if o['trim'] else g0)
        ek = (k, o['nseq'], o['sd']); _EX[ek] = _EX.get(ek) or forward(None, tk, tg, 'exact', None, None, {}, {}, 1)[0]; D.append(l-_EX[ek]); v = max(v, st['_v']); mn.append(min(10*math.log10(x[0]/x[1]) for n, x in st.items() if n[0] != '_'))
    return dict(D=float(np.mean(D)), worst_dB=float(min(mn)), gain_dev=gc/g0-1, n_units7=t.sig/gc*7/31, sig_uV=t.sig*1e6, unit_uV=gc*1e6, vmax_mV=v*1e3)
def level_residual(o):
    """error left after the table, in codes: max deviation of the step charge from a straight line through 0 and full scale, and the slope on the line excursion (1/V, d ln C/dv at the levels)"""
    o = {**BASE, **o}; u, sg, g, c, d1, d2 = tables(o); f = g/g[31]*31-np.arange(32); return dict(max_code_err=float(np.abs(f).max()), rms_code_err=float(f.std()), slope_hi=float(d1[0]/c[0]), slope_lo=float(d1[31]/c[31]), C_ratio_lo_hi=float(c[31]/c[0]), gain=float(g[31]))
if __name__ == '__main__':                            # self-check: Taylor against bisection; linear, unloaded tile against pair.py on c06
    B = dict(cu=18.421e-15, cfix=0.54312e-12, ch=1.81039e-12, Vtop=0.188447*31/32, cmp=51.016e-6, osv=13.97e-6)
    rng = np.random.default_rng(0)
    for kw in (dict(W=.25), dict(W=.40, Vtop=.29, dev='nmos_slvt', base='lo'), dict(W=.40, Vtop=.29, cor='FF/125')):
        t = Tile({**BASE, **B, **kw}); d = np.clip(np.rint(rng.standard_normal(64)*12), -31, 31).astype(int); w = np.rint(np.clip(rng.standard_normal(64)*3, -7, 7)); w = np.where(rng.random(64) < .75, np.abs(w)*np.where(d < 0, -1, 1), w)  # a strongly correlated column: a large excursion
        a, b = float(t.line(d[None, :], w[:, None])[0, 0]), exact_line(t, d, w); print('Taylor %.4f mV, bisection %.4f mV' % (a*1e3, b*1e3)); assert abs(a-b) < 2e-4*abs(b)+2e-6, (a, b)
    B.update(cu=1.84e-14, cfix=5.43e-13, ch=1.81e-12, Vtop=.188*31/32, cmp=51e-6, osv=14e-6)
    for sh, D0, w0 in ((0, 0.0306, 28.4), (1, 0.0408, 27.1)):
        r = run({**B, 'linear': 1, 'share': sh}); print('linear, share', sh, '(pair.py: %.4f, %.1f):' % (D0, w0), r); assert abs(r['D']-D0) < .004 and abs(r['worst_dB']-w0) < .4
