#!/usr/bin/env python3
"""Card in, tile parameters out: a05_cap_sram, n07_cap_bp_pipe, c01_tall_seg, c04_lora_border.
  nix develop -c python3 derive.py [KIT_DIR]      no argument: flow/kit/sky130A. Runs the asserts, writes params.json.
Needs results/cmp.json (cmp_sweep.py: my own ngspice decks, comparator decision time and large-step switch settling).
CHOICE = a design intent of mine; ASSUMED = neither kit nor paper (listed in params.json, the verifier should look there first)."""
import copy, functools, itertools, json, math, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
AIMC = HERE.parent.parent
sys.path.insert(0, str(AIMC / "flow"))
import prim
import gmidw
KIT = Path(sys.argv[1]) if len(sys.argv) > 1 else AIMC / "flow/kit/sky130A"
card = json.loads((KIT / "card.json").read_text())
CMP = json.loads((HERE / "results/cmp.json").read_text())
CORN, TEMPS, VDDS = ("tt", "ss", "ff", "sf", "fs"), (-40, 27, 125), (1.62, 1.8, 1.95, 1.98)
TN = {-40: "m40", 27: "27", 125: "125"}
VIEWS = ("a05_cap_sram", "n07_cap_bp_pipe", "c01_tall_seg", "c04_lora_border")

CHOICE = dict(
    c_u={"a05_cap_sram": 0.5e-15, "n07_cap_bp_pipe": 1e-15, "c01_tall_seg": "mim", "c04_lora_border": "mim"},   # F, or "mim": the card's 1 um x 1 um unit; chosen after accuracy probes (record.md)
    nr={"a05_cap_sram": 16, "n07_cap_bp_pipe": 16, "c01_tall_seg": 64, "c04_lora_border": 64},                    # the views' own rows
    lines={"a05_cap_sram": 2, "n07_cap_bp_pipe": 2, "c01_tall_seg": 1, "c04_lora_border": 1},                     # lines per column that carry 7 units per cell
    cmp={"a05_cap_sram": "small", "n07_cap_bp_pipe": "big", "c01_tall_seg": "huge", "c04_lora_border": "huge"},   # comparator sizes: results/cmp.json
    cap={"a05_cap_sram": "fringe", "n07_cap_bp_pipe": "fringe", "c01_tall_seg": "mim", "c04_lora_border": "mim"},   # MIM: matching in the kit; fringe: none
    c_s={"a05_cap_sram": 30e-15, "n07_cap_bp_pipe": 30e-15, "c01_tall_seg": 50e-15, "c04_lora_border": 50e-15},   # F, CDAC that samples the line
    n_t_cell=48,          # transistors per cell: 4 x 6T SRAM + 24 switch and select (not laid out)
    w_dac=2.0, w_cell=0.42, w_s=10.0, w_rst=10.0, w_ref=2.0, w_drv_p=1.0,    # um: row DAC switch, cell switch, line sampler, line reset, CDAC driver, a05 cell driver (start values; solved by optimize())
    frac_top=0.4,         # highest analog level as a fraction of VDD (NMOS pass region)
    meta_frac=0.1,        # metastability error power allowed, as a fraction of the quantisation noise LSB^2/12 (see p_meta())
    n_trim=7,             # offset trim bits over +-3 sigma
    n_logic_fo4=4, n_ovl_fo4=2, nbit=8)
START = {k: CHOICE[k] for k in ("w_dac", "w_cell", "w_s", "w_rst", "w_ref", "w_drv_p")}        # widths before the search
ASSUMED = {
    "n_t_cell": "48 transistors per cell; no layout exists",
    "ylsb_typ": "product units per ADC LSB on trained layers: 1.66 (c01, c04), 2.27 (n07), floor.md finding 6; other layers differ",
    "sigma_cu": "0.0085 x sqrt(1 fF / c_u): Tripathi and Murmann, CICC 2013, doi 10.1109/CICC.2013.6658431 (abstract: 1.2 % at 0.45 fF, 0.8 % at 1.2 fF), "
                "32 nm SOI, not this process. The kit has NO matching data for drawn metal fringe (card.missing.metal_fringe_matching)",
    "logic counts": "24 T per flip-flop, 2 nbit + 2 flip-flops, 32 T of gates per bit; n_logic 4 FO4 per SAR cycle",
    "view defaults kept": "sigma_cp 0.05, sigma_cd 0.002, dac_inl 0.002, e_sa, e_wr, e_add, n_reuse, e_fetch, n_base: the views' own typed values, not derived",
    "gamma": "card gamma is tt 27 C only, used at every corner",
    "not in the area": "reference buffers and level bus, clocks, output adders, wiring channels, wells and taps, decoupling"}
YLSB_TYP = {"c01_tall_seg": 1.66, "c04_lora_border": 1.66, "n07_cap_bp_pipe": 2.27, "a05_cap_sram": 1.0}


