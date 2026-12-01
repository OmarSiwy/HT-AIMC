"""The common accuracy floor: one definition, the same code for every view. Definition and thresholds: floor.md.

  python3 floor.py eval VIEW [--bits 4,6,8] [--params k=v,k=v] [--enc auto|off|split] [--tseed 1] [--seeds 1,2] [--nseq 48] [--nr N] [--ideal] [--json F]

  from floor import measure
  measure('a05_cap_sram', params={'t_bit': 300e-12})['bits'][6]['best'] -> {pass, d_loss, snr_*, clip, t_iss, t_vec, tops, e_vec, ...}
"""
import argparse, json, math, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
import net
from net import M
import engine

NC = 4
E_SA = 5e-15                       # J per shift-add per output column: the views' own constant (e_sa of a02, a05, c01); ASSUMED
NBIN = {}                          # unused

# native word of each family: A (unsigned 4-bit pins), Q (3-bit sign-magnitude pins), L (log codes)
# parameters expressed in output LSB (= YLSB product units): an absolute noise or offset, so a finer range may not make it smaller.
# c01, c03, c04: noise in volts, fixed in absolute terms by the view; a02 a04 a05 a06 a09 a07: ADC LSB = one product unit.
LSB_PARAMS = {
 'a01_xbar_tia': ['sigma_os', 'sigma_adc'], 'a03_xbar_cco': ['sigma_os', 'sigma_cco'], 'a08_pwm_time': ['sigma_os', 'sigma_tdc'],
 'n01_ascpa': ['sigma_os', 'sigma_adc'], 'n02_pingpong': ['sigma_os', 'sigma_adc', 'sigma_sh'], 'n03_tdac': ['sigma_tdc'],
 'n05_os_accum': ['sigma_os', 'sigma_adc'], 'n06_abft': ['sigma_os', 'sigma_adc', 'sigma_fast', 'thr_abft'],
 'n07_cap_bp_pipe': ['sigma_os', 'sigma_adc']}
YLSB_SHIP = lambda nr: 4.0 * math.sqrt(nr / 16.0)

def range_params(view, ylsb, nr, base, dflt):
    """Parameter overrides that go with an output range of YLSB = ylsb product units on this view (the 'never free' rule)."""
    p = dict(base)
    if view == 'c04_lora_border':                          # base and border LSB follow the range like c01's lsb_seg
        p['lsb_b'] = ylsb
        p['lsb_h'] = ylsb * 0.29 / 0.625
    r = max(1.0, YLSB_SHIP(nr) / ylsb)
    for k in LSB_PARAMS.get(view, []):
        v = base[k] if k in base else dflt[k]
        p[k] = v * r
    return p

def family(view):
    return 'Q' if view in engine.FORMAT_Q else 'L' if view in engine.FORMAT_L else 'A'

MAP_V = int(os.environ.get('FLOOR_MAP', '2'))      # 1: floor.md version 1 (digits as they come); 2: version 2 (digits scaled to fill the pins)

def _raw(b, fam, enc, x):
    """[(digit array per pass)], weight of each pass, offset that 'off' removes. Digits are in the pin's own code range (A: 0..15, Q: -7..7)."""
    L = b - 1
    if fam == 'Q':                                       # sign-magnitude, 3 magnitude bits per pass
        mag, sgn = np.abs(x), np.sign(x)
        n = math.ceil(L / 3)
        return [sgn * ((mag >> (3 * s)) & 7) for s in range(n)], [8 ** s for s in range(n)], 0
    if enc == 'off':                                     # offset-binary: x + off in [0, 2 off]
        off = 2 ** L - 1
        xp = x + off
        n = math.ceil((L + 1) / 4)
        return [(xp >> (4 * s)) & 15 for s in range(n)], [16 ** s for s in range(n)], off
    n = math.ceil(L / 4)
    out, sc = [], []
    for sign in (1, -1):
        v = np.maximum(sign * x, 0)
        for s in range(n):
            out.append((v >> (4 * s)) & 15)
            sc.append(sign * 16 ** s)
    return out, sc, 0

