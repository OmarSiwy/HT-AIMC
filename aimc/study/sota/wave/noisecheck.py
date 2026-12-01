"""Independent check of the sampler noise number of stage.py smpn (.noise, frequency domain): a time-domain Monte Carlo in numpy of the same two-capacitor network (line side C_L, held node C_h,
the sampler as its simulated on-resistance with white noise 4kTR), exact update of the difference voltage per step (Ornstein-Uhlenbeck), then the opening instant sampled.
Checks the integration and the partition formula, not the transistor's noise model. (The ngspice trnoise run of stage.py smpt stopped with 'timestep too small': second occurrence of that
error in this directory, so no workaround was tried.) -> results/noisecheck.json"""
import json, math
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
K, out = 1.380649e-23, []
for r in json.load(open(HERE / "results/smpn.json")):
    T = 273.15 + float(r["corner"].split("/")[1])
    cL, ch, R = r["c_line_side_F"], r["c_hold_F"], r["ron_ohm"]
    cs = cL * ch / (cL + ch); tau = R * cs; dt = tau / 20
    rng = np.random.default_rng(1); a = math.exp(-dt / tau); s = math.sqrt(K * T / cs * (1 - a * a))
    n, vd = 400000, 0.0; v = np.empty(n)
    w = rng.standard_normal(n)
    for i in range(n):
        vd = a * vd + s * w[i]; v[i] = vd
    vh = v[2000::200] * cL / (cL + ch)                       # held-node share of the difference mode, one sample per 10 time constants
    mc = float(vh.std(ddof=1))
    out.append(dict(corner=r["corner"], mc_V=mc, mc_se_V=mc / math.sqrt(2 * (len(vh) - 1)), analytic_V=r["analytic_V"], ngspice_noise_V=r["sigma_noise_V"], ratio_ngspice_to_analytic=r["sigma_noise_V"] / r["analytic_V"]))
    print(f"{r['corner']:12s} time-domain MC {mc * 1e6:.0f} +- {out[-1]['mc_se_V'] * 1e6:.0f} uV, analytic {r['analytic_V'] * 1e6:.0f} uV, ngspice .noise with the kit transistor {r['sigma_noise_V'] * 1e6:.0f} uV")
json.dump(out, open(HERE / "results/noisecheck.json", "w"), indent=1)