def at_vdd(d, v):
    """Card value at VDD v; 1.95 V is log-interpolated between the card's 1.8 and 1.98 V."""
    k = f"{v:g}"
    if k in d:
        return d[k]
    f = (v - 1.8) / (1.98 - 1.8)
    g = lambda a, b: math.exp((1 - f) * math.log(a) + f * math.log(b))
    a, b = d["1.8"], d["1.98"]
    return [g(x, y) for x, y in zip(a, b)] if isinstance(a, list) else {x: g(a[x], b[x]) for x in a} if isinstance(a, dict) else g(a, b)


def ron(dev, c, T, v, frac):
    """Ohm um at signal level frac x VDD, V_DS = 0 (card.switch), log-interpolated in level."""
    s = card["switch"][dev]
    x, y = s["vsig_frac"], at_vdd(s["ron_w"][c][TN[T]], v)
    i = max(1, next(k for k, g in enumerate(x) if g >= frac - 1e-12))
    f = (frac - x[i - 1]) / (x[i] - x[i - 1])
    return math.exp((1 - f) * math.log(y[i - 1]) + f * math.log(y[i]))


def fo4(c, T, v):
    """Card FO4, svt, x 1.07: ASK 8 measured the card 3 to 7 % fast."""
    return at_vdd(card["logic"]["svt"]["fo"][c][TN[T]], v)["tp_fo4"] * 1.07


def cmp_point(size, c, T, v):
    return CMP["data"][f"{size}_{c}_{T}_{v}"]


def p_meta():
    """Smallest overdrive in LSB that each decision must resolve. Trial k (weight W_k LSB) sees a residue uniform in +-W_k, so P(|v| < dv) = dv/W_k, and an
    unresolved decision costs at most W_k: error power = sum dv W_k = dv (2^N - 1) LSB^2. Set equal to meta_frac / 12."""
    return CHOICE["meta_frac"] / 12 / (2 ** CHOICE["nbit"] - 1)


EXTRAP_OK = False            # set by variants.py only


def t_decision(size, c, T, v, dv):
    """Simulated decision time, interpolated in ln(dv). Outside the simulated range is an error, never an extrapolation."""
    p = sorted((float(k), t) for k, t in cmp_point(size, c, T, v)["t_s"].items())
    assert all(t for _, t in p), (size, c, T, v, dv)
    if EXTRAP_OK and 1e-9 <= dv < p[0][0]:                                # variants only: late slope continued at most a factor 4 below 4 nV (constant to 2 nV in a separate check)
        (d0, t0), (d1, t1) = p[:2]
        return t0 + (t1 - t0) * math.log(dv / d0) / math.log(d1 / d0)
    assert p[0][0] <= dv <= p[-1][0], (size, c, T, v, dv)
    for (d0, t0), (d1, t1) in zip(p, p[1:]):
        if d0 <= dv <= d1:
            return t0 + (t1 - t0) * math.log(dv / d0) / math.log(d1 / d0)


def t_switch(kind, c, T, v, c_f, w):
    """Large-step settling to 2^-9 (simulated at W0, C0), scaled by C/C0 and W0/W. The junction of the switch is added on both sides."""
    w0, c0 = (2.0, 50e-15) if kind == "row" else (0.42, 10e-15)
    cj = card["switch"]["nfet_01v8_lvt"]["caps"]["0"]["c_drain_fixed_w"]
    return CMP["settle"][f"{kind}_{c}_{T}_{v}"] * (c_f + cj * w) / (c0 + cj * w0) * w0 / w


R = card["rules"]
A_T = R["min_transistor_footprint"]["value"]                        # um2 per transistor, unshared diffusion (pessimistic for an array)
A_T_SH = R["sd_shared_half"]["value"] * 2 + R["poly_width_min"]["value"]
A_T_SH *= R["nfet_wmin_std"]["value"] + 2 * R["poly_overhang_of_gate"]["value"] + R["poly_space_min"]["value"]   # every diffusion shared (optimistic)
DA = lambda w, l=None: prim.device_area(w, l or R["poly_width_min"]["value"], 0, R["poly_overhang_of_gate"]["value"], R["sd_extension_end"]["value"],
                                        R["diff_space"]["value"], R["poly_space_min"]["value"])
FR = card["passives"]["fringe_mom"]
D34 = FR["per_layer"]["met3"]["density_F_um2"] + FR["per_layer"]["met4"]["density_F_um2"]     # fringe that fits over the cell
D14 = FR["stack_m1_m4_density_F_um2"]
CW = card["wires"]["met4"]["magic_dense"]["c_total_aF_per_um"] * 1e-18      # column line
CR = card["wires"]["met2"]["magic_dense"]["c_total_aF_per_um"] * 1e-18      # row wire on met2: met3 is the column line (MIM bottom plate)
MIM_GAP_UM = 1.2            # um, KLayout deck capm.2b / 2b_a (libs.tech/klayout/drc/sky130A_mr.drc:810-822); the frozen card carries capm.2a only
LINE_SW = "pfet_01v8_hvt"                                               # line reset and samplers: the line rests at 0.9 VDD; hvt for leakage
CJP = card["switch"]["pfet_01v8_hvt"]["caps"]["0"]["c_drain_fixed_w"]
CJ = card["switch"]["nfet_01v8_lvt"]["caps"]["0"]["c_drain_fixed_w"]        # F per um of switch
CG = card["switch"]["nfet_01v8_lvt"]["caps"]["0"]["cgg_on_w"]


