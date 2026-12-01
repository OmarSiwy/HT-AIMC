"""Three LSB rules for the c01 and c04 designs, t_bit at the smallest LSB each rule uses. Rules fixed before the runs:
  real (floor YLSB), pow2 (rounded up to a power of two), fixed4 (YLSB = 4 everywhere: no range hardware, no multiplier).
  Corners: tt/27/1.8, ss/-40/1.62, ff/-40/1.95, ff/125/1.95 and all five processes at 125 C, 1.62 and 1.98 V. 6 bit, 48 sequences, tile seeds 1 and 2.
  Passes: D <= 0.04, clip <= 0.016, worst-layer SNR >= 26.1 dB. 4 draws (192 sequences) at the corner with the lowest 48-sequence SNR of that design and rule.
  DROOP IS NOT IN THESE NUMBERS (amendment2.md). a05 and n07 are not run: their line leaves the switch range (amendment2.md).      nix develop -c python3 amend2.py -> amend2.json"""
import json, math, os, statistics as st, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
os.environ["OMP_NUM_THREADS"] = "1"
H = Path(__file__).resolve().parent
sys.argv = sys.argv[:1]
CORN = [("tt", 27, 1.8), ("ss", -40, 1.62), ("ff", -40, 1.95), ("ff", 125, 1.95)] + [(c, 125, v) for v in (1.62, 1.98) for c in ("tt", "ss", "ff", "sf", "fs")]
RULES = ("real", "pow2", "fixed4")


def designs():
    sys.path.insert(0, str(H.parent)); sys.path.insert(0, str(H))
    import derive as D
    D.EXTRAP_OK = True            # the smallest overdrives are 2.6 to 4 nV: the late slope is continued (measured constant to 2 nV)
    p, X, A = (json.loads(f.read_text()) for f in (H.parent / "params.json", H / "params_extra.json", H / "amend.json"))
    out = {}
    for n in ("c01_A", "c01_B", "c01_nr128", "c04_A", "c04_B"):
        x = X[n]; v = x["view"]
        V = p["views_B" if n.endswith("_B") else "views"][v] if n != "c01_nr128" else D.build(v, dict(cmp={**D.CHOICE["cmp"], v: "huge"}, nr={**D.CHOICE["nr"], v: 128}), n_force=8)
        lo = A[n]["ylsb_range"][0]
        ymin = dict(real=lo, pow2=2.0 ** math.ceil(math.log2(lo)), fixed4=4.0)
        mult = V["inclusive_area"]["items_um2"]["5 output range: digital 8x8 multiplier per column"]["um2"]
        out[n] = dict(view=v, nr=x["nr"], cmp=x["cmp"], n_il=V["n_il"], ref_W=x["ref_W"], ymin=ymin, params={},
                      incl_mm2=dict(x["incl_mm2"], fixed4=x["incl_reported_mm2"] - mult * x["tiles"] / 1e6))
        for c, T, vdd in CORN:
            k = f"{c}/{T}/{vdd:g}"; q, i = V["corners"][k]["params"], V["corners"][k]["info"]
            for r in RULES:
                td = D.t_decision(x["cmp"], c, T, vdd, i["dv_resolve_V"] * ymin[r] / D.YLSB_TYP[v])
                out[n]["params"][f"{r} {k}"] = {a: b for a, b in q.items() if a != "nbit"} | dict(t_bit=i["t_bit_s"] + td - i["t_decision_s"], e_cmp=2 * float(D.CMP["sizes"][x["cmp"]]["cint"][:-1]) * 1e-15 * vdd ** 2)
    return out


def run(job):
    n, d, corner, rule, mode = job
    sys.path.insert(0, str(H.parent.parent / "phase1"))
    import numpy as np
    import floor as F
    if not hasattr(F.Layer, "_orig"):
        F.Layer._orig = F.Layer.calibrate
    def cal(self, xc):
        F.Layer._orig(self, xc)
        if rule == "pow2": self.tiles = [2.0 ** np.ceil(np.log2(y)) for y in self.tiles]
        if rule == "fixed4": self.tiles = [np.full_like(y, 4.0) for y in self.tiles]
    F.Layer.calibrate = cal
    net, prm, T = F.Net(1), d["params"][f"{rule} {corner}"], float(corner.split("/")[1]) + 273.15
    draws, nseq = ([(11 + k, 1 + k) for k in range(4)], 192) if mode == "draw4" else ([(5, 1), (5, 2)], 48)
    Ds, s, cl, t, e = [], [], [], [], []
    for tok, seed in draws:
        net.tokens = lambda m, rng_seed=5, _t=tok: F.M.batch(net.va, m, np.random.default_rng(_t))
        ex = F.evaluate(net, d["view"], None, 6, "off", d["nr"], nseq, 1, backend="exact")["loss"]
        r = F.evaluate(net, d["view"], prm, 6, None, d["nr"], nseq, seed, temp=T)
        Ds.append(r["loss"] - ex); s.append(r["snr_min"]); cl.append(r["clip"]); t.append(r["t_iss_max"]); e.append(r["e_op_tile"])
    c = F.cost(max(t), st.mean(e), 2, d["nr"])
    q = dict(D=st.mean(Ds), draws=Ds, snr_min=min(s), clip=st.mean(cl), t_iss=max(t), TOPS=c["tops"], P_W=c["e_vec"] / c["t_vec"])
    q["ok"] = q["D"] <= 0.04 and q["clip"] <= 0.016 and q["snr_min"] >= 26.1
    if mode == "draw4":
        q["se"] = st.stdev(Ds) / 2
        q["gate_t"] = "PASS" if q["D"] + 2.353 * q["se"] <= 0.04 else "FAIL" if q["D"] - 2.353 * q["se"] > 0.04 else "UNRESOLVED"
    return n, corner, rule, mode, q


if __name__ == "__main__":
    d = designs()
    out = {n: {k: v for k, v in x.items() if k != "params"} | dict(runs={}) for n, x in d.items()}
    ks = [f"{c}/{T}/{v:g}" for c, T, v in CORN]
    with ProcessPoolExecutor(3) as ex:
        for n, c, r, m, q in ex.map(run, [(n, d[n], c, r, "t48") for n in d for r in RULES for c in ks]):
            out[n]["runs"][f"{r} {c}"] = q
        (H / "amend2.json").write_text(json.dumps(out, indent=1))
        four = [(n, d[n], min(ks, key=lambda c: out[n]["runs"][f"{r} {c}"]["snr_min"]), r, "draw4") for n in d for r in RULES]
        for n, c, r, m, q in ex.map(run, four):
            out[n]["runs"][f"{r} draw4"] = dict(q, corner=c)
    (H / "amend2.json").write_text(json.dumps(out, indent=1)); print("DONE")
