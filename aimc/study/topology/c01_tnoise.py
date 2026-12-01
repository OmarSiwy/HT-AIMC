"""Cross-check of the linear-time-varying noise number (cmp.py isf) by a time-domain Monte Carlo in ngspice, one corner. ngspice has no device noise in transient analysis,
so each device gets an explicit noise current: i_n(t) = w(t) x sqrt(2 k T gamma g(t) / dt), w = unit-variance white samples every dt (linear between samples, so the two-sided
density at low frequency is dt), g(t) = max(gm, gds) of that device recorded in a noise-free run of the same deck (reset switches: gds, gamma 1, which also makes their kT/C).
Same noise model as the LTV sum; what is checked is the LTV machinery (impulse responses, their weighting and sum), not gamma.
The currents are written by numpy as PWL voltage sources and injected by linear controlled sources. (First attempts, kept in the record: trnoise sources with B-source
multipliers. The operating point stopped converging, and ngspice 45 ends with "timestep too small" whenever a trnoise breakpoint coincides with another source's.)
64 comparators per deck with independent noise, several seeds; the spread of the differential output at an observation time where a 20 uV input gives VOBS (small signal),
divided by that gain, is the input-referred noise. One current-into-capacitor integrator per copy calibrates the white sequence (expected sigma = sqrt(dt T) x 1 uA / 1 pF).
usage: c01_tnoise.py CORNER [nseeds] -> results/c01/tnoise_<corner>.json"""
import json, math, os, sys
from concurrent.futures import ThreadPoolExecutor
import c01_cmp as CC
import cmp as C
from sim import *
DT, NCOPY, VOBS = 1e-12, int(os.environ.get("TN_COPIES", 64)), 1e-3
DEV = dict(ia=("x", "t", NL, "inp"), ib=("y", "t", NL, "inp"), na=("on", "x", NL, "nlat"), nb=("op", "y", NL, "nlat"), pa=("on", "vdd", P, "plat"), pb=("op", "vdd", P, "plat"),
           rx=("x", "vdd", P, None), ry=("y", "vdd", P, None), ron=("on", "vdd", P, None), rop=("op", "vdd", P, None))
ENV = dict(ia="ia", ib="ia", na="na", nb="na", pa="pa", pb="pa", rx="rx", ry="rx", ron="ron", rop="ron")

def run_one(cand, c, tobs, seed, ts, env):
    S, (p, T, v) = C.CAND[cand], c
    tm, rng = C.T0 + C.EDGE / 2 + tobs, np.random.default_rng(1000 + seed)
    pwl = lambda y: "pwl(" + " ".join(f"{t:.4g} {a:.4g}" for t, a in zip(ts, y)) + ")"
    b, m = C.clocks(v, 1) + [f".temp {T}"], []
    for tag, vid in (("z", 0.0), ("r", C.VREF)):
        b += C.comparator(tag, S, v, vid); m += [f"let d{tag}=v(on{tag})-v(op{tag})", f"meas tran m{tag} find d{tag} at={tm}"]
    for k in range(NCOPY):
        t = f"k{k}"
        b += C.comparator(t, S, v, 0.0)
        for dv, (d, s, _, _) in DEV.items():
            n = lambda x: x if x == "vdd" else f"{x}{t}"
            w = rng.standard_normal(len(ts)); w[0] = 0.0
            b += [f"vz{dv}{t} z{dv}{t} 0 {pwl(w * env[ENV[dv]])}", f"gz{dv}{t} {n(d)} {n(s)} z{dv}{t} 0 1"]
        w = rng.standard_normal(len(ts)); w[0] = 0.0
        b += [f"vzc{t} zc{t} 0 {pwl(w * 1e-6)}", f"gc{t} 0 c{t} zc{t} 0 1", f"cc{t} c{t} 0 1p", f"rc{t} c{t} 0 1e12"]
        m += [f"let d{t}=v(on{t})-v(op{t})", f"meas tran m{t} find d{t} at={tm}", f"meas tran c{t} find v(c{t}) at={tm}"]
    out, _ = run(f"c01tn_{cand}_{p}_{T}_{v}_s{seed}", p, "\n".join(b + [".control", "option reltol=1e-5", f"tran 0.25p {tm + 2e-12} 0 0.5p", *m, ".endc", ".end"]))
    r = meas(out)
    return dict(seed=seed, mz=r["mz"], mr=r["mr"], d=[r[f"mk{k}"] for k in range(NCOPY)], cal=[r[f"ck{k}"] for k in range(NCOPY)])