def geometry(view):
    cu, n = unit_c(view), CHOICE["lines"][view]
    a_tr = CHOICE["n_t_cell"] * A_T + 6 * (DA(CHOICE["w_cell"]) - DA(0.42)) if "w_cell" in CHOICE else CHOICE["n_t_cell"] * A_T      # 6 cell pass switches (3 bits x 2), wider than minimum

    mim_ = CHOICE["cap"][view] == "mim"                              # MIM variant: 1 um x 1 um units in m3, over the cell; c_u is fixed by the rule
    if mim_:                                                                    # cell of 7 units per line on a shared met3 plate; columns 1.2 um apart (KLayout sky130A_mr.drc capm.2b, not in the card)
        u = R["mim"]["cap_mim_m3_1"]
        pit, sur = u["min_width"]["value"] + u["min_space"]["value"], u["bottom_plate_surround"]["value"]
        w_col = {(w, h): w * u["min_width"]["value"] + (w - 1) * u["min_space"]["value"] + 2 * sur + MIM_GAP_UM for w, h in ((1, 7), (2, 4), (3, 3), (4, 2))}
        arr = min(w_col, key=lambda k: w_col[k] * (k[1] * pit))
        a_cap = w_col[arr] * arr[1] * pit * n
    else:
        a_cap = 7 * n * cu / D34
    a = max(a_tr, a_cap)
    col_w = w_col[arr] if mim_ else math.sqrt(a)                                  # MIM: the column pitch is the plate arrangement width; row wires span columns, the line spans rows
    row_h = a / col_w
    mim = R["mim"]["cap_mim_m3_1"]
    a_mim = 7 * n * (mim["min_width"]["value"] + mim["min_space"]["value"]) ** 2
    return dict(cell_um2=a, transistors_um2=a_tr, fringe_um2=a_cap, shared_diffusion_lower_bound_um2=max(CHOICE["n_t_cell"] * A_T_SH, a_cap),
                mim_alternative_um2=a_mim, pitch_um=row_h, col_pitch_um=col_w)


def adc_area(view):
    s, nb = CMP["sizes"][CHOICE["cmp"][view]], CHOICE["nbit"]
    cint = float(s["cint"][:-1]) * 1e-15
    comp = DA(s["wt"]) + 2 * DA(s["win"]) + 2 * DA(s["wn"]) + 6 * DA(s["wp"]) + 2 * cint / D14 * 1.0
    logic = (24 * (2 * nb + 2) + 32 * nb) * A_T
    cdac = 2 * CHOICE["c_s"][view] / D14 + nb * 2 * DA(CHOICE["w_ref"]) + 2 * DA(CHOICE["w_s"])
    return dict(comparator=comp, logic=logic, cdac=cdac, total=comp + logic + cdac)


def unit_c(view):
    """Unit capacitor, F: CHOICE, or the card's C of a 1 um x 1 um MIM (card.passives.mim)."""
    cu = CHOICE["c_u"][view]
    return card["passives"]["mim"]["cap_mim_m3_1"]["1x1"]["C_F"] if cu == "mim" else cu


def sigma_cu(view):
    """Unit mismatch. MIM: card k_c / sqrt(area) (Pelgrom; measured at 4 um2 and larger, extrapolated to 1 um2). Fringe: ASSUMED (paper)."""
    if CHOICE["cap"][view] == "mim":
        k = max(x["k_c_rel_sqrtum2"] for x in card["passives"]["mim_vpp_mismatch"]["cap_mim_m3_1"])
        return k / R["mim"]["cap_mim_m3_1"]["min_width"]["value"]
    return 0.0085 * math.sqrt(1e-15 / unit_c(view))


def mim_bottom(view):
    """Bottom plate of the MIM units hangs on the line (it is the line): area and perimeter capacitance of the card's rule, per cell x rows."""
    if CHOICE["cap"][view] != "mim":
        return 0.0
    bp = R["mim_bottom_plate_to_sub"]["cap_mim_m3_1"]["value"]
    side = R["mim"]["cap_mim_m3_1"]["min_width"]["value"] + 2 * R["mim"]["cap_mim_m3_1"]["bottom_plate_surround"]["value"]
    per_cell = 7 * CHOICE["lines"][view] * (side ** 2 * bp[0] + 4 * side * bp[1]) * 1e-18
    return per_cell * CHOICE["nr"][view]


def ncol(view):
    return 6 if view == "c04_lora_border" else 4                              # c04: 2 border columns on the same rows


