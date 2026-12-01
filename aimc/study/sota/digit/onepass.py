"""One-pass 6-bit word on c01 (5-bit magnitude row DAC, 31 levels) against c01's two passes, with the row-DAC errors simulated by rowdac.py. Network in the loop (c01m_orig.py = study/sota/c01m.py, unchanged).
  onepass.py PHASE1_DIR CORNER CMP_uV OSV_uV TAG SPEC...    SPEC = ideal | MODE:buffer mA:ps added to t_dac[:trim]    192 sequences x 4 draws (token seeds 11..14, tile seeds 100..103), power-of-two range -> results/acc_<corner>_<tag>.json
Errors added to c01m: (1) static level error per tile and level: source-follower VT mismatch, card A_VT / sqrt(W L) at the buffer width (W = I / J of charge_static's buffer);
(2) dynamic level error = what rowdac.py r2 measured on the 4-unit plate when n rows of the 64 take the same level from a buffer of current I: the +|x| wire at t_sh (evaluate), the -|x| wire at t_dac (precharge in reset).
    A cell whose product is positive hangs on the + wire, a negative one on the - wire. Occupancy n is counted per vector and segment from the codes themselves. Top-level table used for every level.
Buffer currents simulated: one pass 0.25 to 8 mA per level, two passes 2.14 (c01's 15 mA / 7), 4, 8, 15 mA per level. (The first batch, uniform 0.5, 1 and 2 mA and c01's 2.14 mA at t_dac + 0, was run with an earlier
fixed case list; its json keys have no 't_dac +'.)"""
import sys, json, math, statistics as st
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(1, str(HERE.parents[2] / "flow"))
import c01m_orig as C
M, K = C.M, C.K
RES = {v: [x for f in fs for x in json.load(open(HERE / "results" / f"{f}.json"))] for v, fs in (("1pass", ("r2_f5t_12", "r2_f5t_12_hi")), ("2pass", ("r2_c01", "r2_c01_hi")))}
CARD = json.load(open(HERE.parents[2] / "flow/kit/sky130A/card.json"))
CS = json.load(open(HERE.parents[2] / "study/charge_static/params.json"))["views"]["c01_tall_seg"]
RB = CS["inclusive_area"]["ref_buffer"]["detail"]["row level bus"]
AVT = CARD["mismatch"]["nfet_01v8_lvt"]["sizes"]
NS = (1, 4, 16, 64)

GRID = (100, 150, 200, 250, 300, 400, 500, 600, 800, 1000, 1500, 2000, 3000)
def table(mode, corner, ib, phase, dt=0.0):
    """Error fraction for occupancy 0..64 at t_phase + dt (phase: t_dac or t_sh of charge_static at the corner), top level; log interpolation in time and in rows."""
    t = CS["corners"][corner]["params"][phase] * 1e12 + dt
    y = []
    for n in NS:
        r = next(x for x in RES[mode] if x["corner"] == corner and abs(x["ib"] - ib) < 1e-9 and abs(x["frac"] - 0.4) < 1e-9 and x["n"] == n)
        e = [r["err_at_ps"][str(g)] for g in GRID]
        y.append(float(np.exp(np.interp(t, GRID, np.log(np.maximum(e, 1e-7))))) if dt else r["err_at_" + phase])
    return np.interp(np.log2(np.maximum(np.arange(65), 1)), np.log2(NS), y)

def sig_follower(ib):
    import prim
    w = ib / (RB["i_A"] / RB["w_um"])
    return prim.avt_at(CARD["mismatch"]["nfet_01v8_lvt"], w, 0.15)["avt_single_Vum"] / math.sqrt(w * 0.15), w

