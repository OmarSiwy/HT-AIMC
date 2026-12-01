"""Sensitivity (deliverable 4): sim/budget.py's one-at-a-time method on every view, per parameter +-20 % (integers +-1), >= 6 mismatch seeds.

  python3 sens.py VIEW        -> results/sens/VIEW.json

Metric, labelled in the output:
  floor   (21 views) pooled layer SNR against exact codes at b = 6, on three real layers (q0 64x64, dn0 256x64, head 64xV) of the seed-1
          network, 256 vectors, floor.py's own Layer (same ranges, same 'never free' rule, the mapping that the floor picked for this view).
          A proxy for D: a full network run per perturbation would cost hours; whether SNR tracks D is tested in relate.py.
  native  (c03) run_codesign.run Monte Carlo SNR on the hash data of its own log format (existing metric).
Every perturbed run uses the same mismatch seeds as the base run (paired). A movement is called `noise` when |mean paired change| <
2 standard errors over the seeds, or smaller than 0.1 dB. t_iss and energy per 256x256 MVM are recorded for each run.
Not perturbed: socket and bench parameters (SKIP) and the seeds.
"""
import json, math, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
import floor as F
import engine
M = F.M
SKIP = {'vdd_nom', 'vdd_min', 'ib_nom', 'vb_nom', 'iq', 'cin', 'rout', 'tr', 'tdo', 'tpulse', 'wseed', 'seed', 'lsb_seg', 'lsb_b', 'lsb_h'}
SEEDS = (1, 2, 3, 4, 5, 6)
LAYERS, NVEC, B = ('q0', 'dn0', 'head'), 256, 6

def captured(n):
    cap = {}
    tok, _ = M.batch(n.tr, 8, np.random.default_rng(78))
    def lin(name, X, W):
        if name in LAYERS:
            cap[name] = F.quant_x(X.reshape(-1, X.shape[-1]), B)[0]
        c, fs, nn = F.quant_x(X.reshape(-1, X.shape[-1]), B)
        Wq, wfs = M.quant_w(W, 'int4')
        return ((c @ np.rint(Wq / wfs[None, :] * 7)) * (fs / nn) * (wfs[None, :] / 7)).reshape(X.shape[:-1] + (W.shape[1],))
    M.forward(n.P, tok, lin=lin)
    return {k: v[:NVEC] for k, v in cap.items()}

def slice_run(n, cap, tile, view, enc, params, seed):
    fam, nr = F.family(view), F.native_nr(view)
    cfg = dict(view=view, b=B, fam=fam, enc=enc, NR=nr, ncal=NVEC, tile=tile, dflt=tile.dflt,
               ylsb_fixed=(4.0 if view in ('n04_hybrid_msb', 'n08_casp') else None))
    S = E = 0.0; clip = cnt = 0; st = np.zeros(4); ops = 0; npass = 0
    for i, name in enumerate(LAYERS):
        L = F.Layer(name, i, n.P[name], view, cfg, dict(params), 10_000_019 * seed)
        L.calibrate(cap[name])
        ex, yh, c, k = L.apply(cap[name])
        S += float((ex ** 2).sum()); E += float(((yh - ex) ** 2).sum()); clip += c; cnt += k
        st[:2] += L.stat[:2]; st[3] = max(st[3], L.stat[3]); ops += L.ops; npass = L.np
    co = F.cost(st[3], st[1] / ops, npass, nr)
    return dict(snr=10 * math.log10(S / max(E, 1e-30)), clip=clip / cnt, t_iss=float(st[3]), e_vec=co['e_vec'], t_vec=co['t_vec'])

def native_run(view, params, seed):
    import run_codesign as RC
    orig = RC.Exec
    class Seeded(orig):                                           # the tile seed is moved by the paired mismatch seed
        def __init__(self, m, params=None, **k):
            p = dict(params or {}); p['seed'] = p.get('seed', 11) + 1000 * seed
            super().__init__(m, params=p, **k)
    RC.Exec = Seeded
    try:
        r = RC.run(view, dict(NR=64), params, nseed=2, nvec=12)
    finally:
        RC.Exec = orig
    return dict(snr=r['snr_db'], clip=0.0, t_iss=r['t_iss_ns'] * 1e-9, e_vec=r['e_vec_pJ'] * 1e-12, t_vec=r['t_iss_ns'] * 1e-9)

def main(view):
    t0 = time.time()
    from vamini import load, Exec
    ex_t = {}; isint = {}
    for ideal in (False, True):
        mods, _ = load(engine.SRC, engine.INC, {'ARCH_' + view.upper(): '1', **({'AIMC_IDEAL': '1'} if ideal else {})})
        m = mods['aimc_tile']; e = Exec(m)
        ex_t[ideal] = {d.name: e.env[d.name] for d in m.decls.values() if d.typ.startswith('param')}
        isint = {d.name: d.typ == 'param_integer' for d in m.decls.values() if d.typ.startswith('param')}
    typ, neutral = ex_t[False], ex_t[True]
    native = view in engine.FORMAT_L
    if native:
        enc = None
        run = lambda p, s: native_run(view, p, s)
    else:
        f = os.path.join(HERE, 'results', 'v2', view + '.json')
        enc = json.load(open(f))['bits']['6']['best']['enc']
        n = F.Net(1); cap = captured(n)
        tile = engine.Tile(view, shimmed=True, nr=F.native_nr(view), nc=4); tile.dflt = tile.typ_defaults()
        run = lambda p, s: slice_run(n, cap, tile, view, enc, p, s)
    base = [run({}, s) for s in SEEDS]
    out = dict(view=view, metric='native (existing metric)' if native else 'floor', enc=enc, seeds=len(SEEDS),
               base={k: float(np.mean([b[k] for b in base])) for k in base[0]}, snr_seed_sd=float(np.std([b['snr'] for b in base], ddof=1)), params={})
    for p, v in typ.items():
        if p in SKIP or not v:
            continue
        for sgn in (-1, 1):
            new = v + sgn if isint[p] else v * (1 + 0.2 * sgn)
            try:
                rs = [run({p: new}, s) for s in SEEDS]
            except (ValueError, ZeroDivisionError, OverflowError, IndexError) as e:
                out['params'].setdefault(p, {})[f'{sgn:+d}'] = dict(value=new, skipped=f'{type(e).__name__}: {e}')
                continue
            d = np.array([r['snr'] - b['snr'] for r, b in zip(rs, base)])
            se = float(d.std(ddof=1) / math.sqrt(len(d)))
            rel = lambda k: float(np.mean([r[k] for r in rs]) / max(out['base'][k], 1e-30) - 1)
            out['params'].setdefault(p, {})[f'{sgn:+d}'] = dict(
                value=new, dsnr_db=float(d.mean()), dsnr_se=se, noise=bool(abs(d.mean()) < max(2 * se, 0.1)),
                dt_iss=rel('t_iss'), dt_vec=rel('t_vec'), de=rel('e_vec'), dclip=float(np.mean([r['clip'] for r in rs]) - out['base']['clip']))
        out['params'][p]['typ'] = v
        out['params'][p]['effect'] = bool(neutral.get(p) != v)
        out['params'][p]['integer'] = isint[p]
    out['runtime_s'] = time.time() - t0
    os.makedirs(os.path.join(HERE, 'results', 'sens'), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, 'results', 'sens', view + '.json'), 'w'), indent=1)
    print(view, f"{out['runtime_s']:.0f} s", {k: round(v, 12) if v > 1e-3 else v for k, v in out['base'].items()})

if __name__ == '__main__':
    main(sys.argv[1])