def line_caps(view, n_il):
    """Per-row line capacitance that is not signal (wire + everything hung on the line / rows), row wire per cell, total line C."""
    g, nr = geometry(view), CHOICE["nr"][view]
    s = CMP["sizes"][CHOICE["cmp"][view]]
    fixed = CHOICE["c_s"][view] + s["win"] * CG + n_il * CHOICE["w_s"] * CJP + CHOICE["w_rst"] * CJP   # CDAC, comparator gate, every sampler's junction, reset switch
    per_row = g["pitch_um"] * CW + fixed / nr + mim_bottom(view) / nr
    c_row = g["col_pitch_um"] * CR + 3 * CHOICE["w_cell"] * CJ
    return per_row, c_row, nr * (7 * unit_c(view) + per_row), fixed


@functools.lru_cache(None)
def noise(view, c, T, v):
    """Comparator noise from the simulated discharge slope and drop: I = C dv/dt, J = I/W -> gm/Id from the card's table -> prim.comparator_noise."""
    size = CHOICE["cmp"][view]
    p, s = cmp_point(size, c, T, v), CMP["sizes"][size]
    cx = float(s["cint"][:-1]) * 1e-15 + (s["win"] + s["wn"] + s["wp"]) * CJ
    j = cx * p["dvdt"] / (s["win"] * 1e-6)                                   # A/m
    lut = gmidw.Lut.load(str(KIT / f"nfet_01v8_lvt.{c}.{TN[T]}.glut"))
    gmid = lut.at("jd", j, l=R["poly_width_min"]["value"] * 1e-6).gm_id
    gam = card["gamma"]["data"]["nfet_01v8_lvt"]["0.15"]["gamma"]
    return prim.comparator_noise(gmid, gam, cx, p["dv_int"], T + 273.15), gmid, j


def offset(view):
    s = CMP["sizes"][CHOICE["cmp"][view]]
    a = prim.avt_at(card["mismatch"]["nfet_01v8_lvt"], s["win"], 0.15)
    raw = prim.offset_sigma(a["avt_pair_Vum"], a["abeta_pair_um"], s["win"], 0.15, 10)
    return raw * 6 / 2 ** CHOICE["n_trim"] / math.sqrt(12), raw


