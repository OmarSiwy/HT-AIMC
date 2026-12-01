"""Architecture of the one-pass tile as expressions, inputs named; evaluated on sky130 as a check against c01 and on ASAP7 only with inputs that have a source.
  P        = ceil((b - 1) / q)                      passes per word of b bits (sign + magnitude), q magnitude bits per pass (c01: q = 3; one pass: q = 5)
  levels   = 2^q - 1 above the rest level;  step = V_top / (2^q - 1);  v_ref = V_top 2^q / (2^q - 1)   (V_top = top level above rest: what the kit limits)
  C_line   = NR (WMAX c_u + c_tp) = NR c_u (WMAX + r),  r = c_tp / c_u (line wire, converter input and sampler per row, over the unit)
  v_u      = V_top c_u / ((2^q - 1) C_line) = V_top / ((2^q - 1) NR (WMAX + r))        volts on the line per LSB of the word times one weight unit
  N        = sqrt(sigma_cmp^2 + 2 k T / C_line) / v_u  <=  N_max(NR) = 6.5 sqrt(NR / 64)   (arch_sweep.py noise1 and nr; 8-bit converter, 3 % units, offset 1.8 LSB, range = power of two, +-4 sigma)
  V_n      = N_max v_u = 6.5 V_top / (8 sqrt(NR) (2^q - 1) (WMAX + r))                  allowed conversion noise in volts: falls as 1 / sqrt(NR), not 1 / NR
  C_line  >= 2 k T / (s V_n^2),  sigma_cmp <= sqrt(1 - s) V_n                           s = share of the noise power given to kT/C (line + dummy line)
  line excursion = +-128 YLSB v_u, YLSB in {4, 8, 16, 32} LSB at 64 rows (results/sweep_ref.json), taken as sqrt(NR / 64) of that elsewhere; it must fit inside the capacitor's window next to V_top
  t_iss    = max(t_dac + t_sh, nbit t_bit / n_il);   A = 2 K N / (P t_iss);   B = A / area
  area     = (K / NR)(N / NC) [NR NC (a_cell_logic + g WMAX c_u / rho_cap) + NR ((2^q - 1) a_sw + a_dec(q)) + NC n_il a_conv(sigma_cmp) + a_ref + NC (a_range + a_blockadd)]   g = 0 if the capacitor sits over the logic (sky130 MIM), 1 if it is a device (MOS)
  I_ref    = 2 NR (1 - p0) C_rw V_top E[k] / ((2^q - 1) t_iss) average, C_rw = NC (c_wire + WMAX c_u) + junctions;  class A: I = n_tau C_bus / (t_settle gm/Id)   (charge_static's formula, n_tau = 9 ln 2)
python3 cost.py -> results/cost.json"""
import json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
KB, T = 1.380649e-23, 398.15
def need(v_top, nr, r, q=5, wmax=7, s=0.25, nmax64=6.5):
    vu = v_top / ((2 ** q - 1) * nr * (wmax + r)); vn = nmax64 * math.sqrt(nr / 64) * vu
    cl = 2 * KB * T / (s * vn * vn)
    return dict(v_top=v_top, nr=nr, r=r, step_mV=v_top / (2 ** q - 1) * 1e3, v_u_uV=vu * 1e6, v_noise_max_uV=vn * 1e6, sigma_cmp_max_uV=math.sqrt(1 - s) * vn * 1e6, c_line_min_pF=cl * 1e12, c_u_min_fF=cl / (nr * (wmax + r)) * 1e15,
                line_excursion_frac_of_v_top={y: 128 * y * math.sqrt(nr / 64) * vu / v_top for y in (16, 32)})       # range 16 (most tiles) and 32 (largest) at 64 rows, scaled as sqrt(NR)
# sky130 check: c01p at sf/125/1.62 (charge_static's c_u, c_tp), top level 0.4 VDD
cs = json.load(open(HERE.parents[2] / "study/charge_static/params.json"))["views"]["c01_tall_seg"]["corners"]["sf/125/1.62"]["params"]
r130 = cs["c_tp"] / cs["c_u"]; x = need(0.4 * 1.62, 64, r130)
assert abs(x["v_u_uV"] - 36.1) < 0.05, x                                                   # arch_sweep.py prints 36.1 uV
n_ref = math.hypot(198e-6, math.sqrt(2 * KB * T / (64 * (7 * cs["c_u"] + cs["c_tp"])))) / (x["v_u_uV"] * 1e-6); assert abs(n_ref - 5.96) < 0.01
occ = json.load(open(HERE / "results/acc_sf_125_1.62_hn40.json"))["1pass, 31 buffers x 1 mA"]["rows_per_level_mean"]
p0 = 1 - sum(occ) / 64; ek = sum((k + 1) * n for k, n in enumerate(occ)) / sum(occ)
# ASAP7: only the capacitor has a source (study/moscap/cv7.json through moscap.py: pmos_slvt, worst of nine corners). r is NOT known there: two values ASSUMED.
mos = json.load(open(HERE / "results/moscap.json")); dens = mos["pmos_slvt/unit"]["fF_per_um2_tt27"]; per100 = mos["pmos_slvt/unit"]["C_fF_per_100fins_at_0p7"]["tt27"]
out = dict(sky130_check=x, noise_ref_lsb=n_ref, zero_codes_share=p0, mean_level_of_nonzero_codes=ek, asap7=[])
print(f"sky130 check: v_u {x['v_u_uV']:.1f} uV, allowed noise {x['v_noise_max_uV']:.0f} uV (hn40 + kT/C = {n_ref * x['v_u_uV']:.0f} uV), r = {r130:.2f}; codes: {p0 * 100:.0f} % zero, mean nonzero level {ek:.1f} of 31")
for vt in (0.20, 0.25, 0.30, 0.35):
    w = mos[f"pmos_slvt/{0.70 - vt:.2f}"]
    for nr in (16, 32, 64):
        for r in (0.5, 2.0):
            y = need(vt, nr, r); y.update(inl_equal_steps=w["inl_raw"], inl_predistorted=w["inl_pd"], cv_line=w["cv_line"], gain_spread=w["gain_spread"], fins_per_unit=y["c_u_min_fF"] / per100 * 100,
                                          cell_cap_um2=7 * y["c_u_min_fF"] / dens, cap_mm2_256x256=65536 * 1.25 * 7 * y["c_u_min_fF"] / dens * 1e-6)
            out["asap7"].append(y)
            print(f"ASAP7 pmos_slvt window {0.70 - vt:.2f}..0.70 V: V_top {vt:.2f} V, step {y['step_mV']:.1f} mV, NR {nr:2d}, r {r}: v_u {y['v_u_uV']:5.1f} uV, noise <= {y['v_noise_max_uV']:4.0f} uV (comparator <= {y['sigma_cmp_max_uV']:4.0f}), "
                  f"C_line >= {y['c_line_min_pF']:5.2f} pF, unit >= {y['c_u_min_fF']:5.2f} fF = {y['fins_per_unit']:4.0f} fins, {y['cell_cap_um2']:.2f} um2 per cell, {y['cap_mm2_256x256']:.3f} mm2 for 256 x 256 with dummy lines; line excursion {y['line_excursion_frac_of_v_top'][16] * 100:.0f} % of V_top (largest range {y['line_excursion_frac_of_v_top'][32] * 100:.0f} %)")
json.dump(out, open(HERE / "results/cost.json", "w"), indent=1)
