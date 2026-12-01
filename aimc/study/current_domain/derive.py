"""Current-domain family: card in, tile parameters out.  python3 derive.py [KITDIR]   (no argument: flow/kit/sky130A; writes params.json, runs the self-check)

Kit numbers come from KITDIR/card.json, KITDIR/*.glut and sim_data.json (sim.py: this kit's own decks, see there). Everything else is in
CHOICE (a design decision of this family) or ASSUMED (no kit or paper basis: the verifier's list). No other number may appear in a formula
except physical constants, unit prefixes and the counts of the view (NR, NC, WMAX, XMAX).

Realisation (a CHANGE from every view but a09): the kit has no RRAM, PCM or MTJ and no analog SONOS level, so
 xbar views (a01 a02 a03 n02 n05 n06) and a06, a07: weight magnitude in SRAM, 7 equal triode nfet legs (transistor as resistor), the gates static;
 a04: 7 equal weak-inversion nfet current sources, gates switched by SRAM; a09: 2T gain cell, the view's own device.
"""
import json, math, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parents[1] / "flow"))
import prim
from prim import K
Q = 1.602176634e-19                                # C (SI)

NR, NC, WMAX, XMAX = 16, 4, 7, 15                  # lib/aimc_defs.vh, format A
SECT, TEMPS, VDDS = ["tt", "ss", "ff", "sf", "fs"], [-40, 27, 125], [1.62, 1.8, 1.95, 1.98]

CHOICE = dict(
    w_cell=0.42, leg_per_weight=14, l_sub=1.0, gmid_sub=20.0,      # um; triode leg, weak-inversion leg and its gm/Id
    v_rd=0.2, v_cm=0.4,                                     # V, sim.py ran the cell at these
    v_fs=0.8,                                               # V, converter full scale (256 LSB)
    nbit=8,                                                 # 8-bit output codes on a +-4 sigma range (floor.md YLSB rule)
    meta_frac=0.01,                                         # metastability error power allowed, fraction of LSB^2/12
    fc_gain_div=3,                                          # folded-cascode A0 = gain_p(L .15) * gain_n(L .5) / this (ASSUMED estimate, not simulated)
    i_ota_min=200e-6, k_ota=1.5, gmid_ota=10.0, l_ota=0.15, # A, ratio to the half-full-scale current at tt, 1/V, um: TIA input pair
    w_line=1.0,                                             # um, row and column line width (met3)
    fo4_logic=3, fo4_dec=3,                                 # FO4 per SAR bit of logic, FO4 of row decode
    trim_bits=5,                                            # comparator offset trim DAC
    w_cdac_sw=2.0, n_cdac=32,                               # um, CDAC switch; unit count of a 4+4 split array
    w_in=4.0, l_in=0.15, gmid_in=10.0,                      # um, um, 1/V: comparator input pair (as simulated in sim.py comp)
    ylsb_ship=4.0,                                          # product units, shipped output LSB at NR 16 (floor.md YLSB_ship)
    w_acc=0.42, w_rd=1.0, l_rd=0.5,                         # um, gain cell write and read device
    dv_droop=1e-3,                                          # V of storage-node droop allowed per refresh period
    p_be_fast=1e-2,                                         # n06: unresolved-decision probability per conversion accepted in the fast pass (the checksum retries)
    gmid_rd=10.0, gmid_casc=10.0, l_casc=0.5, gmid_kvt=15.0, # 1/V, 1/V, um, 1/V: gain-cell read device, cascode, kvt index
    n_grp=4, e_conv_x=1.0, inl_form=0.5, cdac_unit_um2=1.0,  # n05 groups; n02 ADC energy factor; CDAC INL = inl_form sigma_u sqrt(2^N) (upper form); unit area
    w_tail=8, w_latch_n=4, w_latch_p=2,                     # um, the StrongARM as simulated in sim.py comp
    plate_space_um=1.2,                                     # um, klayout capm.2b, 2b_a (sky130A_mr.drc:810-822): plates with their own driven bottom plate
    l_band=1.10,                                            # PLAN: 10 % throughput band
    sig_rf=0.005, n_ring=3, l_sub_w=1.0, l_string=0.5, r_ratio=2.5, v_pre=0.2)  # ring stages; um weak-inversion leg width; um string leg length; R_H/R_L; V string precharge
ASSUMED = dict(
    c_sn_par="storage node capacitance is the read device's gate only (no drawn capacitor)",
    tracking="global cell-conductance drift with T and VDD is removed by a ratiometric row reference; only the residual bow is charged",
    col_gain="per-column gain error from finite OTA gain times the column's static conductance is calibrated once",
    tcomp=0.9, a_cco=0.01, sigma_os_cco=0.2, cco_area_um2=400.0, # view or scale.py values, no kit basis (a04, a03)
    nu_rest="sigma_wr, t_tdc, t_chk, rest of readout periphery",
    e_digital=5e-15)                                        # J, e_sa of the views (floor.md ASSUMED)
card = None; KIT = None; SIM = None
TN = lambda t: {-40: "m40", 27: "27", 125: "125"}[t]
_lut = {}


def lut(dev, c):
    import gmidw
    k = (dev, c[0], c[1])
    if k not in _lut:
        _lut[k] = gmidw.Lut.load(KIT / f"{dev}.{c[0]}.{TN(c[1])}.glut")
    return _lut[k]


