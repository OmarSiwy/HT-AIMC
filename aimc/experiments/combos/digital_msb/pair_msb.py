"""VARIANT of experiments/charge_cell/pair.py, written by mk_pair.py: nd = number of weight bits, from the top, summed exactly outside the array (the array holds |w| & (7 >> nd)); nd=0 is pair.py (6fe231e). Original docstring:
Orchestrator's independent check of the paired short lines (sota-wave R1/R2) and their combination with one pass per word. Own numpy tile (not wfloor.py, not floor.py): network in the loop, 6 bit, power-of-two range.
usage: pair.py PHASE1_DIR TAG SEG H PASSES(1|2) CMP_uV OSV_uV [k=v ...]   SEG rows per line, H lines per conversion (H = 1: line against a dummy line; H even: half of them on each converter input)
Noise: line kT/C (H lines, plus a dummy if H = 1), kT/C of the sampled converter nodes (2 nodes, C_h against the line), comparator (sigma_cmp, x sqrt(cores)), offset per conversion. Line: SEG(7 cu + cw) + cfix.
share=1 (default): c_h tracks the line while the rows switch, so signal and line kT/C both see cl+ch; line + sampling noise on a node is then kT/C_h exactly (asserted). nscale multiplies every white noise."""
import sys, math, numpy as np
sys.path.insert(0, sys.argv[1]); import net
from net import M
P = net.params(1); tr, va, V = net.data(); K = 1.380649e-23
seg, H, passes, cmp_, osv = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6])*1e-6, float(sys.argv[7])*1e-6
o = dict(cu=2.64225e-15, cw=2.93e-15, cfix=137e-15, ch=107e-15, vref=0.7406, T=398.15, scu=0.0296, scp=0.05, smp=1, cores=1, gerr=0.0, rep=0, nseq=96, draws=2, nl=0.0, bits=8, nd=0, stat=0, share=1, nscale=1.0); o.update({k: float(v) for k, v in (a.split('=') for a in sys.argv[8:])})
B = seg*H; nd = int(o['nd']); wm = 7 >> nd; cl = seg*(wm*o['cu']+o['cw'])+o['cfix']; FS = 31 if passes == 1 else 7; full = 32.0 if passes == 1 else 8.0
vu = o['vref']*o['cu']/(full*cl)*(cl/(cl+o['ch']) if o['share'] else 1.0)                                                 # V per product unit
s_line = math.sqrt(K*o['T']/(cl+o['ch'] if o['share'] else cl)); s_smp = math.sqrt(K*o['T']*cl/(o['ch']*(cl+o['ch'])))*o['smp']
if o['share'] and o['smp'] == 1: assert abs((s_line**2+s_smp**2)/(K*o['T']/o['ch'])-1) < 1e-9, 'equipartition: total noise on a sampled node must be kT/C_h'
nl = H if H > 1 else 2
sig = o['nscale']*math.sqrt(o['cores']*cmp_**2 + max(H, 2)*s_smp**2 + nl*s_line**2)                  # per conversion, V
def dig(c):
    g, a = np.sign(c), np.abs(c)
    return [(g*a, 1.0)] if passes == 1 else [(g*(a & 7), 1.0), (g*((a >> 3) & 3)*2, 4.0)]
def quant(X, W):
    rms = np.sqrt((X*X).mean(-1, keepdims=True))+1e-12; fs = np.minimum(np.abs(X).max(-1, keepdims=True), M.CLIP['int6']*rms)
    c = (np.rint(np.minimum(np.abs(X)/fs, 1)*31)*np.sign(X)).astype(int); Wq, wf = M.quant_w(W, 'int4'); return c, fs, np.clip(np.rint(Wq/wf*7), -7, 7).astype(int), wf