def derive(view, c, T, v, n_il=1):
    cu, nr = unit_c(view), CHOICE["nr"][view]
    per_row, c_row, c_line, fixed = line_caps(view, n_il)
    f4 = fo4(c, T, v)
    nov = CHOICE["n_ovl_fo4"] * f4
    r_s = ron(LINE_SW, c, T, v, CMP["vcm_frac"]) / CHOICE["w_s"]
    cs = CHOICE["c_s"][view]
    c_rw = ncol(view) * (c_row + 7 * cu) + 8 * CHOICE["w_dac"] * CJ        # one line per cell is driven; every column at |w| = 7
    t_row = t_switch("row", c, T, v, c_rw, CHOICE["w_dac"])
    t_cell = t_switch("cell", c, T, v, 4 * cu + 2 * CHOICE["w_cell"] * CJ, CHOICE["w_cell"])
    t_smp = prim.settle_time(r_s, cs * c_line / (cs + c_line) + CHOICE["w_s"] * CJP, 8)
    t_rst = prim.settle_time(ron(LINE_SW, c, T, v, CMP["vcm_frac"]) / CHOICE["w_rst"], c_line, 8)
    droop = at_vdd(card["switch"][LINE_SW]["leak_A_per_um"][c][TN[T]], v) * (CHOICE["w_rst"] + n_il * CHOICE["w_s"]) / c_line      # V/s, all line switches off at |VDS| = VDD (worst case)
    v_ref = CHOICE["frac_top"] * v * 8 / 7
    sig, gmid, j = noise(view, c, T, v)
    sig_os, raw_os = offset(view)
    if view in ("c01_tall_seg", "c04_lora_border"):
        v_unit = v_ref * cu / (8 * c_line)
    elif view == "a05_cap_sram":
        v_unit = v * cu / c_line
    else:
        v_unit = v * cu / (15 * c_line)
    lsb_v = v_unit * YLSB_TYP[view]
    dv = p_meta() * lsb_v
    t_cmp_dec = t_decision(CHOICE["cmp"][view], c, T, v, dv)
    t_logic = CHOICE["n_logic_fo4"] * f4
    r_drv = max(at_vdd(card["switch"][x]["ron_full_w"][c][TN[T]], v) for x in ("nfet_01v8_lvt", "pfet_01v8"))      # drivers pull to either rail
    t_cdac = prim.settle_time(r_drv / CHOICE["w_ref"], cs, 8)
    t_bit = t_cmp_dec + t_logic + max(t_cdac, 3 * f4)
    p = {"c_u": cu, "sigma_cu": sigma_cu(view), "t_bit": t_bit, "vdd_nom": v, "nbit": CHOICE["nbit"]}
    src = {"c_u": "CHOICE; bound: card.passives.fringe_mom met3+met4 over the cell", "sigma_cu": "MIM views: card.passives.mim_vpp_mismatch k_c at min size; fringe views: ASSUMED (paper, other process)",
           "t_bit": f"cmp.json decision time at dv {dv * 1e6:.2f} uV + {CHOICE['n_logic_fo4']} FO4 (card.logic.svt.fo x 1.07) + max(CDAC settle card.switch lvt ron, 3 FO4)",
           "vdd_nom": "spec corner", "nbit": "view default (8)"}
    if view == "a05_cap_sram":
        rp = at_vdd(card["switch"]["pfet_01v8"]["ron_full_w"][c][TN[T]], v) / CHOICE["w_drv_p"]
        p["t_cmp"] = 4 * f4 + prim.settle_time(rp, 7 * cu + CHOICE["w_drv_p"] * CJ, 8)
        p["t_sh"] = t_smp + nov
        p["c_par"] = nr * per_row
        p["sigma_adc"], p["sigma_os"] = sig / v_unit, sig_os / v_unit
        t_iss = 4 * (p["t_cmp"] + p["t_sh"] + p["nbit"] * t_bit)
        src.update(t_cmp="4 FO4 row drive + settle_time(card.switch.pfet_01v8.ron_full_w)", t_sh="settle_time(card.switch lvt ron at 0.3 VDD) + overlap")
    elif view == "n07_cap_bp_pipe":
        p["t_cmp"], p["t_sh"] = max(t_row, t_rst) + nov, t_cell + t_row + t_smp + nov
        p["c_par"] = nr * per_row
        p["sigma_adc"], p["sigma_os"] = sig / (4 * v_unit), sig_os / (4 * v_unit)       # LSB = YLSB_ship = 4 units; floor.py rescales to the layer's range
        p["e_dac"] = 2 * CHOICE["w_dac"] * CG * v * v + c_rw * (CHOICE["frac_top"] * v) ** 2
        t_iss = max(p["t_cmp"] + p["t_sh"], p["nbit"] * t_bit)
        src.update(t_cmp="max(cmp.json settle row (simulated), line reset) + overlap", t_sh="cmp.json settle cell + row + settle_time sampler + overlap", e_dac="card.switch gate C and wire C")
    else:
        p.update(c_tp=per_row, c_row=c_row, v_ref=v_ref, sigma_cmp=sig, sigma_osv=sig_os, n_il=n_il,
                 t_dac=max(t_row, t_rst) + nov, t_sh=t_cell + t_row + t_smp + nov, t_add=6 * f4,
                 e_dac=2 * CHOICE["w_dac"] * CG * v * v, e_cmp=2 * (float(CMP["sizes"]["big"]["cint"][:-1]) * 1e-15) * v * v)
        t_iss = max(p["t_dac"] + p["t_sh"], p["nbit"] * t_bit / n_il)
        src.update(c_tp="card.wires.met4 dense x cell pitch + (CDAC + comparator gate + samplers)/rows", c_row="card.wires.met3 dense x pitch + 3 cell-switch junctions",
                   v_ref="CHOICE: top level = frac_top x VDD (card.switch lvt ron vs level), |x| = 7 of 8", sigma_cmp="noise(): cmp.json slope, card glut, card.gamma",
                   sigma_osv="card.mismatch.nfet_01v8_lvt (Pelgrom), trim CHOICE", n_il="chosen in choose_n_il()", t_dac="max(cmp.json settle row, line reset) + overlap",
                   t_sh="cmp.json settle cell + row + sampler + overlap", t_add="6 FO4", e_dac="card.switch cgg_on_w", e_cmp="C_int VDD^2 per side")
    for k in ("sigma_adc", "sigma_os"):
        if k in p:
            src[k] = "noise()/offset() over the ADC LSB in volts"
    if "c_par" in p:
        src["c_par"] = "card.wires.met4 dense x pitch x rows + CDAC + comparator gate + samplers"
    info = dict(t_iss_s=t_iss, c_line_F=c_line, v_unit_V=v_unit, lsb_V=lsb_v, dv_resolve_V=dv, sigma_cmp_V=sig, gm_id=gmid, J_A_m=j, t_row_s=t_row, t_cell_s=t_cell,
                t_sample_s=t_smp, t_line_reset_s=t_rst, t_decision_s=t_cmp_dec, t_logic_s=t_logic, t_cdac_s=t_cdac, fo4_s=f4, offset_raw_V=raw_os, t_bit_s=t_bit, ktc_V=prim.ktc_vrms(c_line, T + 273.15), droop_V=droop * (t_cell + t_row + t_smp))
    return p, src, info



