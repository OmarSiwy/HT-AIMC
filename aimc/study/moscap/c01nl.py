# independent numpy model of c01 (line charge sharing, kT/C on line and dummy, comparator noise, per-column offset, 8-bit range pow2), network in the loop.
# modes: 2pass (c01 as is), 1pass (5-bit magnitude row DAC), sumH (H segments of 64 rows summed by unity-gain stages before one conversion)
import sys, math, json, numpy as np
sys.path.insert(0, sys.argv[1]); import net
from net import M
P = net.params(1); tr, va, V = net.data(); K = 1.380649e-23
def make(p):
    cl = 64*(7*p['cu']+p['ctp']); vu3 = p['vref']*p['cu']/(8*cl)
    return cl, vu3
class C01:
    def __init__(s, p, mode, seed, bits=8):
        s.p, s.mode, s.rng, s.bits = p, mode, np.random.default_rng(seed), bits; s.st = {}
        s.cl, s.vu3 = make(p); s.vu5 = p['vref']*p['cu']/(32*s.cl)
        s.kt = math.sqrt(K*p['T']/s.cl); s.yl = {}; s.S = {}
    def dac(s, d, b):
        p = s.p
        if not (p.get('lev') or p.get('set')): return d
        n = 31 if s.mode != '2pass' else 7
        if not hasattr(s, '_lv'): s._lv = {}
        if b not in s._lv: s._lv[b] = np.concatenate([[0.], np.random.default_rng(900+b).normal(0, p['lev'], n)]) if p.get('lev') else np.zeros(n+1)
        a = np.abs(d); e = s._lv[b][np.minimum(a, n)]*n                      # level error in LSB of the DAC, sigma = lev of full scale
        e = e - a*p.get('set', 0)*(1-a/n)                                    # incomplete settling: larger codes settle less (fraction of their value)
        return np.sign(d)*(a + e)
    def dig(s, c):
        g, a = np.sign(c), np.abs(c)
        return ([(g*a, 1.0, 1)] if s.mode != '2pass' else [(g*(a & 7), 1.0, 1), (g*((a >> 3) & 3)*2, 8/2, 1)])
    def run(s, name, X, W, cal, m_=None):
        sh = X.shape; X = X.reshape(-1, sh[-1])
        rms = np.sqrt((X*X).mean(-1, keepdims=True))+1e-12; fs = np.minimum(np.abs(X).max(-1, keepdims=True), M.CLIP['int6']*rms)
        c = (np.rint(np.minimum(np.abs(X)/fs, 1)*31)*np.sign(X)).astype(int)
        Wq, wf = M.quant_w(W, 'int4'); m = np.clip(np.rint(Wq/wf*7), -7, 7).astype(int); Kk, N = m.shape
        nb = -(-Kk//64); ex = (c@m).astype(float)
        if cal: s.S.setdefault(name, []).append((c, m, nb)); Y = ex
        else:
            if name not in s.st:
                st = [(s.rng.standard_normal((Kk, N)), s.rng.normal(size=(nb, 1, N)), s.rng.normal(size=(nb, 1, N))) for _ in range(1)]
                s.st[name] = st[0]
            rnd, gpe, os_ = s.st[name]; p = s.p; s.gst = s.rng2(name, 'g', nb, N); s.sst = s.rng2(name, 's', nb, N)
            Y = np.zeros((len(c), N)); H = s.mode if isinstance(s.mode, int) else 1
            vu = s.vu5 if s.mode == '1pass' or isinstance(s.mode, int) else s.vu3
            for q, (d, sc, _) in enumerate(s.dig(c)):
                for b0 in range(0, nb, H):
                    segs = []
                    for b in range(b0, min(b0+H, nb)):
                        dm = s.dac(d[:, 64*b:64*b+64], b)
                        mm = m[64*b:64*b+64]; w = mm + p['scu']*np.sign(mm)*np.sqrt(np.abs(mm))*rnd[64*b:64*b+64]
                        v = vu*(dm@w)*(1+p['scp']*gpe[b]*p['ctp']/(7*p['cu']+p['ctp'])*0+0) + vu*(dm@w)*(p['scp']*p['ctp']/(7*p['cu']+p['ctp'])*gpe[b])
                        v = v + s.kt*(s.rng.standard_normal(v.shape)+0) + s.kt*s.rng.standard_normal(v.shape)
                        segs.append(v)
                    v = sum(x*(1+p.get('gerr',0)*s.gst[b0+i]) + p.get('soff',0)*s.sst[b0+i] for i, x in enumerate(segs)); v = v*(1-p.get('a1',0)*v)
                    if H > 1: v = v + (2*len(segs)-2)**0.5*s.rng.standard_normal(v.shape)*p.get('ktc_stage', 0)
                    yl = s.yl[(name, q, b0)]
                    u = (v + p['osv']*os_[b0] + p['cmp']*s.rng.standard_normal(v.shape))/(vu*yl)
                    lo, hi = -2**(s.bits-1), 2**(s.bits-1)-1
                    Y += sc*np.clip(np.floor(u+.5), lo, hi)*yl
            ss = s.snr.setdefault(name, [0., 0.]); ss[0] += (ex**2).sum(); ss[1] += ((Y-ex)**2).sum()
        return (Y*(fs/31)*(wf/7)).reshape(sh[:-1]+(N,))
    def rng2(s, name, k, nb, N):
        if not hasattr(s, '_r'): s._r = {}
        if (name, k) not in s._r: s._r[(name, k)] = np.random.default_rng(len(s._r)+5).normal(size=(nb, 1, N))
        return s._r[(name, k)]
    def calib(s):
        ct, _ = M.batch(tr, 3, np.random.default_rng(77))
        M.forward(P, ct, lin=lambda n, X, W: s.run(n, X, W, True))
        for n, v in s.S.items():
            c = np.concatenate([a[0] for a in v])[:128]; m, nb = v[0][1], v[0][2]; N = m.shape[1]; H = s.mode if isinstance(s.mode, int) else 1
            for q, (d, sc, _) in enumerate(s.dig(c)):
                for b0 in range(0, nb, H):
                    y = sum((d[:, 64*b:64*b+64]@m[64*b:64*b+64]) for b in range(b0, min(b0+H, nb))).astype(float)
                    L = np.array([max(4*math.sqrt((y[:, j:j+4]**2).mean())/128, .05) for j in range(0, N, 4)])
                    s.yl[(n, q, b0)] = np.repeat(2.0**np.ceil(np.log2(L*2**(8-s.bits))), 4)[:N]
    def ev(s, toks, tgt):
        s.snr = {}; lg, _ = M.forward(P, toks, lin=lambda n, X, W: s.run(n, X, W, False)); l, _ = M.loss_fn(lg, tgt); return float(l)
def exact(toks, tgt):
    def lin(name, X, W):
        sh = X.shape; X = X.reshape(-1, sh[-1]); rms = np.sqrt((X*X).mean(-1, keepdims=True))+1e-12; fs = np.minimum(np.abs(X).max(-1, keepdims=True), M.CLIP['int6']*rms)
        c = (np.rint(np.minimum(np.abs(X)/fs, 1)*31)*np.sign(X)).astype(int); Wq, wf = M.quant_w(W, 'int4'); m = np.clip(np.rint(Wq/wf*7), -7, 7).astype(int)
        return ((c@m)*(fs/31)*(wf/7)).reshape(sh[:-1]+(m.shape[1],))
    lg, _ = M.forward(P, toks, lin=lin); l, _ = M.loss_fn(lg, tgt); return float(l)
if __name__ == '__main__':
    tag, mode, cmp_, osv, bits = sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6])
    mode = int(mode) if mode.isdigit() else mode
    x = dict(a.split('=') for a in sys.argv[7:])
    base = dict(cu=2.64225e-15, ctp=5.3975e-15, scu=0.0296, scp=0.05, vref=0.7406, T=398.15, cmp=cmp_, osv=osv, ktc_stage=math.sqrt(K*398.15/float(x.get('ch','1e-12'))), **{k: float(v) for k, v in x.items() if k != 'ch'})
    D, mn = [], []
    for k in range(2):
        tk, tg = M.batch(va, 96, np.random.default_rng(11+k)); t = C01(base, mode, 100+k, bits); t.calib()
        D.append(t.ev(tk, tg)-exact(tk, tg)); mn.append(min(10*math.log10(a/b) for a, b in t.snr.values()))
    print(f'{tag:28s} {str(x):40s} mode {mode} bits {bits} cmp {cmp_*1e6:.0f} uV osv {osv*1e6:.0f} uV: D {np.mean(D):+.4f}  worst layer {min(mn):.1f} dB', flush=True)