def digits(x, b, fam, enc):
    """Activation codes x (|x| <= 2^(b-1)-1) -> (pins per pass, weight of each pass, offset). pins: A codes 0..15; Q codes 8 + signed digit 0..15.
    Version 2: each pass's digit is multiplied by the largest integer that keeps it inside the pin range (a free drive level), and the
    pass weight is divided by it, so the recombined product is unchanged and no digit uses a fraction of the range."""
    d, sc, off = _raw(b, fam, enc, x)
    full = 15 if fam == 'A' else 7
    xs = np.arange(-(2 ** (b - 1) - 1), 2 ** (b - 1))    # every code, to find each pass's largest digit (data-independent)
    rd, _, _ = _raw(b, fam, enc, xs)
    k = [full // max(1, int(np.abs(v).max())) if MAP_V == 2 else 1 for v in rd]
    if fam == 'Q':
        return [8 + v * ki for v, ki in zip(d, k)], [s / ki for s, ki in zip(sc, k)], off
    return [v * ki for v, ki in zip(d, k)], [s / ki for s, ki in zip(sc, k)], off

def n_pass(b, fam, enc):
    return len(digits(np.zeros(1, dtype=int), b, fam, enc)[0])

# ------------------------------------------------------------------------------- network layer -> tiles
class Layer:
    """All tile instances of one weight matrix: integer mantissas m (K, N), per-column scale."""
    def __init__(self, name, idx, W, view, cfg, params, base):
        self.name, self.view, self.cfg = name, view, cfg
        K, N = W.shape
        self.K, self.N = K, N
        Wq, wfs = M.quant_w(W, 'int4')                    # full scale per column, clip search (ml_model)
        self.m = np.rint(Wq / wfs[None, :] * 7).astype(np.int64)
        self.m = np.clip(self.m, -7, 7)
        self.wfs = wfs
        self.cfg, self.params, self.base, self.idx = cfg, params, base, idx
        self.tiles = None
        self.stat = np.zeros(4)                           # t_iss sum, e_op sum, t_lat, max t_iss (over runs)
        self.ops = 0

    def calibrate(self, xc):
        """Build the tiles and the per-pass ranges from the exact partial sums of the calibration codes xc (V, K)."""
        NR = self.cfg['NR']
        pins, scale, off = digits(xc, self.cfg['b'], self.cfg['fam'], self.cfg['enc'])
        self.scale, self.off, self.np = scale, off, len(pins)
        self.wsum = self.m.sum(0)
        self.nb = math.ceil(self.K / NR)
        self.nc = math.ceil(self.N / NC)
        pad = self.nb * NR - self.K
        fixed = self.cfg['ylsb_fixed']
        self.tiles = []
        Vcal = min(len(xc), self.cfg['ncal'])
        for p in range(self.np):
            P = pins[p][:Vcal]
            if pad:
                P = np.pad(P, ((0, 0), (0, pad)), constant_values=8 if self.cfg['fam'] == 'Q' else 0)
            x = P.reshape(Vcal, self.nb, NR)
            mr = np.pad(self.m, ((0, pad), (0, 0))).reshape(self.nb, NR, self.N)
            ylsb = np.zeros((self.nb, self.nc))
            if fixed is None:
                if self.cfg['fam'] == 'Q':
                    xv = x - 8
                else:
                    xv = x
                y = np.einsum('vbi,bin->vbn', xv, mr)             # exact partial sums per block and column (V, nb, N)
                for b in range(self.nb):
                    for c in range(self.nc):
                        yy = y[:, b, c * NC:(c + 1) * NC]
                        ylsb[b, c] = max(4 * math.sqrt(np.mean(yy.astype(float) ** 2)) / 128, 0.05)
            else:
                ylsb[:] = fixed
            self.tiles.append(ylsb)

    def apply(self, xc):
        """xc (V, K) activation codes -> (exact, yhat) product sums (V, N) in product units."""
        NR = self.cfg['NR']
        V = len(xc)
        exact = (xc @ self.m).astype(np.float64)
        pins, scale, off = digits(xc, self.cfg['b'], self.cfg['fam'], self.cfg['enc'])
        pad = self.nb * NR - self.K
        yhat = np.zeros((V, self.N))
        vclip = 0
        tile = self.cfg['tile']
        pin_pad = 8 if self.cfg['fam'] == 'Q' else 0
        for p in range(self.np):
            P = pins[p]
            if pad:
                P = np.pad(P, ((0, 0), (0, pad)), constant_values=pin_pad)
            X = P.reshape(V, self.nb, NR)
            ylsb = self.tiles[p]
            for b in range(self.nb):
                for c in range(self.nc):
                    cols = min(NC, self.N - c * NC)
                    w = np.zeros((NR, NC), dtype=np.int32)
                    w[:, :cols] = np.pad(self.m, ((0, pad), (0, 0)))[b * NR:(b + 1) * NR, c * NC:c * NC + cols]
                    seed = (self.base + 100003 * self.idx + 7919 * (b * 4096 + c)) % (2 ** 30) + 1
                    lib = tile
                    lib.pass_idx = p
                    yl = float(ylsb[b, c])
                    # same tile instance (same static mismatch) in every pass; the dynamic noise stream is the pass's own
                    lib.reset(seed, ylsb=yl, w=w.ravel(), params=range_params(self.view, yl, NR, self.params, self.cfg['dflt']),
                              vdd=self.cfg.get('vdd', engine.VDD), temp=self.cfg.get('temp', 300.15))
                    lib.reseed((seed * 2654435761 + 1013 * p + 77) % (2 ** 31 - 1))
                    code = lib.run(X[:, b, :])
                    vclip += int(((code <= -128) | (code >= 127))[:, :cols].sum())
                    yhat[:, c * NC:c * NC + cols] += scale[p] * code[:, :cols] * ylsb[b, c]
                    self.stat[0] += lib.stat[0]
                    self.stat[1] += lib.stat[1]
                    self.stat[2] = lib.stat[2]
                    self.stat[3] = max(self.stat[3], lib.stat[3])
                    self.ops += V
        self.stat[1] *= 1.0
        yhat -= off * self.wsum[None, :]
        return exact, yhat, vclip, V * self.nb * self.N * self.np

class Net:
    """Trained network with quantised weights/activations; matmul backends: exact integer, tile view."""
    def __init__(self, seed):
        self.P = net.params(seed)
        self.tr, self.va, self.V = net.data()

    def tokens(self, nseq, rng_seed=5):
        rng = np.random.default_rng(rng_seed)
        return M.batch(self.va, nseq, rng)

def quant_x(X, b):
    rms = np.sqrt((X * X).mean(-1, keepdims=True)) + 1e-12
    fs = np.minimum(np.abs(X).max(-1, keepdims=True), M.CLIP[f'int{b}'] * rms)
    n = 2 ** (b - 1) - 1
    codes = np.rint(np.minimum(np.abs(X) / fs, 1.0) * n).astype(np.int64) * np.sign(X).astype(np.int64)
    return codes, fs, n

def evaluate(net_, view, params, b, enc, nr, nseq, tseed, layers=None, ncal=128, batch=64, backend='tile', ideal=False, tile_obj=None, temp=300.15):
    """Network loss with every weight matmul computed by `view` (backend='tile') or exactly (backend='exact', same codes).
    Returns dict(loss, snr per layer, clip, cost)."""
    toks, tgt = net_.tokens(nseq)
    P = net_.P
    fam = family(view)
    cfg = dict(view=view, b=b, fam=fam, enc=enc, NR=nr, ncal=ncal, temp=temp,
               ylsb_fixed=(4.0 if view in ('n04_hybrid_msb', 'n08_casp') else None))
    tiles = {}
    tile = None
    stats_layers = {}
    if backend == 'tile' and fam != 'L':
        tile = tile_obj or engine.Tile(view, shimmed=True, nr=nr, nc=NC, ideal=ideal)
    cfg['tile'] = tile
    cfg['dflt'] = getattr(tile, 'dflt', None)
    if tile is not None and cfg['dflt'] is None and hasattr(tile, 'typ_defaults'):
        cfg['dflt'] = tile.dflt = tile.typ_defaults()
    base = 10_000_019 * tseed
    names = [k for k in P if k not in ('E', 'P')]
    Ls = {n: Layer(n, i, P[n], view, dict(cfg), dict(params or {}), base) for i, n in enumerate(names)}
    mode = {'cal': True}
    sig = {n: [0.0, 0.0, 0.0, 0] for n in names}   # sum y^2, sum err^2, clipped, outputs
    cap = {}
    def lin(name, X, W):
        shp = X.shape
        X2 = X.reshape(-1, shp[-1])
        codes, fs, n_ = quant_x(X2, b)
        L = Ls[name]
        if mode['cal']:
            cap.setdefault(name, []).append(codes[:max(1, ncal * 1)])
            Y = (codes @ L.m).astype(float)
        else:
            ex, yh, clip, cnt = L.apply(codes) if backend == 'tile' else ((codes @ L.m).astype(float), None, 0, 1)
            if backend == 'exact':
                Y = ex
            else:
                Y = yh
                s_ = sig[name]
                s_[0] += float((ex ** 2).sum()); s_[1] += float(((yh - ex) ** 2).sum()); s_[2] += clip; s_[3] += cnt
        if backend == 'exact':
            pass
        return (Y * (fs / n_) * (L.wfs[None, :] / 7.0)).reshape(shp[:-1] + (W.shape[1],))
    # calibration pass: exact arithmetic on calibration sequences from the training text, ranges per tile and pass
    if backend == 'tile':
        crng = np.random.default_rng(77)
        ctok, _ = M.batch(net_.tr, max(2, 128 // 48 + 1) * 1, crng)
        M.forward(P, ctok, lin=lin)
        for n in names:
            Ls[n].calibrate(np.concatenate(cap[n]).astype(np.int64))
    mode['cal'] = False
    nll = acc = 0.0
    for i in range(0, nseq, batch):
        lg, _ = M.forward(P, toks[i:i + batch], lin=lin)
        l_, pr = M.loss_fn(lg, tgt[i:i + batch])
        w = len(toks[i:i + batch]) / nseq
        nll += l_ * w
        acc += float((lg.argmax(-1) == tgt[i:i + batch]).mean()) * w
    out = dict(loss=float(nll), acc=acc)
    if backend == 'tile':
        snr = {n: 10 * math.log10(s[0] / max(s[1], 1e-30)) for n, s in sig.items() if s[0] > 0}
        tot_s = sum(s[0] for s in sig.values()); tot_e = sum(s[1] for s in sig.values())
        out.update(snr_layers=snr, snr_min=min(snr.values()), snr_med=sorted(snr.values())[len(snr) // 2],
                   snr_pool=10 * math.log10(tot_s / max(tot_e, 1e-30)),
                   clip=sum(s[2] for s in sig.values()) / max(1, sum(s[3] for s in sig.values())))
        ti = sum(L.stat[0] for L in Ls.values()); ops = sum(L.ops for L in Ls.values())
        eo = sum(L.stat[1] for L in Ls.values())
        out.update(t_iss_tile=ti / ops, e_op_tile=eo / ops, t_iss_max=max(L.stat[3] for L in Ls.values()),
                   n_tiles=sum(L.nb * L.nc for L in Ls.values()), passes=Ls[names[0]].np)
    return out

# ------------------------------------------------------------------------------- cost of the reference MVM
def cost(t_iss, e_op, passes, nr, K=256, N=256):
    """The 256 x 256 MVM built from K/NR x N/4 tile instances of this view, all in parallel; `passes` in series per vector.
    TOPS = 2 K N / (passes t_iss); energy = instances x passes x e_op + digital shift-add and segment adds (E_SA each, ASSUMED)."""
    ninst = math.ceil(K / nr) * math.ceil(N / NC)
    t = passes * t_iss
    e = ninst * passes * e_op + E_SA * N * (passes - 1) + E_SA * N * (math.ceil(K / nr) - 1) * passes
    return dict(t_vec=t, tops=2 * K * N / t / 1e12, e_vec=e, fj_per_mac=e / (K * N) * 1e15, tops_w=2 * K * N / e / 1e12)

# ------------------------------------------------------------------------------- the public function
NATIVE_NR = {'a': 16, 'n': 16, 'c01': 64, 'c04': 64, 'd01': 64}
def native_nr(view):
    return 64 if view in engine.FORMAT_Q or view in engine.FORMAT_L else 16

def nbit_guard(view, params):
    """An override that lowers nbit below the view's default must change the codes; in most views nbit only sets t_iss and energy, so the model
    charges no resolution for it and a search would take it for free. Runs the view at default and at the override on random pins; identical codes
    -> the reason string (the point is then not a result), else None."""
    if 'nbit' not in (params or {}):
        return None
    import engine as _e
    t = _e.Tile(view)
    dflt = t.typ_defaults()
    if params['nbit'] >= dflt.get('nbit', 0):
        return None
    x = np.random.default_rng(5).integers(0, 16, (400, t.NR))
    codes = []
    for p in (None, {'nbit': params['nbit']}):
        t.reset(11, params=p)
        codes.append(t.run(x))
    if (codes[0] == codes[1]).all():
        return f"nbit {params['nbit']:g} < default {dflt['nbit']:g} leaves all codes unchanged in {view}: the model has no resolution cost for it (t_iss and energy do change)"
    return None

D_MAX, CLIP_MAX, B_DESIGN = 0.05, 0.02, 6              # thresholds: floor.md version 1

def measure(view, params=None, bits=(4, 6, 8), enc='auto', tseed=1, seeds=(1, 2), nseq=48, nr=None, net_=None, ideal=False, temp=300.15):
    """Per bit width: the exact-arithmetic loss and one record per mapping (A views: off, split; Q views: one), each with d_loss
    (mean over tile seeds), clip, layer SNR, t_iss, t_vec, TOPS, energy and `pass`; `best` = passing mapping with the smallest t_vec
    (if none passes: the mapping with the smallest d_loss, and pass is False)."""
    assert family(view) != 'L', f'{view}: log pins, cannot compute the exact-codes reference (floor.md)'
    nr = nr or native_nr(view)
    n = net_ or Net(tseed)
    fam = family(view)
    guard = nbit_guard(view, params)
    opts = [None] if fam == 'Q' else ['off', 'split'] if enc == 'auto' else [enc]
    out = dict(view=view, params=dict(params or {}), tseed=tseed, seeds=list(seeds), nseq=nseq, nr=nr, ideal=ideal, guard=guard, bits={})
    for b in bits:
        ex = evaluate(n, view, None, b, opts[0], nr, nseq, 1, backend='exact')['loss']
        rec = []
        for op in opts:
            per = [evaluate(n, view, params, b, op, nr, nseq, s, ideal=ideal, temp=temp) for s in seeds]
            mean = lambda k: float(np.mean([x[k] for x in per]))
            d = [x['loss'] - ex for x in per]
            r = dict(enc=op, passes=per[0]['passes'], d_loss=float(np.mean(d)), d_loss_seeds=[float(v) for v in d],
                     snr_pool=mean('snr_pool'), snr_med=mean('snr_med'), snr_min=float(min(x['snr_min'] for x in per)), clip=mean('clip'),
                     t_iss=float(max(x['t_iss_max'] for x in per)), t_iss_mean=mean('t_iss_tile'), e_op=mean('e_op_tile'),
                     n_tiles=per[0]['n_tiles'])
            r.update(cost(r['t_iss'], r['e_op'], r['passes'], nr))
            r['pass'] = bool(r['d_loss'] <= D_MAX and r['clip'] <= CLIP_MAX and guard is None)
            rec.append(r)
        ok = [r for r in rec if r['pass']]
        best = min(ok, key=lambda r: r['t_vec']) if ok else min(rec, key=lambda r: r['d_loss'])
        out['bits'][b] = dict(loss_exact=float(ex), mappings=rec, best=best)
    return out

def show(r):
    if r.get('guard'):
        print('GUARD', r['guard'])
    for b, x in r['bits'].items():
        q = x['best']
        print(f"{r['view']:16s} b={b} {'PASS' if q['pass'] else 'fail'} enc {str(q['enc']):5s} passes {q['passes']} d_loss {q['d_loss']:+.4f} "
              f"SNR pool {q['snr_pool']:5.1f} min {q['snr_min']:5.1f} clip {q['clip'] * 100:.2f} %  t_vec {q['t_vec'] * 1e9:7.2f} ns  "
              f"{q['tops']:8.2f} TOPS  {q['fj_per_mac']:7.2f} fJ/MAC", flush=True)

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['eval'])
    ap.add_argument('view')
    ap.add_argument('--bits', default='4,6,8'); ap.add_argument('--params', default=''); ap.add_argument('--enc', default='auto')
    ap.add_argument('--tseed', type=int, default=1); ap.add_argument('--seeds', default='1,2'); ap.add_argument('--nseq', type=int, default=48)
    ap.add_argument('--temp', type=float, default=300.15, help='K'); ap.add_argument('--nr', type=int); ap.add_argument('--ideal', action='store_true'); ap.add_argument('--json')
    a = ap.parse_args()
    t0 = time.time()
    prm = {k: float(v) for k, v in (kv.split('=') for kv in a.params.split(',') if kv)}
    r = measure(a.view, prm, [int(x) for x in a.bits.split(',')], a.enc, a.tseed, [int(x) for x in a.seeds.split(',')], a.nseq, a.nr, ideal=a.ideal, temp=a.temp)
    r['runtime_s'] = time.time() - t0
    if a.json:
        json.dump(r, open(a.json, 'w'), indent=1)
    show(r)
