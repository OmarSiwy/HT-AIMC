"""Architecture-level sweeps of the one-pass tile, run on the proposed view itself (c01p_onepass.va, inside onepass.patch) through the patched floor in a scratch copy; c01_tall_seg through the same code as the two-pass reference.
One parameter moves at a time from the reference point R = charge_static's c01 at sf/125/1.62 with the hn40 comparator (198 uV, offset 66 uV), power-of-two range, 8-bit converter, 64 rows per segment.
One pass uses the SAME TOP LEVEL as c01 (0.4 VDD): v_ref = top x 32/31; c01 has v_ref = top x 8/7.   96 sequences x 2 draws (token seeds 11, 12; tile seeds 1, 2) unless NSEQ DRAWS are given.
  arch_sweep.py PATCHED_PHASE1_DIR GROUP[,GROUP...] [NSEQ DRAWS]  -> results/sweep_<group>.json     groups: noise1 noise2 lev inl setc setd osv cu nbit nr cv mos ref
nbit above 8 is not a result: the socket's output code is 8 bit (CMIN, CMAX) and clips.
Kit-free reading: N = sqrt(sigma_cmp^2 + 2 kT / C_line) / v_u, the conversion noise in LSB of the word times one weight unit, v_u = v_ref c_u / (XFS C_line)."""
import json, math, statistics as st, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, sys.argv[1])
import floor as F
Q = json.load(open(HERE.parents[2] / "study/charge_static/params.json"))["views"]["c01_tall_seg"]["corners"]["sf/125/1.62"]["params"]
BASE = {k: x for k, x in Q.items() if k != "nbit"}; BASE.update(sigma_cmp=198e-6, sigma_osv=66e-6)
TOP = 0.4 * 1.62
G = {"noise1": [("c01p_onepass", dict(sigma_cmp=x * 1e-6)) for x in (0, 100, 150, 198, 230, 265, 300)],
     "noise2": [("c01_tall_seg", dict(sigma_cmp=x * 1e-6)) for x in (0, 100, 150, 198, 230, 265, 300)],
     "lev": [("c01p_onepass", dict(sigma_lev=x)) for x in (0.001, 0.002, 0.003, 0.005, 0.01)],
     "inl": [("c01p_onepass", dict(dac_inl=x)) for x in (0.0, 0.005, 0.01, 0.02)],
     "setc": [("c01p_onepass", dict(set_p=x, set_n=x)) for x in (0.01, 0.03, 0.1)],
     "setd": [("c01p_onepass", dict(set_n=x)) for x in (0.0025, 0.005, 0.01, 0.02)],
     "osv": [("c01p_onepass", dict(sigma_osv=x * 1e-6)) for x in (0, 130, 200, 300)],
     "cu": [("c01p_onepass", dict(sigma_cu=x)) for x in (0.01, 0.02, 0.05)],
     "nbit": [("c01p_onepass", dict(nbit=x)) for x in (6, 7, 9, 10)],
     "nr": [("c01p_onepass", dict(_nr=x)) for x in (16, 32, 128)],
     "cv": [("c01p_onepass", dict(cv_line=x)) for x in (-0.1, -0.2, -0.5, 0.2)],
     # MOS capacitor cell (moscap.py, pmos_slvt, worst of nine corners): residual level error as the bow, capacitance against level, the common gain spread as an equal shortfall of both wires, unit mismatch ASSUMED 1 % (and 3 %)
     "mos": [("c01p_onepass", dict(dac_inl=a, cv_line=c, set_p=g, set_n=g, sigma_cu=m, _tag=t)) for t, a, c, g, m in (
         ("0.25 V, levels pre-distorted", 0.0017, -0.085, 0.011, 0.01), ("0.30 V, levels pre-distorted", 0.0025, -0.119, 0.014, 0.01), ("0.35 V, levels pre-distorted", 0.0042, -0.173, 0.019, 0.01),
         ("0.25 V, equal steps", 0.0104, -0.085, 0.011, 0.01), ("0.30 V, pre-distorted, gain trimmed", 0.0025, -0.119, 0.0, 0.01), ("0.30 V, pre-distorted, gain trimmed, 3 % units", 0.0025, -0.119, 0.0, 0.03),
         ("0.35 V, pre-distorted, gain trimmed", 0.0042, -0.173, 0.0, 0.01))],
     "ref": [("c01p_onepass", dict()), ("c01_tall_seg", dict())]}
RANGES = []

NSEQ, DRAWS = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (96, 2)
def run(view, over, nseq=NSEQ, draws=DRAWS):
    prm = dict(BASE); nr = int(over.get("_nr", 64)); prm.update({k: v for k, v in over.items() if not k.startswith("_")})
    if view == "c01p_onepass":
        prm["v_ref"] = TOP * 32 / 31
    nbit = int(prm.get("nbit", 8))
    orig = F.Layer.calibrate
    def cal(self, xc):
        orig(self, xc); self.tiles = [2.0 ** np.ceil(np.log2(y * 2.0 ** (8 - nbit))) for y in self.tiles]     # +-4 sigma on nbit bits, power of two
        RANGES.extend(float(v) for y in self.tiles for v in y.ravel())
    F.Layer.calibrate = cal
    n, d, mins, clip = F.Net(1), [], [], []
    try:
        for k in range(draws):
            n.tokens = lambda m, rng_seed=5, _t=11 + k: F.M.batch(n.va, m, np.random.default_rng(_t))
            ex = F.evaluate(n, view, None, 6, None, nr, nseq, 1, backend="exact")["loss"]
            r = F.evaluate(n, view, prm, 6, None, nr, nseq, 1 + k, temp=398.15)
            d.append(r["loss"] - ex); mins.append(r["snr_min"]); clip.append(r["clip"])
    finally:
        F.Layer.calibrate = orig
    xfs = 32 if view == "c01p_onepass" else 8
    cl = nr * (7 * prm["c_u"] + prm["c_tp"]); vu = prm["v_ref"] * prm["c_u"] / (xfs * cl) * (1 if xfs == 32 else 0.25)      # c01: volts per LSB of the word in its high-digit pass (weight 4)
    N = math.hypot(prm["sigma_cmp"], math.sqrt(2 * 1.380649e-23 * 398.15 / cl)) / vu
    rng = {str(v): RANGES.count(v) for v in sorted(set(RANGES))}; RANGES.clear()
    return dict(view=view, over=over, range_lsb_histogram=rng, passes=r["passes"], d=st.mean(d), d_draws=d, snr_min=min(mins), clip=st.mean(clip), v_u_V=vu, noise_in_word_lsb=N, c_line_F=cl)

if __name__ == "__main__":
    for g in sys.argv[2].split(","):
        res = []
        for view, over in G[g]:
            r = run(view, over); res.append(r)
            print(f"{g:7s} {view:13s} {NSEQ}x{DRAWS} {str(over):28s} passes {r['passes']} v_u {r['v_u_V'] * 1e6:5.1f} uV noise {r['noise_in_word_lsb']:5.2f} LSB: D {r['d']:+.4f} worst layer {r['snr_min']:.2f} dB clip {r['clip']:.5f}", flush=True)
        json.dump(res, open(HERE / "results" / f"sweep_{g}{'' if (NSEQ, DRAWS) == (96, 2) else f'_{NSEQ}x{DRAWS}'}.json", "w"), indent=1)
