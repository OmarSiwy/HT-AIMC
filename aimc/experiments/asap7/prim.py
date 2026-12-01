"""Kit-independent design primitives. Card and table values in, numbers out; no process constants here.

Units are SI unless an argument name says otherwise (W, L in um where noted: card sizes are in um).
Every docstring states the equation and where it comes from.
"""
import math

K = 1.380649e-23


def latch_tau(G_S, C0_F, C_load_F):
    """tau = (C0 + CL)/G. Regeneration time constant of a cross-coupled pair; linearised small-signal
    (B. Razavi, "The StrongARM Latch", IEEE SSC Mag. 7(2) 2015, doi 10.1109/MSSC.2015.2418155). G and C0 come
    from the card (minimum pair), scale both by W/W0 for a wider pair."""
    return (C0_F + C_load_F) / G_S


def regen_time(tau, v_end, v_start):
    """t = tau ln(v_end/v_start): time to regenerate from v_start to v_end in exponential growth. Same source.
    Assumes constant tau and no loss of overdrive; poor when the latch common mode sits near V_T (card.checks latch_regen_ss)."""
    assert 0 < v_start < v_end
    return tau * math.log(v_end / v_start)


def bits_to_overdrive(v_fs, n_bits):
    """LSB of an n-bit full-scale range: V_FS / 2^n; the overdrive a decision must resolve is half of it (arithmetic)."""
    return v_fs / 2 ** n_bits / 2


def settle_time(r_ohm, c_farad, n_bits):
    """t = (N+1) ln2 R C: first-order settling to half an LSB of N bits (v_err = 2^-(N+1)). Single pole, arithmetic.
    R_on must be nearly constant along the step: small steps only (card.checks switch_settle_*, card.validity)."""
    return (n_bits + 1) * math.log(2) * r_ohm * c_farad


def settle_time_curve(v_grid, r_grid, c_farad, v0, v1, n_bits, steps=2000):
    """t = C * integral of R(v) d ln|v1 - v| from v0 to within |v1-v0| 2^-(N+1) of v1: a step large enough that R_on changes along it.
    From C dv/dt = (v1 - v)/R(v). R is the card's V_DS = 0 curve at the node voltage, interpolated in log R, so velocity saturation and
    the V_DS of the real swing are not in it."""
    tot, u0 = math.log(2) * (n_bits + 1), abs(v1 - v0)
    def r(v):
        i = max(1, min(len(v_grid) - 1, next((k for k, g in enumerate(v_grid) if g >= v), len(v_grid) - 1)))
        f = (v - v_grid[i - 1]) / (v_grid[i] - v_grid[i - 1])
        return math.exp((1 - f) * math.log(r_grid[i - 1]) + f * math.log(r_grid[i]))
    sgn = 1 if v1 > v0 else -1
    return c_farad * tot / steps * sum(r(v1 - sgn * u0 * math.exp(-tot * (k + 0.5) / steps)) for k in range(steps))


def ktc_vrms(c_farad, t_k=300.15):
    """sigma = sqrt(kT/C): thermal noise of a sampled capacitor (Johnson-Nyquist; e.g. Razavi, "Design of Analog CMOS ICs", 2nd ed., ch. 13)."""
    return math.sqrt(K * t_k / c_farad)


def ktc_cap(sigma_v, t_k=300.15):
    """C = kT/sigma^2: smallest C with a sampled-noise sigma (inverse of ktc_vrms). Multiply sigma for a differential pair yourself."""
    return K * t_k / sigma_v ** 2


def comparator_noise(gm_id, gamma, c_int, v_cm_discharge, t_k=300.15):
    """Input-referred noise of an integrating input pair: v^2 = 4 k T gamma (I_D/g_m)/(C dV) with I_D/g_m = 1/gm_id.
    Derivation: integrating time T = C dV / I_D, output noise per side 2kT gamma gm T/C^2 (one-sided 4kT gamma gm, half for a ramp),
    two sides, divided by (gm T/C)^2. See van Elzakker et al., JSSC 45(5) 2010, doi 10.1109/JSSC.2010.2043893 (dynamic comparator
    integration), noise model: Nuzzo et al., TCAS-I 55(6) 2008, doi 10.1109/TCSI.2008.917991. gamma from card.gamma; C in F per branch,
    dV discharge in V before the latch takes over."""
    return math.sqrt(4 * K * t_k * gamma / (gm_id * c_int * v_cm_discharge))


def offset_sigma(avt_pair_Vum, abeta_pair_um, w_um, l_um, gm_id):
    """sigma(V_os) of a matched pair: sqrt(A_VT^2/WL + (A_beta/(gm/Id))^2/WL). A_VT, A_beta are pair (Pelgrom) values, gm/Id in 1/V.
    M. Pelgrom et al., JSSC 24(5) 1989, doi 10.1109/JSSC.1989.572629; P. Kinget, JSSC 40(6) 2005, doi 10.1109/JSSC.2005.848021."""
    wl = w_um * l_um
    return math.sqrt(avt_pair_Vum ** 2 / wl + (abeta_pair_um / gm_id) ** 2 / wl)