def at_v(table, v):
    """Card tables hold VDD 1.62, 1.8, 1.98. 1.95 is interpolated in log between 1.8 and 1.98."""
    f = lambda x: table[f"{x:g}"]
    if f"{v:g}" in table:
        return f(v)
    a, b, w = f(1.8), f(1.98), (v - 1.8) / (1.98 - 1.8)
    mix = lambda p, q: {k: mix(p[k], q[k]) for k in p} if isinstance(p, dict) else [mix(x, y) for x, y in zip(p, q)] if isinstance(p, list) \
        else math.exp((1 - w) * math.log(p) + w * math.log(q)) if isinstance(p, float) and p > 0 and q > 0 else p
    return mix(a, b)


def kT(c):
    return K * (c[1] + 273.15)


def fo4(c, h=4, fam="lvt"):
    q = at_v(card["logic"][fam]["fo"][c[0]][TN(c[1])], c[2])
    return prim.fo_delay(q["tp_fo2"], q["tp_fo4"], h) * (1 + card["checks"]["inv_chain_fo8"]["error"])   # ASK 8: card FO4 3 to 7 % fast


# ------------------------------------------------------------------ cell
L_CELL = [None]                                     # um, set by main(): the swept length with the smallest a01 t_iss at ss/-40/1.62


def leg(c):
    return SIM["cap"][c[0]][str(c[1])][f"{c[2]:g}"][str(L_CELL[0])]


def g_unit(c):
    """Secant conductance of one triode leg at full row voltage (sim.py cell)."""
    i = SIM["cell"][c[0]][str(c[1])][f"{c[2]:g}"][str(L_CELL[0])]
    return i[-1] / CHOICE["v_rd"]


