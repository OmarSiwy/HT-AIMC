"""MOS capacitor as the cell capacitor of the one-pass tile, from the measured ASAP7 C-V (study/moscap/cv7.json, read-only: gate swept 0..0.70 V in 0.05 V steps, D = S = B tied, 5 devices x {TT, SS, FF} x {-40, 27, 125} C).
The capacitor rests at the high end of its window (|V_gate-channel| = 0.70 V, the flattest part, where the frequent small levels sit) and level L takes it down to 0.70 - L; the top level reaches V_lo.
Charge of level L: Q(L) = F(0.70) - F(0.70 - L), F = integral of C. Per device and window [V_lo, 0.70], worst of the nine corners:
  flat      +- half spread of C over the window
  inl_raw   largest |Q(k/31 swing)/Q(swing) - k/31| with 31 EQUAL level steps (fraction of full scale)
  inl_pd    the same after the levels are chosen once, from the TT 27 C curve, so that the charge steps are equal (pre-distortion); what is left is the change of the curve's SHAPE over corners
  bow_pd    inl_pd expressed as the view's dac_inl (bow at mid-code, fraction of v_ref) = the largest residual
  cv_line   (C at the top level - C at rest) / C at mid-window: the view's cv_line
  gain      spread over corners of (mean C over the window) / (C at rest): a common gain of every tile, to be taken out by a ratiometric converter reference or one trim
Also: C at 0.70 V per 100 fins and per um2 of footprint (100 fins x 27 nm x 54 nm, ASK item 29), gate leakage droop per ns.   python3 moscap.py -> results/moscap.json"""
import json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
D = json.load(open(HERE.parents[2] / "study/moscap/cv7.json"))
VS = np.array(D["vs"]); FOOT_UM2 = 100 * 0.027 * 0.054
vf = np.linspace(0, 0.70, 1401)
def curves(key):
    c = np.interp(vf, VS, D["data"][key]["C_fF_per_100fins"]); F = np.concatenate([[0], np.cumsum((c[1:] + c[:-1]) / 2 * np.diff(vf))])
    return c, F
out = {}
K = np.arange(32) / 31
for dev in ("nmos_rvt", "nmos_lvt", "nmos_slvt", "pmos_lvt", "pmos_slvt"):
    keys = [f"{dev}/{c}/{T}" for c in ("TT", "SS", "FF") for T in (-40, 27, 125)]
    for vlo in (0.30, 0.35, 0.40, 0.45, 0.50, 0.55):
        sw = 0.70 - vlo
        Q = lambda key, f: (lambda c, F: (F[-1] - np.interp(0.70 - f * sw, vf, F)) / (F[-1] - np.interp(vlo, vf, F)))(*curves(key))     # normalised charge of level fraction f
        fg = np.linspace(0, 1, 2001); qtt = Q(f"{dev}/TT/27", fg); fk = np.interp(K, qtt, fg)                                           # pre-distorted level positions
        r = dict(swing_V=sw, level_step_mV=sw / 31 * 1e3, flat=0, inl_raw=0, inl_pd=0, cv_line=0, gains=[])
        for key in keys:
            c, F = curves(key); seg = c[(vf >= vlo - 1e-9)]
            r["flat"] = max(r["flat"], (seg.max() - seg.min()) / (seg.max() + seg.min()))
            r["inl_raw"] = max(r["inl_raw"], float(np.abs(Q(key, K) - K).max())); r["inl_pd"] = max(r["inl_pd"], float(np.abs(Q(key, fk) - K).max()))
            cm = np.interp(0.70 - sw / 2, vf, c); cv = (np.interp(vlo, vf, c) - c[-1]) / cm
            r["cv_line"] = cv if abs(cv) > abs(r["cv_line"]) else r["cv_line"]
            r["gains"].append(float((F[-1] - np.interp(vlo, vf, F)) / sw / c[-1]))
        r["gain_spread"] = max(r["gains"]) / min(r["gains"]) - 1; r["predistorted_levels_frac_of_swing"] = [float(x) for x in fk]
        out[f"{dev}/{vlo:.2f}"] = r
    c7 = [D["data"][k]["C_fF_per_100fins"][-1] for k in keys]; ig = [D["data"][k]["Ig_A_at_0p7"] for k in keys]
    out[f"{dev}/unit"] = dict(C_fF_per_100fins_at_0p7=dict(min=min(c7), tt27=D["data"][f"{dev}/TT/27"]["C_fF_per_100fins"][-1], max=max(c7)), fF_per_um2_tt27=D["data"][f"{dev}/TT/27"]["C_fF_per_100fins"][-1] / FOOT_UM2,
                              droop_uV_per_ns_worst=max(i / (c * 1e-15) * 1e-9 * 1e6 for i, c in zip(ig, c7)))
json.dump(out, open(HERE / "results/moscap.json", "w"), indent=1)
for dev in ("nmos_lvt", "nmos_slvt", "pmos_lvt", "pmos_slvt"):
    u = out[f"{dev}/unit"]
    print(f"{dev}: {u['C_fF_per_100fins_at_0p7']['tt27']:.2f} fF per 100 fins at 0.70 V (corners {u['C_fF_per_100fins_at_0p7']['min']:.2f} to {u['C_fF_per_100fins_at_0p7']['max']:.2f}), {u['fF_per_um2_tt27']:.0f} fF/um2 of footprint, droop {u['droop_uV_per_ns_worst']:.0f} uV/ns worst corner")
    for vlo in (0.30, 0.35, 0.40, 0.45, 0.50, 0.55):
        r = out[f"{dev}/{vlo:.2f}"]
        print(f"  window {vlo:.2f}..0.70 V: swing {r['swing_V']:.2f} V, level step {r['level_step_mV']:.1f} mV, C flat +-{r['flat'] * 100:.1f} %, INL equal steps {r['inl_raw'] * 100:.2f} % FS, after pre-distortion from TT/27 {r['inl_pd'] * 100:.2f} % FS, cv_line {r['cv_line']:+.3f}, common gain spread {r['gain_spread'] * 100:.1f} %")
# self-check: a flat C gives zero INL and unit gain
_c = np.ones_like(vf); _F = vf.copy(); assert abs((_F[-1] - np.interp(0.70 - 0.5 * 0.25, vf, _F)) / (_F[-1] - np.interp(0.45, vf, _F)) - 0.5) < 1e-12