def avt_at(mismatch_dev, w_um, l_um):
    """Per-size A_VT/A_beta: card sizes entry nearest in log(W/L) and log(L) (kit models are micro-binned and slopes differ by bin, so
    the size is needed, not one global number). Returns single-device and pair (x sqrt2) values. Uses only the card."""
    s = min(mismatch_dev["sizes"].values(), key=lambda z: abs(math.log(z["w_um"] / w_um)) + abs(math.log(z["l_um"] / l_um)))
    r2 = math.sqrt(2)
    return {"avt_single_Vum": s["avt_single_Vum"], "avt_pair_Vum": s["avt_single_Vum"] * r2, "abeta_single_um": s["abeta_single_um"],
            "abeta_pair_um": s["abeta_single_um"] * r2, "size": f"{s['w_um']}x{s['l_um']}"}


def cap_for_match(k_c_rel_sqrtum, density_F_um2, sigma_rel, w_um=None):
    """Capacitor area from matching: A = (k_c/sigma)^2, C = density * A. k_c = sigma(dC/C) sqrt(A) of ONE capacitor (card). Returns (C_F, area_um2)."""
    a = (k_c_rel_sqrtum / sigma_rel) ** 2
    return density_F_um2 * a, a


def fo_delay(tp_fo2, tp_fo4, h):
    """Stage delay vs fanout h: tp(h) = tp(4) + (h-4)(tp(4) - tp(2))/2. Linear fit of two card points (logical-effort g h + p with p, g
    from measured FO2 and FO4: Sutherland, Sproull, Harris, "Logical Effort", Morgan Kaufmann 1999)."""
    return tp_fo4 + (h - 4) * (tp_fo4 - tp_fo2) / 2


def wire_delay(r_per_um, c_per_um, len_um, r_drv=0.0, c_load=0.0):
    """50 % delay of a distributed line driven by R_drv, C_load at the end: 0.38 R C + 0.69 (R_drv C_w + R_drv C_L + R_w C_L).
    H. B. Bakoglu, "Circuits, Interconnections and Packaging for VLSI", Addison-Wesley 1990 (Elmore with the 0.38 distributed coefficient)."""
    Rw, Cw = r_per_um * len_um, c_per_um * len_um
    return 0.38 * Rw * Cw + 0.69 * (r_drv * (Cw + c_load) + Rw * c_load)


def device_area(w_um, l_um, pitch_x_um, gate_overhang_um, sd_ext_um, diff_space_um, poly_space_um):
    """Footprint of one contacted device: x = L + 2 sd_ext + diff_space (um), y = W + 2*gate_overhang + poly_space. Uses card.rules. Not a layout."""
    return (l_um + 2 * sd_ext_um + diff_space_um) * (w_um + 2 * gate_overhang_um + poly_space_um)


def array_area(n_w, n_h, pitch_w_um, pitch_h_um):
    """Area of an n_w x n_h array of identical cells: n_w n_h pitch_w pitch_h (arithmetic)."""
    return n_w * n_h * pitch_w_um * pitch_h_um


if __name__ == "__main__":
    import sys
    # identities that a wrong equation would break
    assert abs(settle_time(1e3, 1e-13, 8) / (9 * math.log(2) * 1e-10) - 1) < 1e-12
    assert abs(settle_time_curve([0, 1], [1e3, 1e3], 1e-13, 0.2, 0.7, 8) / settle_time(1e3, 1e-13, 8) - 1) < 1e-9
    assert abs(regen_time(10e-12, 0.9, 0.9 / math.e) - 10e-12) < 1e-20
    assert abs(ktc_cap(ktc_vrms(50e-15)) / 50e-15 - 1) < 1e-12
    assert abs(offset_sigma(5e-3, 0.0, 1.0, 1.0, 10) - 5e-3) < 1e-12
    assert abs(fo_delay(10e-12, 20e-12, 4) - 20e-12) < 1e-20 and abs(fo_delay(10e-12, 20e-12, 2) - 10e-12) < 1e-20
    assert abs(cap_for_match(0.01, 2e-15, 0.001)[1] - 100) < 1e-9
    assert abs(wire_delay(1e-3, 1e-15, 1000) - 0.38 * 1.0 * 1e-12) < 1e-20
    assert abs(latch_tau(1e-4, 1e-15, 1e-15) - 2e-11) < 1e-20
    assert 0 < comparator_noise(15, 1.0, 20e-15, 0.5) < 5e-3
    assert abs(bits_to_overdrive(1.0, 8) - 1 / 512) < 1e-15
    print("prim self-check ok")