def optimize(view, n_force=None):
    """Widths that minimise the worst-corner t_iss (grid, then area at equal t_iss). Nothing typed: the grid is the only choice."""
    keys = ("w_dac", "w_cell", "w_s", "w_rst", "w_ref") if view != "a05_cap_sram" else ("w_s", "w_drv_p", "w_ref")
    grid = {"w_dac": (2, 4, 8), "w_cell": (0.42, 0.84, 1.68), "w_s": (5, 10, 20, 40), "w_rst": (10, 40, 80, 160, 320), "w_drv_p": (1, 2, 4), "w_ref": (2, 4, 8)}
    saved = {k: CHOICE[k] for k in ("w_dac", "w_cell", "w_s", "w_rst", "w_ref", "w_drv_p")}
    best = None
    for combo in itertools.product(*(grid[k] for k in keys)):
        for k, x in zip(keys, combo):
            CHOICE[k] = x
        n, _ = (n_force, {}) if n_force else choose_n_il(view)
        cr, r = worst_corner(view, n)
        key = (round(r[cr] * 1e12), area(view, n)["tile_um2"])
        if best is None or key < best[0]:
            best = (key, dict(zip(keys, combo)), n)
    CHOICE.update(saved)
    return best


def worst_corner(view, n_il):
    r = {(c, T, v): derive(view, c, T, v, n_il)[2]["t_iss_s"] for c in CORN for T in TEMPS for v in VDDS}
    return max(r, key=r.get), r


def choose_n_il(view):
    """Smallest n_il at which the slowest corner's t_iss stops falling: beyond it interleaving only adds area and input load. Model range 1..8."""
    if view in ("a05_cap_sram", "n07_cap_bp_pipe"):
        return 1, {}
    t = {}
    for n in range(1, 9):
        cr, r = worst_corner(view, n)
        t[n] = dict(corner="/".join(map(str, cr)), t_iss_s=r[cr], **{k: v for k, v in area(view, n).items() if k in ("tile_um2", "adc_um2")})
    return min(n for n in t if t[n]["t_iss_s"] <= min(x["t_iss_s"] for x in t.values()) * 1.0001), t


STD_UTIL, AN_UTIL, ARR_UTIL = 0.70, 0.80, 0.90          # AREA.md: standard cells 0.70 for everyone; analog 0.80 and array 0.90 are ASSUMED
T_FF, T_FA = 24, 28                                      # transistors per flip-flop / full adder: ASSUMED (dfxtp_1 is 20.02 um2 = 0.834 um2/T, the footprint A_T is 0.8455)


def ref_buffer(view, n_il, rows):
    """Reference buffers sized for settling, not ideal: gm = 9 ln2 C/t per buffer, I = gm / (gm/Id = 8 from the card's lvt table), W = I/J there, area = 4 x 2 DA(W) (OTA pair, tail, load: ASSUMED topology).
    Loads (all of them ASSUMED to need 1/2 LSB in half the phase): the row-DAC level bus of one tile (rows x row-wire C, the charge the DAC takes from it, shared by the 8 levels so each buffer sees all of it in the worst case)
    and the converters' CDAC references (n_il x columns x c_s in t_bit/2). For a05 there is no level bus. Static power = (buffers) I x 1.8 V."""
    c_row, c_rw = line_caps(view, n_il)[1], None
    bus = 0.0
    if view != "a05_cap_sram":
        c_rw = ncol(view) * (c_row + 7 * unit_c(view)) + 8 * CHOICE["w_dac"] * CJ
        bus = rows * c_rw
    cdac = n_il * ncol(view) * CHOICE["c_s"][view]
    gmid = 8.0
    lut = gmidw.Lut.load(str(KIT / f"nfet_01v8_lvt.tt.27.glut"))
    p = lut.at("gm_id", gmid, l=R["poly_width_min"]["value"] * 1e-6)
    out, i_tot, a_tot = {}, 0.0, 0.0
    t_phase = derive(view, "ss", -40, 1.62, n_il)[0].get("t_dac", derive(view, "ss", -40, 1.62, n_il)[0].get("t_cmp", 0.5e-9)) / 2
    for name, c, t in (("row level bus", bus, t_phase), ("CDAC references", cdac, derive(view, "ss", -40, 1.62, n_il)[2]["t_bit_s"] / 2)):
        gm = 9 * math.log(2) * c / t if c else 0.0
        i_ = gm / gmid
        w = i_ / p.jd * 1e6
        out[name] = dict(load_F=c, gm_S=gm, i_A=i_, w_um=w, area_um2=8 * DA(w) if w else 0.0)
        i_tot += i_
        a_tot += out[name]["area_um2"]
    return dict(detail=out, area_um2=a_tot, i_A=i_tot, p_W=i_tot * 1.8)