if __name__ == "__main__":
    cand = "huge"
    c = next(x for x in CC.CORN if ckey(x) == sys.argv[1])
    nseed = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    C.VOBS = VOBS
    tobs = C.timing(cand, c)["td3"]                                          # 20 uV input gives VOBS here
    ltv = C.isf(cand, c, tobs)                                               # the LTV number at the same observation time
    S, (p, T, v) = C.CAND[cand], c
    vec = [f"@m.x{d}z.m{DEV[d][2]}[{q}]" for d in ("ia", "na", "pa", "rx", "ron") for q in ("gm", "gds")]
    tm = C.T0 + C.EDGE / 2 + tobs
    out, dd = run(f"c01tn_{cand}_{p}_{T}_{v}_g", p, "\n".join(C.clocks(v, 1) + [f".temp {T}"] + C.comparator("z", S, v, 0.0) + [".control", "option reltol=1e-6", "save all " + " ".join(vec), f"tran 0.25p {tm + 2e-12} 0 0.5p", "wrdata g.txt " + " ".join(vec), ".endc", ".end"]))
    g = np.loadtxt(dd / "g.txt")
    tt, cols = g[:, 0], g[:, 1::2]
    kT, ts, env = prim.K * (273.15 + T), np.arange(0.0, tm + 3e-12, DT), {}
    for i, d in enumerate(("ia", "na", "pa", "rx", "ron")):
        gm, gds = np.abs(np.interp(ts, tt, cols[:, 2 * i])), np.abs(np.interp(ts, tt, cols[:, 2 * i + 1]))
        env[d] = np.sqrt(2 * kT * (np.maximum(gm, gds) * C.GAMMA[DEV[d][2]] if DEV[d][3] else gds) / DT)
    with ThreadPoolExecutor(3) as ex:
        R = list(ex.map(lambda s: run_one(cand, c, tobs, s, ts, env), range(1, nseed + 1)))
    G = np.mean([(r["mr"] - r["mz"]) / C.VREF for r in R])
    d = np.concatenate([np.array(r["d"]) - r["mz"] for r in R])
    cal = np.concatenate([r["cal"] for r in R])
    sig, n = float(d.std(ddof=1) / abs(G)), d.size
    cal_exp = 1e-6 * math.sqrt(DT * tm) / 1e-12
    res = dict(corner=ckey(c), cand=cand, vobs=VOBS, t_obs=tobs, gain=float(G), gain_ltv_run=ltv["gain"], dt=DT, copies_per_deck=NCOPY, n=int(n), sigma_mc=sig, sigma_mc_se=sig / math.sqrt(2 * (n - 1)),
               sigma_ltv_same_tobs=ltv["sigma_n"], ltv_parts=ltv["parts"], out_rms_V=float(d.std(ddof=1)), out_mean_V=float(d.mean()), cal_sigma_V=float(cal.std(ddof=1)), cal_expected_V=cal_exp,
               per_seed=[float((np.array(r["d"]) - r["mz"]).std(ddof=1) / abs(G)) for r in R])
    std = json.load(open(HERE / "results/c01/cmp_huge.json"))
    res["sigma_ltv_tobs_20mV"] = next(r["sigma_n"] for r in std if r["corner"] == ckey(c))
    json.dump(res, open(HERE / f"results/c01/tnoise_{ckey(c).replace('/', '_')}.json", "w"), indent=1)
    print(f"{ckey(c)}: Monte Carlo {sig * 1e6:.0f} +- {res['sigma_mc_se'] * 1e6:.0f} uV (n {n}, per seed {[round(x * 1e6) for x in res['per_seed']]}); LTV at the same observation time {ltv['sigma_n'] * 1e6:.0f} uV; LTV at the 20 mV point {res['sigma_ltv_tobs_20mV'] * 1e6:.0f} uV;"
          f" gain {G:.1f} (LTV run {ltv['gain']:.1f}), output rms {res['out_rms_V'] * 1e3:.1f} mV; white-source calibration {res['cal_sigma_V'] * 1e6:.1f} uV against {cal_exp * 1e6:.1f} expected")