class T(C.C01):
    def __init__(s, p, mode, seed, case):
        super().__init__(p, mode, seed, 8); s.case, s.seed = case, seed; s._l = {}; s.occ = np.zeros((32, 65))
    def dac2(s, d, b):
        n = 31 if s.mode == "1pass" else 7
        a = np.abs(d); sg = np.sign(d)
        if s.case is None:
            return d.astype(float), d.astype(float)
        if b not in s._l:
            s._l[b] = np.concatenate([[0.], np.random.default_rng(900 + b + 1000 * s.seed).normal(0, s.case["sig_V"] / (s.p["vref"] * 7 / 8 / n), n)])
        cnt = (a[:, :, None] == np.arange(n + 1)).sum(1)
        occ = np.take_along_axis(cnt, a, 1)
        np.add.at(s.occ, (a.ravel(), occ.ravel()), 1)
        lv = s._l[b][a]
        P = sg * (a * (1 - s.case["sh"][occ]) + lv * (a > 0)); N = sg * (a * (1 - s.case["dac"][occ]) + lv * (a > 0))
        return np.where(d > 0, P, N), np.where(d > 0, N, P)
    def run(s, name, X, W, cal, m_=None):
        if cal:
            return super().run(name, X, W, cal)
        sh = X.shape; X = X.reshape(-1, sh[-1])
        rms = np.sqrt((X * X).mean(-1, keepdims=True)) + 1e-12; fs = np.minimum(np.abs(X).max(-1, keepdims=True), M.CLIP['int6'] * rms)
        c = (np.rint(np.minimum(np.abs(X) / fs, 1) * 31) * np.sign(X)).astype(int)
        Wq, wf = M.quant_w(W, 'int4'); m = np.clip(np.rint(Wq / wf * 7), -7, 7).astype(int); Kk, N = m.shape
        nb = -(-Kk // 64); ex = (c @ m).astype(float)
        if name not in s.st:
            s.st[name] = (s.rng.standard_normal((Kk, N)), s.rng.normal(size=(nb, 1, N)), s.rng.normal(size=(nb, 1, N)))
        rnd, gpe, os_ = s.st[name]; p = s.p
        Y = np.zeros((len(c), N)); vu = s.vu5 if s.mode == '1pass' else s.vu3
        for q, (d, sc, _) in enumerate(s.dig(c)):
            for b in range(nb):
                A, B = s.dac2(d[:, 64 * b:64 * b + 64], b)
                mm = m[64 * b:64 * b + 64]; w = mm + p['scu'] * np.sign(mm) * np.sqrt(np.abs(mm)) * rnd[64 * b:64 * b + 64]
                v = vu * (A @ np.where(mm > 0, w, 0) + B @ np.where(mm < 0, w, 0)) * (1 + p['scp'] * p['ctp'] / (7 * p['cu'] + p['ctp']) * gpe[b])
                v = v + s.kt * s.rng.standard_normal(v.shape) + s.kt * s.rng.standard_normal(v.shape)
                yl = s.yl[(name, q, b)]
                u = (v + p['osv'] * os_[b] + p['cmp'] * s.rng.standard_normal(v.shape)) / (vu * yl)
                Y += sc * np.clip(np.floor(u + .5), -128, 127) * yl
        ss = s.snr.setdefault(name, [0., 0.]); ss[0] += (ex ** 2).sum(); ss[1] += ((Y - ex) ** 2).sum()
        return (Y * (fs / 31) * (wf / 7)).reshape(sh[:-1] + (N,))

def cases(corner, specs):
    """spec = mode:ib_mA:dt_ps[:trim]; 'ideal' = both modes with an ideal DAC."""
    out = {}
    for sp in specs:
        if sp == "ideal":
            out.update({"2pass ideal DAC": ("2pass", None), "1pass ideal DAC": ("1pass", None)}); continue
        f = sp.split(":"); mode, ib, dt = f[0], float(f[1]) * 1e-3, float(f[2])
        sg, w = sig_follower(ib)
        out[f"{mode}, {31 if mode == '1pass' else 7} buffers x {ib * 1e3:g} mA, t_dac + {dt:g} ps" + (", levels trimmed" if "trim" in f else "")] = (
            mode, dict(sig_V=0.0 if "trim" in f else sg, w_um=w, ib=ib, dt_ps=dt, sh=table(mode, corner, ib, "t_sh"), dac=table(mode, corner, ib, "t_dac", dt)))
    return out

if __name__ == "__main__":
    corner, cmp_, osv, tag = sys.argv[2], float(sys.argv[3]) * 1e-6, float(sys.argv[4]) * 1e-6, sys.argv[5]
    specs = sys.argv[6:]
    base = dict(cu=2.64225e-15, ctp=5.3975e-15, scu=0.0296, scp=0.05, vref=0.7406, T=398.15, cmp=cmp_, osv=osv)      # c01m's set = charge_static at 125 C, 1.62 V (same c_u, c_tp, v_ref at ss, fs, sf)
    if not corner.endswith("/125/1.62"):                                  # other corners: charge_static's parameters of that corner (added for tt and ss/-40)
        q = CS["corners"][corner]["params"]
        base.update(cu=q["c_u"], ctp=q["c_tp"], scu=q["sigma_cu"], vref=q["v_ref"], T=273.15 + float(corner.split("/")[1]))
    res = {}
    for name, (mode, case) in cases(corner, specs).items():
        D, mn, occ = [], [], None
        for k in range(4):
            tk, tg = M.batch(C.va, 192, np.random.default_rng(11 + k)); t = T(base, mode, 100 + k, case); t.calib()
            D.append(t.ev(tk, tg) - C.exact(tk, tg)); mn.append(min(10 * math.log10(a / b) for a, b in t.snr.values())); occ = t.occ
        se = st.stdev(D) / 2
        r = dict(mode=mode, d=D, mean=st.mean(D), se=se, snr_min=mn, rows=bool(st.mean(D) <= 0.04 and min(mn) >= 26.1), t_rule="PASS" if st.mean(D) + 2.353 * se <= 0.04 else "FAIL" if st.mean(D) - 2.353 * se > 0.04 else "UNRESOLVED")
        if case:
            r.update(sig_V=case["sig_V"], w_um=case["w_um"], ib=case["ib"], dt_ps=case["dt_ps"], err_sh=[float(case["sh"][n]) for n in NS], err_dac=[float(case["dac"][n]) for n in NS])
            tot = occ[1:].sum(1); nl = 31 if mode == "1pass" else 7
            r["rows_per_level_mean"] = [float(x) for x in (occ[1:nl + 1].sum(1) / max(1.0, occ.sum()) * 64)]         # mean rows of a 64-row segment on each level
            r["share_of_rows_with_occupancy_ge"] = {str(n): float(occ[1:, n:].sum() / max(1.0, occ[1:].sum())) for n in (2, 4, 8, 16)}
        res[name] = r
        print(f"{corner:12s} cmp {cmp_ * 1e6:.0f} osv {osv * 1e6:.0f} uV | {name:62s}: D {r['mean']:+.4f} ({se:.4f}) {r['t_rule']:10s} worst layer {min(mn):.2f} dB ({' '.join('%.1f' % x for x in mn)}) rows {'pass' if r['rows'] else 'FAIL'}", flush=True)
    f = HERE / "results" / f"acc_{corner.replace('/', '_')}_{tag}.json"
    old = json.load(open(f)) if f.exists() else {}
    json.dump({**old, **res}, open(f, "w"), indent=1)