def inclusive_area(view, n_il):
    """AREA.md items 1..8 for one tile instance (NR rows x 4 columns), um2, each with its state. Standard-cell blocks at 0.70 utilisation."""
    a, g = area(view, n_il), geometry(view)
    nr, nc, nb = CHOICE["nr"][view], ncol(view), CHOICE["nbit"]
    ad = a["adc_detail_um2"]
    std = lambda t: t * A_T / STD_UTIL                                      # transistors -> placed area
    an = lambda x: x / AN_UTIL
    ref = ref_buffer(view, n_il, nr)
    n_adc = nc * n_il
    q_view = view in ("c01_tall_seg", "c04_lora_border")
    items = {
        "1 weight storage (4 SRAM bits, in cell)": ("included (in cell)", 0.0),
        "2 multiply cells, lines, dummy": ("included", a["cell_um2"] / ARR_UTIL + a["dummy_um2"] / ARR_UTIL),
        "3 row DAC / drivers + input registers + decode": ("estimated: DAC switches from area(); 4 FF per row shared by 64 tiles; 48T decode + 24T phase drive per row and tile",
                                              an(a["dac_um2"]) + std(nr * 4 * T_FF / 64 + (nr * 72 if q_view else nr * 8))),
        "4 converters: comparators, CDAC, logic": ("included; logic at 0.70", an((ad["comparator"] + ad["cdac"]) * n_adc) + std(0) + (ad["logic"] * n_adc) / STD_UTIL),
        "4 references: level bus and CDAC buffers": ("estimated (gm for 1/2 LSB settling)", an(ref["area_um2"])),
        "5 output range: digital 8x8 multiplier per column": ("estimated 64 FA per output", nc * std(64 * T_FA)),
        "6 recombination of passes (16-bit add + register) and block adders": ("estimated 16 x (FA + FF) per output; block adder share (nb-1)/nb", nc * std(16 * (T_FA + T_FF)) * (1 + (256 // nr - 1) / (256 // nr) if 256 // nr > 1 else 1)),
        "7 calibration and timing": ("estimated: 7 trim FF + 14T per converter, 10 % of converter logic for clocks", n_adc * std(7 * T_FF + 14) + 0.10 * ad["logic"] * n_adc / STD_UTIL),
        "8 routing, wells, taps": ("missing beyond the utilisation factors above", 0.0)}
    if view == "a05_cap_sram":
        items["6b per-plane shift-add (4 planes)"] = ("estimated 16 x (FA+FF) per output", nc * std(16 * (T_FA + T_FF)))
    tot = sum(v for _, v in items.values())
    return dict(items_um2={k: dict(state=s, um2=x) for k, (s, x) in items.items()}, total_um2=tot, tile_bare_um2=a["tile_um2"], ref_buffer=ref,
                total_mm2_256x256=tot * a["tiles_for_256x256"] / 1e6, ref_power_W_total=ref["p_W"] * a["tiles_for_256x256"])


def area(view, n_il):
    g, a, nr = geometry(view), adc_area(view), CHOICE["nr"][view]
    nc = ncol(view)
    cells = nr * nc * g["cell_um2"]
    dummy = nr * g["fringe_um2"] if CHOICE["lines"][view] == 1 else 0.0      # single-line views convert against a dummy line: one per tile, capacitors only
    dac = nr * 9 * DA(CHOICE["w_dac"]) if view != "a05_cap_sram" else 0.0    # a05 drives digital rails, no DAC
    adc = nc * n_il * a["total"] + (nc + 1) * DA(CHOICE["w_rst"])
    return dict(cell_um2=cells, cell_per_mac_um2=g["cell_um2"], dac_um2=dac, adc_um2=adc, adc_detail_um2=a, dummy_um2=dummy, tile_um2=cells + dummy + dac + adc,
                tiles_for_256x256=(256 // nr) * 64, cell_geometry=g, columns=nc)


def view_params(view):
    """Declared parameters of a view with their `from` range, read from the .va (and the socket)."""
    txt = (AIMC / "lib/aimc_socket_decl.vh").read_text() + (AIMC / f"arch/{view}.va").read_text()
    out = {}
    for m in re.finditer(r"^\s*parameter\s+(real|integer)\s+(\w+)\s*=.*?\bfrom\s*([\[(])\s*([^:\s]+)\s*:\s*([^\])\s]+)\s*([\])])", txt, re.M):
        out[m[2]] = (m[1], m[3], float(m[4]), math.inf if m[5] == "inf" else float(m[5]), m[6])
    return out


def check_ranges(view, p):
    d = view_params(view)
    for k, x in p.items():
        assert k in d, f"{view} does not declare {k}"
        typ, lo_b, lo, hi, hi_b = d[k]
        assert (x > lo if lo_b == "(" else x >= lo) and (x < hi if hi_b == ")" else x <= hi), (view, k, x, d[k])
        assert typ == "real" or x == int(x), (view, k, x)


def build(view, override=None, n_force=None):
    """One design of one view: override CHOICE, solve widths, n_il (or n_force), every corner, areas. CHOICE is restored."""
    saved = copy.deepcopy(CHOICE)
    for k_, v_ in (override or {}).items():
        CHOICE[k_] = v_
    for k_, v_ in START.items():
        CHOICE[k_] = v_
    noise.cache_clear()
    b = optimize(view, n_force)
    CHOICE.update(b[1])
    n, tab = choose_n_il(view) if not n_force else (n_force, {})
    cr, r = worst_corner(view, n)
    inc = inclusive_area(view, n)
    V = dict(n_il=n, widths=b[1], n_il_table=tab, area_um2=area(view, n), inclusive_area=inc, binding_corner_t_iss="/".join(map(str, cr)), corners={},
             choices={k_: copy.deepcopy(CHOICE[k_]) for k_ in ("c_u", "cap", "cmp", "nr", "c_s", "lines")})
    bind = {}
    for c in CORN:
        for T in TEMPS:
            for v in VDDS:
                p, src, info = derive(view, c, T, v, n)
                check_ranges(view, p)
                V["corners"][f"{c}/{T}/{v:g}"] = dict(params=p, info=info)
                V["source"] = src
                for kk, x in list(p.items()) + [("t_iss_s", info["t_iss_s"])]:
                    if kk not in ("vdd_nom", "nbit", "n_il"):
                        b_ = bind.setdefault(kk, [x, None, x, None])
                        if b_[1] is None or x < b_[0]: b_[0], b_[1] = x, f"{c}/{T}/{v:g}"
                        if b_[3] is None or x > b_[2]: b_[2], b_[3] = x, f"{c}/{T}/{v:g}"
    V["range_over_corners"] = {kk: dict(min=b_[0], min_corner=b_[1], max=b_[2], max_corner=b_[3]) for kk, b_ in bind.items()}
    CHOICE.clear(); CHOICE.update(saved)
    noise.cache_clear()
    return V


def main():
    out = dict(p_meta=p_meta(), kit=str(KIT.name), assumed=ASSUMED, choices={k: v for k, v in CHOICE.items()}, ylsb_typ=YLSB_TYP, views={})
    for view in VIEWS:
        out["views"][view] = build(view)
    # design B (study/AREA.md): for the views with options, the point with the best TOPS/mm2 (inclusive area, worst-corner t_iss) among the MIM comparator options; n_il 1..8
    out["views_B"], out["B_scan"] = {}, {}
    for view in ("c01_tall_seg", "c04_lora_border"):
        best = None
        for cmp_ in ("huge", "big"):
            for n_ in range(1, 9):
                V = build(view, dict(cmp={**CHOICE["cmp"], view: cmp_}), n_force=n_)
                t = V["corners"][V["binding_corner_t_iss"]]["info"]["t_iss_s"]
                tops = 65.536 / (t * 1e9)                                              # 2 K N / (2 passes x t_iss) for the 6-bit word, TOPS (floor passes = 2 for Q views)
                val = tops / V["inclusive_area"]["total_mm2_256x256"]
                out["B_scan"][f"{view}/{cmp_}/{n_}"] = dict(t_iss_ns=t * 1e9, tops_A=tops, inclusive_mm2=V["inclusive_area"]["total_mm2_256x256"], tops_per_mm2=val)
                if best is None or val > best[0]:
                    best = (val, cmp_, n_, V)
        out["views_B"][view] = best[3]
    # checks that a wrong wiring of the derivation would break
    c01 = out["views"]["c01_tall_seg"]["corners"]
    assert c01["ss/-40/1.62"]["info"]["t_iss_s"] > c01["tt/27/1.8"]["info"]["t_iss_s"] > c01["ff/-40/1.98"]["info"]["t_iss_s"]
    for view in VIEWS:
        x = out["views"][view]["corners"]["tt/27/1.8"]
        assert x["info"]["c_line_F"] > CHOICE["nr"][view] * 7 * unit_c(view)
        assert x["info"]["sigma_cmp_V"] > 1e-5 and x["params"]["t_bit"] > x["info"]["t_decision_s"]
        a = out["views"][view]["area_um2"]
        assert abs(a["tile_um2"] - a["cell_um2"] - a["dummy_um2"] - a["dac_um2"] - a["adc_um2"]) < 1e-6
        hot, cold = (out["views"][view]["corners"][f"tt/{T}/1.8"]["info"]["ktc_V"] for T in (125, -40))
        assert hot > cold
    assert abs(at_vdd({"1.8": 2.0, "1.98": 2.0}, 1.95) - 2.0) < 1e-12
    h = [x["err"] for x in CMP["held_out"].values()]
    assert all(e is not None and abs(e) < 0.05 for e in h), h                     # interpolation of decision times, points not in the grid
    (HERE / "params.json").write_text(json.dumps(out, indent=1))
    for view in VIEWS:
        V = out["views"][view]
        for k in ("tt/27/1.8", V["binding_corner_t_iss"]):
            i, p = V["corners"][k]["info"], V["corners"][k]["params"]
            print(f"{view:16s} {k:12s} n_il {V['n_il']} t_iss {i['t_iss_s']*1e9:6.2f} ns t_bit {p['t_bit']*1e12:5.0f} ps  C_line {i['c_line_F']*1e15:5.0f} fF  LSB {i['lsb_V']*1e6:6.0f} uV  "
                  f"sig_cmp {i['sigma_cmp_V']*1e6:4.0f} uV (gm/Id {i['gm_id']:.1f})  tile {V['area_um2']['tile_um2']:.0f} um2")
    print("self-check ok; held-out errors", [round(e, 4) for e in h])


if __name__ == "__main__":
    main()