def bow(c):
    i = SIM["cell"][c[0]][str(c[1])][f"{c[2]:g}"][str(L_CELL[0])]
    return i[len(i) // 2] / i[-1] - 0.5


def sigma_unit(c):
    """sigma(G)/G of one leg, kit Monte Carlo (sim.py mc, VDD 1.62: smallest overdrive). sf, fs have no _mm run here: the larger of tt, ss, ff."""
    f = lambda s: SIM["mc"][s + "_mm"][str(c[1])][str(L_CELL[0])]["sigma_rel"]
    return f(c[0]) if c[0] in ("tt", "ss", "ff") else max(f(s) for s in ("tt", "ss", "ff"))


def kw():
    """sigma of a |w|-unit group over the view's per-device sigma, w uniform on 1..WMAX: sqrt(sum w / sum w^2)."""
    r = range(1, WMAX + 1)
    return math.sqrt(sum(r) / sum(w * w for w in r))


# ------------------------------------------------------------------ geometry (card rules)
def fp(w, l):
    r = card["rules"]
    return prim.device_area(w, l, 0, r["poly_overhang_of_gate"]["value"], r["sd_extension_end"]["value"], r["diff_space"]["value"], r["poly_space_min"]["value"])


def area_cell(leg_w, leg_l, n_leg=None, n_sram=4, n_extra=6):
    m = card["rules"]["min_transistor_footprint"]["value"]
    n_leg = n_leg or CHOICE["leg_per_weight"]          # 7 per polarity; leg gate = weight bit AND sign, n_extra 2-input gates of 4 devices
    d = dict(legs=n_leg * fp(leg_w, leg_l), sram=n_sram * 6 * m, select=n_extra * 4 * m)
    return dict(d, total=sum(d.values()))


def pitch(a):
    return math.sqrt(a)


def wire_rc(len_um, w_um, m="met3"):
    x = card["wires"][m]
    return x["rsheet_ohm_sq"]["value"] * len_um / w_um, \
        (x["c_area_aF_um2"]["value"] * w_um + x["magic_dense"]["c_total_aF_per_um"] - x["c_area_aF_um2"]["value"] * x["wmin_um"]["value"]) * len_um * 1e-18


def c_drain(c, w, dev="nfet_01v8"):
    """Junction plus overlap of one off drain, reverse bias 0 (largest), F."""
    q = card["switch"][dev]["caps_by_corner"][c[0]]["0"]
    return q["c_drain_fixed_w"] * w + q["cgd_off_w"] * w


# ------------------------------------------------------------------ converter
def comp(c, key):
    return SIM["comp"][c[0]][str(c[1])][f"{c[2]:g}"][key]


def t_dec(c, dv, key):
    """Decision time of the simulated StrongARM at overdrive dv: log-linear between the simulated overdrives, last slope beyond them."""
    r = comp(c, key); o, t = r["over_V"], r["t_dec_s"]
    assert all(x is not None for x in t), (c, key, "a decision did not finish in the window")
    if dv >= o[0]:
        return t[0]
    i = next((k for k in range(len(o) - 1) if o[k + 1] <= dv), len(o) - 2)
    return t[i] + (t[i + 1] - t[i]) * math.log(o[i] / dv) / math.log(o[i] / o[i + 1])


def t_reset(c, key):
    return max(comp(c, key)["t_rst_s"])


def p_meta(nbit=None):
    """Largest probability of an unresolved decision per bit: error power sum_k p 4^k <= meta_frac LSB^2/12."""
    n = nbit or CHOICE["nbit"]
    return CHOICE["meta_frac"] / 12 / sum(4.0 ** k for k in range(n))


def dv_meta(p):
    return p * CHOICE["v_fs"] / 2                  # P(|dV| < d) = 2 d / V_FS, dV uniform over the range


def t_cdac(c):
    """MSB half of the CDAC, full swing, simulated (sim.py cdac): a large step, so neither settle_time nor settle_time_curve applies (BRIEF2, prim docstring)."""
    q = SIM["cdac"][c[0]][str(c[1])][f"{c[2]:g}"]
    return max(q["t_n_s"], q["t_p_s"])


def t_bit(c, key, nbit=None, p=None):
    """Mean time per bit of an asynchronous SAR (Chen, Brodersen, JSSC 41(12) 2006): sum over bits of the decision time at that bit's typical
    overdrive V_FS/2^(k+1), one decision at the metastability overdrive, and per bit max(reset, CDAC settling) + logic."""
    n = nbit or CHOICE["nbit"]
    p = p or p_meta(n)
    d = sum(t_dec(c, CHOICE["v_fs"] / 2 ** (k + 1), key) for k in range(1, n + 1))
    d += t_dec(c, dv_meta(p), key) - t_dec(c, CHOICE["v_fs"] / 2 ** (n + 1), key)
    return d / n + max(t_reset(c, key), t_cdac(c)) + CHOICE["fo4_logic"] * fo4(c)


def adc_key():
    """Comparator variant (common mode / reset width) with the smallest t_bit at the slow corner, chosen once for every corner."""
    ks = list(comp(("ss", -40, 1.62), "0.7/2") and SIM["comp"]["ss"]["-40"]["1.62"])
    return min(ks, key=lambda k: t_bit(("ss", -40, 1.62), k))


def adc_noise(c):
    """(sigma_adc, sigma_os) in LSB of V_FS/256: comparator, CDAC kT/C, CDAC unit mismatch; offset after the trim DAC."""
    lsb = CHOICE["v_fs"] / 256
    cu = card["passives"]["mim"]["cap_mim_m3_1"]["1x1"]["C_F"]
    ktc = prim.ktc_vrms(CHOICE["n_cdac"] * cu, c[1] + 273.15)
    dev = "nfet_01v8_lvt"
    g = lut(dev, c).point(gm_id=CHOICE["gmid_in"], l=CHOICE["l_in"] * 1e-6)
    gam = card["gamma"]["data"][dev]["0.15"]["gamma"]
    ci = 3 * c_drain(c, CHOICE["w_in"], dev)           # input drain + cross-pair drain and source, same width
    vn = prim.comparator_noise(g.gm_id, gam, ci, g.vgs, c[1] + 273.15)
    mm = card["passives"]["mim_vpp_mismatch"]["cap_mim_m3_1"][0]
    cu_rel = mm["k_c_rel_sqrtum2"] / math.sqrt(CHOICE["cdac_unit_um2"])
    s_inl = CHOICE["inl_form"] * cu_rel * math.sqrt(2 ** CHOICE["nbit"])
    ma = prim.avt_at(card["mismatch"][dev], CHOICE["w_in"], CHOICE["l_in"])
    voff = prim.offset_sigma(ma["avt_pair_Vum"], ma["abeta_pair_um"], CHOICE["w_in"], CHOICE["l_in"], g.gm_id)
    res = 6 * voff / 2 ** CHOICE["trim_bits"] / math.sqrt(12)  # residual of a +-3 sigma trim range, uniform
    return dict(sigma_adc=math.sqrt(ktc ** 2 / lsb ** 2 + vn ** 2 / lsb ** 2 + s_inl ** 2), sigma_os=res / lsb, vn=vn, ktc=ktc, s_inl=s_inl, voff=voff)


# ------------------------------------------------------------------ TIA
def c_col(c, kind, w=None, n=1):
    """Column line of NR cells. xbar: every leg of one polarity on (worst), the rest off (both polarities share the line's wire);
    cur: current-source cell, saturated drains of n legs of width w; wire: met3 over NR cell pitches."""
    a = area_cell(CHOICE["w_cell"], L_CELL[0])["total"]
    line = wire_rc(NR * pitch(a), CHOICE["w_line"])[1]
    if kind == "xbar":
        return NR * WMAX * leg(c)["c_on_F"] + line
    return NR * n * c_drain(c, w) + line


def tia(c, i_unit, fs_units, gunit, kind="xbar", w=None, n=1):
    """Column TIA: slowest pole of s^2 Rf Cin CL/gm + s CL (1 + Rf G)/gm + 1 (single-pole OTA, array conductance G in [0, NR WMAX g]), feedback Rf
    from the full scale. Returns tau_bl (s, worst G), R_f, power, input noise at the output in V."""
    I = fs_units / 2 * i_unit                      # current at half of full scale (+-128 LSB)
    rf = (CHOICE["v_fs"] / 2) / I
    o = lut("pfet_01v8", c); p0 = lut("pfet_01v8", ("tt", 27, 1.8)).point(gm_id=CHOICE["gmid_ota"], l=CHOICE["l_ota"] * 1e-6)
    iota = max(CHOICE["i_ota_min"], CHOICE["k_ota"] * I_tt(c, i_unit, fs_units, gunit))       # class-A OTA must source the signal current
    ww = iota / p0.jd                              # sized once at tt 27 C, ID/W held at the corner
    p = o.point(jd=iota / ww, l=CHOICE["l_ota"] * 1e-6)
    gm = p.gm_w * ww
    cin = c_col(c, kind, w, n) + (p.cgg_w + card["switch"]["pfet_01v8"]["caps"]["cov_w"] * 1e6) * ww
    cl = CHOICE["n_cdac"] * card["passives"]["mim"]["cap_mim_m3_1"]["1x1"]["C_F"]
    a2 = rf * cin * cl / gm
    rc_f = max(0.0, math.sqrt(2 * a2) - cl / gm)       # R_f C_f that gives zeta = 1/sqrt 2 with no array conductance (Butterworth: a1 = sqrt(2 a2))
    worst = 0.0
    for G in (0.0, NR * WMAX * gunit / 2, NR * WMAX * gunit):       # every array conductance the weights can produce
        a1 = cl * (1 + rf * G) / gm + rc_f
        disc = a1 * a1 - 4 * a2
        re = -a1 / (2 * a2) if disc < 0 else (-a1 + math.sqrt(disc)) / (2 * a2)
        worst = max(worst, -1 / re)
    gp, gn = p.gain, lut("nfet_01v8", c).point(gm_id=CHOICE["gmid_casc"], l=CHOICE["l_casc"] * 1e-6).gain
    beta = 1 / (1 + rf * NR * WMAX * gunit) if gunit > 0 else 1.0
    gerr = 1 / (1 + gp * gn / CHOICE["fc_gain_div"] * beta)            # static gain error of the closed loop at the worst array conductance
    spread = math.sqrt(sum(w * w for w in range(WMAX + 1)) / (WMAX + 1) - (WMAX / 2) ** 2) / (WMAX / 2) / math.sqrt(NR)   # relative sigma of the column's sum |w|, w uniform 0..WMAX
    gres = gerr * spread * (1 - beta)                                  # part of that error which differs between columns (the common part is calibrated, ASSUMED col_gain)
    vn2 = kT(c) * rf / worst + kT(c) * card["gamma"]["data"]["pfet_01v8"]["0.15"]["gamma"] / cl * (1 + cin / cl)
    return dict(gres=gres, tau=worst, rf=rf, cin=cin, gm=gm, w=ww * 1e6, vn=math.sqrt(vn2), p=2 * iota * c[2], l=CHOICE["l_ota"], iota=iota)


def I_tt(c, i_unit, fs_units, gunit):
    """Half-full-scale current that sizes the OTA once for every corner: at the corner of largest conductance (ff, -40, 1.98) for the triode cell; a current-source
    cell has no corner-independent unit, so its own corner's is used (a04, a09: an approximation, see record)."""
    k = g_unit(("ff", -40, 1.98)) / gunit if gunit > 0 else 1.0
    return i_unit * k * fs_units / 2


def area_tia(t):
    res = card["passives"]["res"]["res_high_po_0p69"]
    a_res = (res["mismatch_single_sqrtWL_um"] / CHOICE["sig_rf"]) ** 2
    return 4 * fp(t["w"], t["l"]) + a_res


def sig_rf(t):
    """Match of the feedback resistor is a design target (CHOICE sig_rf); area_tia buys the area, from the card's kit mismatch of the widest resistor."""
    return math.hypot(CHOICE["sig_rf"], t["gres"])


def area_adc():
    cu = card["rules"]["mim"]["cap_mim_m3_1"]
    cap = CHOICE["n_cdac"] * (cu["min_width"]["value"] + 2 * cu["bottom_plate_surround"]["value"] + CHOICE["plate_space_um"]) ** 2
    cmpa = fp(CHOICE["w_tail"], CHOICE["l_in"]) + 2 * fp(CHOICE["w_in"], CHOICE["l_in"]) + 2 * fp(CHOICE["w_latch_n"], CHOICE["l_in"]) + 6 * fp(CHOICE["w_latch_p"], CHOICE["l_in"])
    lib = cells()
    return dict(cdac=cap, comp=cmpa, logic=CHOICE["nbit"] * (2 * lib["dfxtp_1"] + 6 * lib["nand2_1"]), total=cap + cmpa + CHOICE["nbit"] * (2 * lib["dfxtp_1"] + 6 * lib["nand2_1"]))


_cells = {}


def cells():
    """Standard-cell areas (um^2) from the kit liberty file, tt 25 C 1.8 V."""
    if not _cells:
        import os
        root = Path(os.environ.get("PDK_ROOT", card["meta"]["pdk_root"]))
        txt = (root / "sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib").read_text()
        for n in ("inv_1", "nand2_1", "dfxtp_1", "mux2_1"):
            m = re.search(r'cell \("sky130_fd_sc_hd__%s"\).*?area : ([0-9.]+)' % n, txt, re.S)
            _cells[n] = float(m[1])
    return _cells


# ------------------------------------------------------------------ row drive
def row(c, gu, bits):
    """Row line of NC weights (7 legs of one polarity on, 7 off): driver switch sized for a static drop under half a DAC LSB at the row's worst current,
    then FO4 decode + line settling to bits + the cell's own (distributed channel) settling, measured in sim.py cap."""
    lg = leg(c); a = area_cell(CHOICE["w_cell"], L_CELL[0])["total"]
    Cl = NC * WMAX * (lg["c_on_F"] + lg["c_off_F"]) + wire_rc(NC * pitch(a), CHOICE["w_line"])[1]
    i = NC * WMAX * gu * CHOICE["v_rd"]
    lsb = CHOICE["v_rd"] / (2 ** bits - 1) if bits > 1 else CHOICE["v_rd"]
    r = lsb / 2 / i
    s = card["switch"]["nfet_01v8"]; grid = s["vsig_frac"]; tab = at_v(s["ron_w"][c[0]][TN(c[1])], c[2])
    ron = tab[min(range(len(grid)), key=lambda k: abs(grid[k] * c[2] - (CHOICE["v_cm"])))]
    w = ron / r
    Cl += c_drain(c, w)
    return dict(t=CHOICE["fo4_dec"] * fo4(c) + prim.settle_time(r, Cl, bits) + lg["t_settle_s"], w=w, c=Cl, r=r)


def gate_row(c, w, l, n):
    """Row line that drives n gates of W x L: tapered buffer of FO4 stages to the load (card Cin per um of gate times W l / L_min scale)."""
    cg = n * card["switch"]["nfet_01v8"]["caps"]["cgg_on_intrinsic_w"] * w * l / card["switch"]["nfet_01v8"]["l_um"] + wire_rc(NC * pitch(area_cell(CHOICE["w_cell"], L_CELL[0])["total"]), CHOICE["w_line"])[1]
    cin = at_v(card["logic"]["lvt"]["fo"][c[0]][TN(c[1])], c[2])["cin_F"]
    stages = max(1, math.ceil(math.log(cg / cin, 4)))
    return dict(t=(CHOICE["fo4_dec"] + stages) * fo4(c), c=cg, w=0.0)


# ------------------------------------------------------------------ views
CDAC = lambda: CHOICE["n_cdac"] * card["passives"]["mim"]["cap_mim_m3_1"]["1x1"]["C_F"]
VIEWS = ["a01_xbar_tia", "a02_xbar_isaac", "a03_xbar_cco", "a04_flash_subvt", "a06_vmode_rram", "a07_mram_rsum", "a09_gain_cell", "n02_pingpong", "n05_os_accum", "n06_abft"]


def xbar_common(c, tau, g=None):
    """xbar_cells_decl.vh parameters for the triode cell: no drift (SRAM), leakage as g_min, met3 line resistance per cell pitch, thermal read noise."""
    gu = g or g_unit(c); a = area_cell(CHOICE["w_cell"], L_CELL[0])["total"]
    leak = at_v(card["switch"]["nfet_01v8"]["leak_A_per_um"][c[0]][TN(c[1])], c[2])
    i_mid = gu * CHOICE["v_rd"] / 2                             # one unit at half amplitude
    return dict(g_max=WMAX * gu, g_min=leak * CHOICE["w_cell"] * WMAX / CHOICE["v_rd"], sigma_g=sigma_unit(c) * kw(), nu=0.0, sigma_nu=0.0, t_drift=1.0,
                drift_comp=0, r_wire=card["wires"]["met3"]["rsheet_ohm_sq"]["value"] * pitch(a) / CHOICE["w_line"],
                rn=math.sqrt(4 * kT(c) * gu / (4 * tau)) / i_mid * kw(), v_rd=CHOICE["v_rd"], vdd_nom=c[2])


def leak_droop(c):
    """Relative hold droop rate, 1/s: off-current of the CDAC switch over C V_FS/2."""
    return at_v(card["switch"]["nfet_01v8"]["leak_A_per_um"][c[0]][TN(c[1])], c[2]) * CHOICE["w_cdac_sw"] / (CDAC() * CHOICE["v_fs"] / 2)


def e_neuron(c, key):
    return CHOICE["nbit"] * comp(c, key)["q_vdd_C"] * c[2] + CDAC() * c[2] ** 2


def view(v, c, key):
    """(parameters, area breakdown in um^2 per tile instance) of view v at corner c."""
    nb = CHOICE["nbit"]; n_tau = (nb + 1) * math.log(2); lsb = CHOICE["v_fs"] / 2 ** nb
    ad, tb, ac = adc_noise(c), t_bit(c, key), area_adc()["total"]
    cell = area_cell(CHOICE["w_cell"], L_CELL[0])["total"]
    arr = dict(cell_um2=cell, cells=NR * NC * cell)
    s = lambda t: math.hypot(ad["sigma_adc"], t["vn"] / lsb)
    gu = g_unit(c)
    if v in ("a01_xbar_tia", "n02_pingpong", "n05_os_accum", "n06_abft"):
        t = tia(c, gu * CHOICE["v_rd"] / XMAX, 2 ** nb * CHOICE["ylsb_ship"], gu); r = row(c, gu, 4); ton = r["t"] + n_tau * t["tau"]
        p = dict(xbar_common(c, t["tau"]), dac_inl=abs(bow(c) - bow(("tt", 27, 1.8))), t_dac=r["t"], n_tau=n_tau, settle_on=1, nbit=nb,
                 sigma_os=ad["sigma_os"], sigma_adc=s(t), e_dac=r["c"] * CHOICE["v_rd"] * c[2])
        ar = dict(arr, tia=NC * area_tia(t), dac=NR * 2 ** 4 * fp(max(r["w"], CHOICE["w_cell"]), CHOICE["l_in"]), adc=NC * ac)   # 16-level tap switches per row
        if v == "a01_xbar_tia":
            p.update(tau_bl=t["tau"], sigma_tia=sig_rf(t), p_tia=t["p"], t_bit=tb)
        elif v == "n02_pingpong":
            p.update(tau_bl=t["tau"], sigma_tia=sig_rf(t), p_tia=t["p"], droop=leak_droop(c), t_conv=nb * tb,
                     sigma_sh=prim.ktc_vrms(CDAC(), c[1] + 273.15) / lsb, e_sh=CDAC() * c[2] ** 2, e_conv_x=CHOICE["e_conv_x"])
            ar.update(adc=ac, sh=2 * NC * CDAC() / card["passives"]["mim"]["cap_mim_m3_1"]["1x1"]["density_F_um2"])
        elif v == "n05_os_accum":
            p.update(n_grp=CHOICE["n_grp"], tau_g=t["tau"], sigma_int=sig_rf(t), p_int=t["p"], t_bit=tb, leak=min(leak_droop(c) * ton, 1.0), v_sat=2 ** nb / 2 * CHOICE["ylsb_ship"])
        else:
            ph = CHOICE["p_be_fast"] / nb
            p.update(tau_bl=t["tau"], sigma_tia=sig_rf(t), p_tia=t["p"], t_bit=tb, t_bit_fast=t_bit(c, key, p=ph), sigma_fast=s(t), p_be=CHOICE["p_be_fast"],
                     nbit_c=nb + math.ceil(math.log2(NC)), t_chk=CHOICE["fo4_logic"] * fo4(c) * math.ceil(math.log2(NC) + 1), p_stuck=0.0, e_chk=ASSUMED["e_digital"])
            ar.update(adc=(NC + 1) * ac, cells=NR * (NC + 1) * cell)
    elif v == "a02_xbar_isaac":
        t = tia(c, gu * CHOICE["v_rd"], 2 ** nb, gu); r = row(c, gu, 1)
        p = dict(xbar_common(c, t["tau"]), t_dac=r["t"], tau_bl=t["tau"], n_tau=n_tau, settle_on=1, sigma_sh=sig_rf(t), nbit=nb, t_conv=nb * tb,
                 sigma_os=ad["sigma_os"], sigma_adc=s(t), e_dac=r["c"] * CHOICE["v_rd"] * c[2], e_sh=CDAC() * c[2] ** 2, e_sa=ASSUMED["e_digital"])
        ar = dict(arr, tia=NC * area_tia(t), dac=NR * fp(max(r["w"], CHOICE["w_cell"]), CHOICE["l_in"]), adc=ac,
                  sh=NC * CDAC() / card["passives"]["mim"]["cap_mim_m3_1"]["1x1"]["density_F_um2"])
    elif v == "a03_xbar_cco":
        t = tia(c, gu * CHOICE["v_rd"], 2 ** nb, gu); tc = 2 * CHOICE["n_ring"] * fo4(c, 1); tw = 2 ** nb * tc; gam = card["gamma"]["data"]["nfet_01v8_lvt"]["0.15"]["gamma"]
        kap = math.sqrt(2 * kT(c) / CHOICE["i_ota_min"] * (2 * gam / (c[2] / 2) + 1 / c[2]))     # Abidi, JSSC 41(8) 2006, white noise only; V_dd-V_t taken as V_dd/2
        p = dict(xbar_common(c, t["tau"]), nbit=nb, t_cco=tc, t_rst=CHOICE["fo4_dec"] * fo4(c), a_cco=ASSUMED["a_cco"], sigma_os=ASSUMED["sigma_os_cco"],
                 sigma_cco=kap * math.sqrt(tw) / tc, e_pwm=row(c, gu, 1)["c"] * CHOICE["v_rd"] * c[2], p_cco=CHOICE["i_ota_min"] * c[2])
        ar = dict(arr, cco=NC * ASSUMED["cco_area_um2"], dac=NR * fp(max(row(c, gu, 1)["w"], CHOICE["w_cell"]), CHOICE["l_in"]))
    elif v == "a06_vmode_rram":
        n_leg = 2 * WMAX + 2; m = (n_leg / 2) * gu; key2 = key
        cb = NR * n_leg * leg(c)["c_on_F"] + wire_rc(NR * pitch(area_cell(CHOICE["w_cell"], L_CELL[0], n_leg)["total"]), CHOICE["w_line"])[1]
        p = dict(g_c=m, g_d=gu, sigma_g=sigma_unit(c) / math.sqrt(WMAX + 1), v_rd=CHOICE["v_rd"], c_bl=cb, t_dac=row(c, gu, 1)["t"], n_tau=n_tau, settle_on=1,
                 sigma_cmp=ad["vn"], sigma_os=ad["sigma_os"] * lsb, nbit=nb, t_bit=tb, e_dac=row(c, gu, 1)["c"] * CHOICE["v_rd"] * c[2], e_neu=e_neuron(c, key2),
                 e_sa=ASSUMED["e_digital"], vdd_nom=c[2])
        ar = dict(cell_um2=area_cell(CHOICE["w_cell"], L_CELL[0], n_leg)["total"], cells=NR * NC * area_cell(CHOICE["w_cell"], L_CELL[0], n_leg)["total"],
                  neuron=NC * (ac), dac=NR * fp(max(row(c, gu, 1)["w"], CHOICE["w_cell"]), CHOICE["l_in"]) * 2)
    elif v == "a07_mram_rsum":
        L = str(CHOICE["l_string"]); i = SIM["cell"][c[0]][str(c[1])][f"{c[2]:g}"][L]; g_h = i[-1] / CHOICE["v_rd"]; r_h = 1 / g_h
        r_l = r_h / CHOICE["r_ratio"]
        cs = NR * 2 * c_drain(c, CHOICE["w_cell"]) / 2 + 3 * c_drain(c, CHOICE["w_in"])       # half of the string's junctions, plus comparator input
        tun = (r_h - r_l) * cs * math.log(2)
        slope = CHOICE["v_pre"] / 2 / (NR * r_h * cs)                                         # dV/dt at the half-crossing
        step = fo4(c, 2)
        p = dict(r_l=r_l, tmr=CHOICE["r_ratio"] - 1, sigma_r=sigma_from("mc_l", c, L), c_s=cs, sigma_tj=math.hypot(step / math.sqrt(12), ad["vn"] / slope),
                 t_pre=prim.settle_time(1 / (2 * g_h), cs, nb), t_tdc=CHOICE["fo4_logic"] * fo4(c), e_tdc=comp(c, key)["q_vdd_C"] * c[2], e_sa=ASSUMED["e_digital"], vdd_nom=c[2])
        one = fp(CHOICE["w_cell"], CHOICE["l_string"]) * 2 + 2 * 6 * card["rules"]["min_transistor_footprint"]["value"]
        ar = dict(cell_um2=one, cells=24 * NR * one, adc=24 * (cells()["dfxtp_1"] * 4), note_t_unit_s=tun)
    elif v == "a04_flash_subvt":
        dev = "nfet_01v8"; o = lut(dev, c); w = CHOICE["l_sub_w"]; L = CHOICE["l_sub"]
        pt = o.point(gm_id=min(CHOICE["gmid_sub"], o.gm_id_range(o_li(o, L))[1]), l=L * 1e-6); i_l = pt.jd * w * 1e-6
        ut = K * (c[1] + 273.15) / Q; n_sub = max(1.0, 1 / (pt.gm_id * ut)); m = prim.avt_at(card["mismatch"][dev], w, L)
        t = tia(c, i_l, 2 ** nb, 0.0, "cur", w, 2 * WMAX)
        gr = gate_row(c, w, L, NC * 2 * WMAX)
        p = dict(i_lsb=i_l, i0=i_l, i_off=at_v(card["switch"][dev]["leak_A_per_um"][c[0]][TN(c[1])], c[2]) * w, n_sub=n_sub, kvt=abs(dvt_dt(c, dev, L)), tcomp=ASSUMED["tcomp"],
                 sigma_vt=m["avt_single_Vum"] / math.sqrt(w * L) * kw(), rn=math.sqrt(4 * kT(c) * card["gamma"]["data"][dev]["0.5"]["gamma"] * pt.gm_id * i_l / (4 * t["tau"])) / i_l * kw(),
                 vd=CHOICE["v_cm"], t_dac=gr["t"], tau_bl=t["tau"], n_tau=n_tau, settle_on=1, nbit=nb, t_bit=tb, sigma_os=ad["sigma_os"],
                 sigma_adc=s(t), e_dac=gr["c"] * c[2] ** 2, e_sa=ASSUMED["e_digital"], vdd_nom=c[2])
        one = area_cell(w, L)["total"]
        ar = dict(cell_um2=one, cells=NR * NC * one, tia=NC * area_tia(t), adc=NC * ac)
    else:
        assert v == "a09_gain_cell"
        dev = "nfet_01v8"; o = lut(dev, c); L, w = CHOICE["l_rd"], CHOICE["w_rd"]
        pt = o.point(gm_id=CHOICE["gmid_rd"], l=L * 1e-6); vov = 2 / pt.gm_id; k_rd = pt.jd * w * 1e-6 / vov ** 2
        csn = pt.cgg_w * w * 1e-6
        leak = at_v(card["switch"][dev]["leak_A_per_um"][c[0]][TN(c[1])], c[2]) * CHOICE["w_acc"]
        droop = leak / csn; age = CHOICE["dv_droop"] / droop; i_l = pt.jd * w * 1e-6 / WMAX       # i_lsb is I at the operating point over the largest weight
        t = tia(c, i_l, 2 ** nb, 0.0, "cur", w, 1); m = prim.avt_at(card["mismatch"][dev], w, L)
        gr = gate_row(c, w, L, NC * 2)
        p = dict(i_lsb=i_l, k_rd=k_rd, v_t=pt.vgs - vov, sigma_vt=m["avt_single_Vum"] / math.sqrt(w * L), sigma_wr=prim.ktc_vrms(csn, c[1] + 273.15), droop=droop, t_age=age, t_ref=2 * age,
                 e_wr=csn * c[2] ** 2, rn=rn_gain(c, k_rd, i_l, card["gamma"]["data"][dev]["0.5"]["gamma"], t["tau"]), vd=CHOICE["v_cm"],
                 t_dac=gr["t"], tau_bl=t["tau"], n_tau=n_tau, settle_on=1, nbit=nb, t_bit=tb, sigma_os=ad["sigma_os"], sigma_adc=s(t),
                 e_dac=gr["c"] * c[2] ** 2, e_sa=ASSUMED["e_digital"], vdd_nom=c[2])
        one = fp(w, L) * 2 + fp(CHOICE["w_acc"], CHOICE["l_in"])
        ar = dict(cell_um2=one, cells=2 * NR * NC * one, tia=NC * area_tia(t), adc=NC * ac)
    ar["total"] = sum(x for k, x in ar.items() if k not in ("cell_um2", "total", "note_t_unit_s"))
    return p, ar


def rn_gain(c, k, i_l, gam, tau):
    """a09: one device carries w i_lsb. Relative noise at w from its own square-law gm = 2 sqrt(k I), averaged like kw(): sqrt(sum (rel_w w)^2 / sum w^2)."""
    rel = lambda w: math.sqrt(4 * kT(c) * gam * 2 * math.sqrt(k * i_l * w) / (4 * tau)) / (i_l * w)
    return math.sqrt(sum((rel(w) * w) ** 2 for w in range(1, WMAX + 1)) / sum(w * w for w in range(1, WMAX + 1)))


def sigma_from(kind, c, L):
    f = lambda s: SIM["mc"][s + "_mm"][str(c[1])][L]["sigma_rel"]
    return f(c[0]) if c[0] in ("tt", "ss", "ff") else max(f(s) for s in ("tt", "ss", "ff"))


def o_li(o, L):
    return min(range(len(o.l)), key=lambda i: abs(o.l[i] - L * 1e-6))


def dvt_dt(c, dev, L):
    a, b = lut(dev, (c[0], -40)).point(gm_id=CHOICE["gmid_kvt"], l=L * 1e-6), lut(dev, (c[0], 125)).point(gm_id=CHOICE["gmid_kvt"], l=L * 1e-6)
    return (b.vgs - a.vgs) / 165.0


def ranges(v):
    """{parameter: (lo, lo_closed, hi)} parsed from the view's own declarations and the shared includes."""
    txt = "".join((HERE.parents[1] / d).read_text() for d in (f"arch/{v}.va", "lib/xbar_cells_decl.vh", "lib/aimc_socket_decl.vh"))
    out = {}
    for m in re.finditer(r"parameter\s+(?:real|integer)\s+(\w+)\s*=.*?from\s*([\[(])([^:]+):([^\])]+)([\])])", txt):
        hi = math.inf if "inf" in m[4] else float(m[4])
        out[m[1]] = (float(m[3]), m[2] == "[", hi, m[5] == "]")
    return out


def check_range(v, p):
    r = ranges(v); bad = []
    for k, x in p.items():
        if k not in r:
            bad.append(f"{k}: not declared by {v}"); continue
        lo, lc, hi, hc = r[k]
        if not (x >= lo if lc else x > lo) or not (x <= hi if hc else x < hi):
            bad.append(f"{k} = {x} outside {lo}..{hi}")
    return bad


def main(kit, l_cell=None):
    global card, KIT, SIM
    KIT = Path(kit); card = json.loads((KIT / "card.json").read_text()); SIM = json.loads((HERE / "sim_data.json").read_text())
    global L_CELL
    scan, area = {}, {}
    c0 = ("ss", -40, 1.62)                         # binding corner of a01's t_iss
    for l in SIM["cap"]["ss"]["-40"]["1.62"]:
        L_CELL[0] = float(l); p, ar = view("a01_xbar_tia", c0, adc_key())
        scan[l] = p["t_dac"] + p["n_tau"] * p["tau_bl"] + p["nbit"] * p["t_bit"]; area[l] = ar["total"]
    band = [l for l in scan if scan[l] <= CHOICE["l_band"] * min(scan.values())]       # PLAN: 10 % throughput band, then TOPS/mm2
    L_CELL[0] = float(min(band, key=area.get))
    L_CELL[0] = l_cell or L_CELL[0]
    key = adc_key()
    res = {"_comparator_variant": key, "_choice": CHOICE, "_assumed": ASSUMED, "_corners": len(SECT) * len(TEMPS) * len(VDDS),
           "_l_cell_um": L_CELL[0], "_l_cell_scan_t_iss_a01_ss_-40_1.62_s": scan, "_l_cell_scan_area_um2": area,
           "_out": {"a07_mram_rsum": "sim.py string: delay depends on WHERE the R_H cells are by 2 to 42 counts (needs < 0.5) for every sense capacitor up to 800 fF, three corners. No parameters are claimed for it; the numbers below are from the view's own linear formula and are not valid."}}
    for v in VIEWS:
        res[v] = {}
        for s in SECT:
            for t in TEMPS:
                for vd in VDDS:
                    c = (s, t, vd); p, a = view(v, c, key)
                    res[v][f"{s}/{t}/{vd:g}"] = {"params": p, "area_um2": a, "range_problems": check_range(v, p)}
    return res


def selfcheck(res):
    tt = res["a01_xbar_tia"]["tt/27/1.8"]["params"]; ss = res["a01_xbar_tia"]["ss/-40/1.62"]["params"]
    assert ss["t_bit"] > tt["t_bit"] > 0 and ss["g_max"] < tt["g_max"]
    assert all(not r["range_problems"] for v in VIEWS for r in res[v].values()), [(v, k, r["range_problems"]) for v in VIEWS for k, r in res[v].items() if r["range_problems"]][:3]
    assert all(math.isfinite(x) for v in VIEWS for r in res[v].values() for x in r["params"].values())
    c = ("ss", -40, 1.62); k = res["_comparator_variant"]
    for i in range(6):
        assert abs(t_dec(c, comp(c, k)["over_V"][i], k) - comp(c, k)["t_dec_s"][i]) < 1e-15
    assert t_dec(c, 1e-9, k) > t_dec(c, 1e-6, k) > t_dec(c, 1e-3, k)
    assert res["a01_xbar_tia"]["tt/27/1.8"]["area_um2"]["total"] > 0


if __name__ == "__main__":
    r = main(sys.argv[1] if len(sys.argv) > 1 else str(HERE.parents[1] / "flow/kit/sky130A"))
    selfcheck(r)
    (HERE / "params.json").write_text(json.dumps(r, indent=1, sort_keys=True) + "\n")
    print("self-check ok;", len(VIEWS), "views x", r["_corners"], "corners; comparator variant", r["_comparator_variant"])
