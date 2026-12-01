"""NOT the floor and NOT a tile: a closed-form estimate for the separate section of record.md (a high-level change that is not built here).
Question: what would a 2-pass mapping with SIGNED pin digits give (sign of x applied as the drive direction of a complementary cell), next to floor.py's 'off' and 'split'?
Model of one conversion: code = clip(round(y / YLSB + os + sigma_adc n), -128, 127), YLSB = max(4 rms / 128, 0.05) on the calibration text, noise and offset in LSB of 4 product
units scaled by max(1, 4 / YLSB) (floor.py's rules); one offset per tile column, the same in every pass. No capacitor mismatch, gain error, kT/C or injection.
It is checked against floor.py itself on 'off' and 'split' with only sigma_adc and sigma_os active (results/diag_knockout_tt_27_1.8.json, entry only_adc_os).
usage: signed2.py -> results/signed2.json"""
import json, math, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "phase1"))
import floor as F
NR, NC, B = 16, 4, 6

def passes(x, enc):
    """(digits per pass, weight per pass, offset)."""
    if enc in ("off", "split"):
        return F.digits(x, B, "A", enc)
    m, s = np.abs(x), np.sign(x)                                   # signed2: sign-magnitude, two 4-bit digits carrying the sign; hi digit 0..1 scaled to the pin range like floor.py's version 2
    return [s * (m & 15), s * (m >> 4) * 15], [1.0, 16 / 15], 0

def run(enc, sa, so, nseq=48, seed=1):
    n = F.Net(1)
    P = n.P
    names = [k for k in P if k not in ("E", "P")]
    M = {}
    for nm in names:
        Wq, wfs = F.M.quant_w(P[nm], "int4")
        M[nm] = (np.clip(np.rint(Wq / wfs[None, :] * 7).astype(np.int64), -7, 7), wfs)
    cap, yl, sig, mode, rng = {}, {}, {nm: [0.0, 0.0] for nm in names}, {"cal": True}, np.random.default_rng(1000 + seed)
    osv = {}
    def blocks(codes, m):
        """partial sums per pass: (pass, V, nb, N)"""
        pad = -m.shape[0] % NR
        mr = np.pad(m, ((0, pad), (0, 0))).reshape(-1, NR, m.shape[1])
        d, sc, off = passes(codes, enc)
        ys = [np.einsum("vbi,bin->vbn", np.pad(p, ((0, 0), (0, pad))).reshape(len(codes), -1, NR), mr) for p in d]
        return ys, sc, off
    def lin(name, X, W):
        shp = X.shape
        codes, fs, n_ = F.quant_x(X.reshape(-1, shp[-1]), B)
        m, wfs = M[name]
        ex = (codes @ m).astype(float)
        if mode["cal"]:
            cap.setdefault(name, []).append(codes[:128]); Y = ex
        else:
            ys, sc, off = blocks(codes, m)
            Y = np.zeros_like(ex)
            for p, y in enumerate(ys):
                L = np.repeat(yl[name][p], NC, axis=1)[:, :m.shape[1]]                      # (nb, N): one range per tile (4 columns)
                r = np.maximum(1.0, 4.0 / L)
                code = np.clip(np.floor(y / L[None] + (so * r * osv[name])[None] + sa * r[None] * rng.standard_normal(y.shape) + 0.5), -128, 127)
                Y += sc[p] * (code * L[None]).sum(1)
            Y -= off * m.sum(0)[None, :]
            sig[name][0] += float((ex ** 2).sum()); sig[name][1] += float(((Y - ex) ** 2).sum())
        return (Y * (fs / n_) * (wfs[None, :] / 7.0)).reshape(shp[:-1] + (W.shape[1],))
    ctok, _ = F.M.batch(n.tr, 3, np.random.default_rng(77))
    F.M.forward(P, ctok, lin=lin)
    for nm in names:
        m, _ = M[nm]
        ys, _, _ = blocks(np.concatenate(cap[nm])[:128].astype(np.int64), m)
        nb, N = ys[0].shape[1], m.shape[1]
        yl[nm] = []
        for y in ys:
            g = np.zeros((nb, math.ceil(N / NC)))
            for c in range(g.shape[1]):
                g[:, c] = np.maximum(4 * np.sqrt((y[:, :, c * NC:(c + 1) * NC].astype(float) ** 2).mean((0, 2))) / 128, 0.05)
            yl[nm].append(g)
        osv[nm] = np.random.default_rng(77 * seed + len(nm) + N).standard_normal((nb, N))
    mode["cal"] = False
    toks, tgt = n.tokens(nseq)
    nll = 0.0
    for i in range(0, nseq, 64):
        lg, _ = F.M.forward(P, toks[i:i + 64], lin=lin)
        nll += F.M.loss_fn(lg, tgt[i:i + 64])[0] * len(toks[i:i + 64]) / nseq
    ex = F.evaluate(n, "n01_ascpa", None, B, "split", NR, nseq, 1, backend="exact")["loss"]
    snr = {k: 10 * math.log10(v[0] / max(v[1], 1e-30)) for k, v in sig.items()}
    return dict(enc=enc, sigma_adc=sa, sigma_os=so, d=float(nll - ex), snr_min=min(snr.values()), passes=len(passes(np.zeros(1, dtype=int), enc)[0]))

if __name__ == "__main__":
    kn = json.load(open(HERE / "results/diag_knockout_tt_27_1.8.json"))
    b = kn["only_adc_os|off"]["params"]
    sa, so = b["sigma_adc"], b["sigma_os"]
    out = dict(floor_only_adc_os={e: dict(snr_min=kn[f"only_adc_os|{e}"]["snr_min"], d=kn[f"only_adc_os|{e}"]["d"]) for e in ("off", "split")}, floor_ideal={e: kn[f"ideal|{e}"]["snr_min"] for e in ("off", "split")}, rows=[])
    for enc, a, o, tag in (("off", 0, 0, "check: no noise"), ("split", 0, 0, "check: no noise"), ("off", sa, so, "check: reported noise and offset"), ("split", sa, so, "check: reported noise and offset"),
                           ("signed2", 0, 0, "no noise"), ("signed2", sa, so, "reported noise and offset, present drive"), ("signed2", sa, 0.03, "reported noise, offset calibrated to 0.03"),
                           ("signed2", sa / 2, so / 2, "complementary drive (signal x2), offset untrimmed further"), ("signed2", sa / 2, 0.03, "complementary drive, offset calibrated to 0.03"),
                           ("signed2", 0.16, 0.03, "this study's base_sim noise 0.16, offset 0.03"), ("signed2", 0.5, 0.03, "noise 0.5 LSB (the anchor test), offset 0.03"), ("signed2", 0.25, 0.03, "noise 0.25 (anchor with x2 signal)")):
        r = run(enc, a, o); r["case"] = tag; out["rows"].append(r)
        print(f"{enc:8s} passes {r['passes']} sigma_adc {a:.3f} sigma_os {o:.3f}: worst layer {r['snr_min']:.1f} dB D {r['d']:+.4f}   {tag}", flush=True)
    print("floor.py, same parameters only:", out["floor_only_adc_os"], "ideal", out["floor_ideal"])
    json.dump(out, open(HERE / "results/signed2.json", "w"), indent=1)