def run(toks, tgt, mode, yl, rng, mm, st):
    caps = {}
    def lin(name, X, W):
        sh = X.shape; c, fs, m, wf = quant(X.reshape(-1, sh[-1]), W); Kk, N = m.shape; nb = -(-Kk//B); ex = (c@m).astype(float)
        if mode == 'exact': Y = ex
        elif mode == 'cal': caps.setdefault(name, []).append((c, m, nb)); Y = ex
        else:
            if name not in mm: mm[name] = (rng.standard_normal((Kk, N)), rng.standard_normal((nb*H, N)), rng.standard_normal((nb, N)), rng.standard_normal((nb*H, N)))
            rnd, gpe, os_, ge = mm[name]; ma = np.sign(m)*(np.abs(m) & wm); w = ma + o['scu']*np.sign(ma)*np.sqrt(np.abs(ma))*rnd; Y = (c@(m-ma)).astype(float)
            for q, (d, sc) in enumerate(dig(c)):
                for b in range(nb):
                    acc = np.zeros((len(c), N)); R = 1
                    for h in range(H):
                        l = b*B + h*seg
                        if l >= Kk: continue
                        v = vu*(d[:, l:l+seg]@w[l:l+seg])*(1+o['scp']*o['cw']*seg/cl*gpe[b*H+h]+o['gerr']*ge[b*H+h])
                        if o['nl']: v = v*(1-(1 if h % 2 == 0 else -1)*o['nl']*v)
                        acc += v
                    if o['rep'] and Kk <= seg*(H//2) and H > 1: acc *= 2; R = 2        # copy of the rows in the idle lines, same noise
                    L = yl[(name, q, b)]
                    u = (acc + o_s*os_[b] + sig*rng.standard_normal(acc.shape))/(vu*R)/L
                    Y += sc*np.clip(np.floor(u+.5), -2**(int(o['bits'])-1), 2**(int(o['bits'])-1)-1)*L
            s = st.setdefault(name, [0., 0.]); s[0] += (ex**2).sum(); s[1] += ((Y-ex)**2).sum()
        return (Y*(fs/31)*(wf/7)).reshape(sh[:-1]+(N,))
    lg, _ = M.forward(P, toks, lin=lin); l, _ = M.loss_fn(lg, tgt); return float(l), caps
o_s = osv
if __name__ == '__main__':
    _, caps = run(M.batch(tr, 3, np.random.default_rng(77))[0], M.batch(tr, 3, np.random.default_rng(77))[1], 'cal', None, None, {}, {})
    yl = {}; ya = []
    for n, v in caps.items():
        c = np.concatenate([a[0] for a in v])[:128]; m, nb = v[0][1], v[0][2]; N = m.shape[1]
        for q, (d, sc) in enumerate(dig(c)):
            for b in range(nb):
                ma = np.sign(m)*(np.abs(m) & wm); y = (d[:, B*b:B*b+B]@ma[B*b:B*b+B]).astype(float); ya.append((y.std(), np.abs(y).max())); L = np.array([max(4*math.sqrt((y[:, j:j+4]**2).mean())/128, .05) for j in range(0, N, 4)])
                yl[(n, q, b)] = np.repeat(2.0**np.ceil(np.log2(L*2**(8-int(o['bits'])))), 4)[:N]
    if o['stat']:
        a_ = np.array(ya); mag = np.concatenate([np.abs(v[0][1]).ravel() for v in caps.values()]); xx = np.concatenate([np.abs(a[0]).ravel() for v in caps.values() for a in v]); print('analog partial sums of %d rows: rms mean %.1f max %.1f, worst |y| %.0f' % (B, a_[:, 0].mean(), a_[:, 0].max(), a_[:, 1].max())); print('|m| histogram', [round(float((mag == k).mean()), 3) for k in range(8)], 'mean |x code| %.1f rms %.1f' % (xx.mean(), math.sqrt((xx.astype(float)**2).mean()))); sys.exit()
    D, mn = [], []
    for k in range(int(o['draws'])):
        tk, tg = M.batch(va, int(o['nseq']), np.random.default_rng(11+k)); rng = np.random.default_rng(100+k); st = {}
        l, _ = run(tk, tg, 'tile', yl, rng, {}, st); D.append(l-run(tk, tg, 'exact', None, None, {}, {})[0]); mn.append(min(10*math.log10(a/b) for a, b in st.values()))
    print(f'{sys.argv[2]:26s} seg {seg} H {H} passes {passes} cmp {cmp_*1e6:.0f} uV cl {cl*1e15:.0f} fF vu {vu*1e6:.1f} uV/unit noise/conv {sig*1e6:.0f} uV = {sig/vu:.2f} units: D {np.mean(D):+.4f} worst layer {min(mn):.1f} dB', flush=True)
