"""Phase 2, charge pipelined family (n01_ascpa, n04_hybrid_msb, n08_casp): card in, view parameters out. No argument: asserts + params.json.
usage: python3 derive.py [kit_dir]   (default flow/kit/sky130A)   needs results/sim/raw.json (decks.py), results/digital.json (digital.py)
Every timing is the sum of simulated settling/decision times and card FO4 gate delays; sizes are intents (INTENTS), not kit numbers. ASSUMED lists every
non-card, non-literature number."""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "flow"))
import prim
KIT = Path(sys.argv[1] if len(sys.argv) > 1 and "/" in sys.argv[1] else HERE.parents[1] / "flow/kit/sky130A")
CARD = json.load(open(KIT / "card.json"))
SIM = {(r["proc"], r["temp"], r["vdd"]): r["m"] for r in json.load(open(HERE / "results/sim/raw.json"))}
DIG = json.load(open(HERE / "results/digital.json"))
# ------------------------------------------------------------------------------------------------ intents (sizes, counts; per view). Widths in um, same as decks.py DES
INTENTS = {
    "n01_ascpa": dict(units_line=112, nbit=8, cdac_units=128, w_sw=24, w_rst=320, deck="n01"),
    "n04_hybrid_msb": dict(units_line=48, nbit=7, cdac_units=64, w_sw=16, w_rst=160, deck="n04"),
    "n08_casp": dict(units_line=48, nbit=7, cdac_units=64, w_sw=16, w_rst=160, deck="n04"),
}
META = 1e-3             # V_meta / LSB: one decision in a conversion is this close to its threshold; bounded by a forced decision after timeout (the code error is then <= 1 LSB)
SUB = 15                # a weight unit is 15 sub-unit capacitors (4-bit input, binary, digital drive)
ASSUMED = {
    "FO4 margin 1.07": "card FO4 is 3 to 7 % fast (ASK 8): every FO4 is multiplied by 1.07",
    "gates per SAR cycle 3": "bit latch + driver input after the comparator, ready detect before the next: structure, not a kit number",
    "non-overlap gap 2 FO4": "two gaps per hop",
    "W_LOGIC overhead 1.3": "routing/utilisation over cell logic and ADC active area",
    "TILE overhead 1.15": "clock distribution, decap, bias over the summed block areas",
    "trim": "comparator offset trim 6 bit over +-3 sigma, residual plus 10 % of the untrimmed sigma as drift",
    "CDAC reference": "CDAC switches to a reference rail of the needed full scale; the rail is ideal (no settling, no noise)",
    "bottom-plate CM shift": "after sampling the CDAC bottom plates step by +0.55 VDD so that the NMOS-input comparator works; one extra CDAC step",
    "wire capacitance variation 10 %": "over the rule-based wire capacitance (sigma_cp, alpha spread)",
    "row-to-column digital input bits": "each row drives its sub-units with a 4-bit digital word through gates in the cell; driver sized W_drv (intent)",
}

# ------------------------------------------------------------------------------------------------ card accessors
PROC = ("tt", "ss", "ff", "sf", "fs")
CT = {-40: "m40", 27: "27", 125: "125"}
VK = {1.62: "1.62", 1.8: "1.8", 1.95: "1.8", 1.98: "1.98"}   # card has 1.62/1.8/1.98; 1.95 uses the slower 1.8 (conservative)
NL = CARD["switch"]["nfet_01v8_lvt"]

def fo4(proc, t, v):
    f = CARD["logic"]["lvt"]["fo"][proc][CT[t]][VK[v]]
    return 1.07 * f["tp_fo4"]

# MIM: C = a A + p P (F/um2, F/um) solved from the card's 1x1 and 2x2 cells
def mim_fit():
    c = CARD["passives"]["mim"]["cap_mim_m3_1"]
    c1, c2 = c["1x1"]["C_F"], c["2x2"]["C_F"]
    # side s: A = s^2, P = 4 s:  c1 = a + 4 p;  c2 = 4 a + 8 p
    p = (4 * c1 - c2) / 8
    return c1 - 4 * p, p
A_MIM, P_MIM = mim_fit()
C_SUB = A_MIM + 4 * P_MIM                                     # smallest MIM (1x1 um, rule min_width 1.0 um): card 2.642 fF
C_CELL = SUB * C_SUB                                         # capacitor of one weight unit
def side_for(c):
    """Side of a square MIM plate of capacitance c (F): a s^2 + 4 p s = c."""
    return (-4 * P_MIM + math.sqrt(16 * P_MIM ** 2 + 4 * A_MIM * c)) / (2 * A_MIM)
MIM_S = CARD["rules"]["mim"]["cap_mim_m3_1"]["min_space"]["value"]
KC = max(x["k_c_rel_sqrtum2"] for x in CARD["passives"]["mim_vpp_mismatch"]["cap_mim_m3_1"])   # sigma(dC/C) sqrt(A) um, largest of the four card sizes
WIRE = CARD["wires"]["met4"]["magic_dense"]["c_total_aF_per_um"] * 1e-18                      # F/um, line wire

def arm_groups(weight_units):
    """Plates of one arm: one per (weight bit, input bit) group; group value 2^a * 2^b sub-units, sub = one 1x1 MIM. Returns (footprint um2, sub-units)."""
    area, n = 0.0, 0
    for w in weight_units:
        for a in (1, 2, 4, 8):
            c = C_SUB * w * a
            s = side_for(c)
            area += (s + MIM_S) ** 2
            n += w * a
    return area, n
CELL_W = {"n01_ascpa": (1, 2, 4), "n04_hybrid_msb": (1, 2), "n08_casp": (1, 2)}
ARM = {v: arm_groups(w) for v, w in CELL_W.items()}

# ------------------------------------------------------------------------------------------------ physics of one view at one corner
def avt_pair(w, l, dev="nfet_01v8_lvt"):
    return prim.avt_at(CARD["mismatch"][dev], w, l)["avt_single_Vum"] * math.sqrt(2)

def line_cap(view):
    """Physical capacitance of one line: 16 rows of weight units, wire (cell pitch from the cell area), switch junctions."""
    I = INTENTS[view]
    caps = NL["caps"]["0.9"]
    cell_pitch = math.sqrt(cell_area(view))
    wire = WIRE * 16 * cell_pitch
    jn = caps["c_drain_fixed_w"] * (I["w_rst"] + I["w_sw"] * 8)          # reset switch + 8 ADC switches (input loading of the interleaving)
    return I["units_line"] * C_CELL + wire + jn, wire, jn

W_LARGEST = {"n01_ascpa": (6.0, 32), "n04_hybrid_msb": (3.0, 16), "n08_casp": (3.0, 16)}   # driver width um of the largest group, and its sub-units: 2+4 / 1+2 (decks.py)

def drv_width(view):
    """Total in-cell driver width of one arm (um): scaled with the capacitance of each group."""
    w, n = W_LARGEST[view]
    return w * ARM[view][1] / n

def cell_area(view):
    """Cell footprint: the MIM plates sit above the cell logic, so the larger of the two (um2)."""
    A = DIG["cell_areas_um2"]
    mim = 2 * ARM[view][0]
    if view == "n01_ascpa":
        logic = 4 * A["dlxtp_1"] + 2 * 12 * A["nand2_1"]
    else:
        logic = 4 * A["dlxtp_1"] + 2 * 8 * A["nand2_1"]
    drv = 2 * drv_width(view) * CARD["rules"]["contacted_poly_pitch"]["value"]            # finger pitch x total width
    return max(mim, 1.3 * (logic + drv))

def noise_comp(proc, t, v):
    """Input-referred noise of the comparator (V rms): prim.comparator_noise with the lvt device's gamma at gm/Id 10 (card.gamma, L 0.15)."""
    g = CARD["gamma"]["data"]["nfet_01v8_lvt"]["0.15"]
    gm_id = g["gm_S"] / g["id_A"]
    c_int = NL["caps"]["0.9"]["c_drain_fixed_w"] * (8 + 4) + NL["caps"]["0.9"]["cgg_on_w"] * 4 + 2e-15
    return prim.comparator_noise(gm_id, g["gamma"], c_int, 0.5, 273.15 + t)

def t_dec(m, v):
    """Comparator decision time at overdrive v (V) from the simulated points at 0.5 mV and 8 mV (log law); clamped at the 8 mV value for larger overdrive."""
    tau = (m["td0"] - m["td1"]) / math.log(16)
    return m["td1"] + (tau * math.log(8e-3 / v) if v < 8e-3 else 0.0)

def corner(view, proc, t, v):
    I = INTENTS[view]
    m = SIM[(proc, t, v)]
    f = fo4(proc, t, v)
    D = I["deck"]
    nb = I["nbit"]
    Cl, wire, jn = line_cap(view)
    Cs = I["cdac_units"] * C_SUB
    # voltage per product unit at the ADC input (on the CDAC after the hop), and the model's alpha and c_u
    v_unit = C_CELL * v / (15 * (Cl + Cs))
    alpha = Cs / (Cl + Cs)
    c_u = alpha * C_CELL
    # timing (s)
    t_nov = 2 * f
    t_reset, t_row, t_share = m["tq" + D], 2 * f + m["tc" + D], m["ts" + D]     # row latch/NAND path 2 gate delays, then the cell driver
    t_dac = max(m["tbup" + D], m["tbdn" + D])
    t_rst_c = max(m["tr0"], m["tr1"])                      # comparator reset (time from clock edge to outputs re-joined within 10 % of VDD)
    t_hop = t_reset + t_row + t_share + 2 * t_nov
    t_log = 3 * f
    LSB4 = 4 * v_unit                                       # volts of one output LSB at YLSB = 4 (n04/n08), the shipped n01 unit
    v_lsb = 4 * v_unit if view != "n01_ascpa" else 4 * v_unit
    meta_V = META * v_lsb
    tau = (m["td0"] - m["td1"]) / math.log(16)
    t_meta = tau * math.log(1 / META)                       # extra time of the one near-metastable decision
    t_conv = 0.0
    for k in range(nb):
        vk = v_lsb / 2 * 2 ** (nb - 1 - k)                  # residue half-range at bit k
        t_conv += t_dec(m, vk) + t_log + max(t_dac, t_rst_c)
    t_up = t_dac + t_nov                                    # bottom-plate common-mode step after sampling
    t_ch = (t_row + t_share + t_nov) + t_up + t_conv + t_meta + 2 * f
    t_bit = t_ch / nb
    # noise, mismatch (in LSB of 4 product units)
    sv = noise_comp(proc, t, v)
    nu = I["cdac_units"]
    su_unit = KC / math.sqrt(1.0)                          # 1 um2 plates (card smallest measured 4 um2: extrapolated)
    inl = 0.5 * math.sqrt(nu) * su_unit                     # LSB rms of the converter's static error, unit-cap mismatch only
    sigma_adc = math.sqrt(sv ** 2 / LSB4 ** 2 + inl ** 2)
    vos = avt_pair(8, 0.15) / math.sqrt(8 * 0.15)           # untrimmed comparator offset sigma (input pair 8/0.15)
    trim_step = 6 * vos / 2 ** 6
    sigma_os = math.sqrt((trim_step / math.sqrt(12)) ** 2 + (0.1 * vos) ** 2) / LSB4
    # charge injection of the sampling switch: mismatch of half the channel charge, two lines independent
    cgg = NL["caps"]["0"]["cgg_on_w"]
    svt = avt_pair(I["w_sw"], 0.15) / math.sqrt(2) / math.sqrt(I["w_sw"] * 0.15)
    q_unit = c_u * v / 15
    sigma_ci = 0.5 * cgg * I["w_sw"] * svt / q_unit
    # capacitor mismatch
    A_unit = C_CELL / (2e-15)                               # um2 of one weight unit, at 2 fF/um2 (card 5x5 cell density 2.13 fF/um2)
    sigma_cu = KC / math.sqrt(A_unit)
    dac_inl = (math.sqrt(8) / SUB * KC / math.sqrt(1.0)) / math.sqrt(16)   # one code-8 boundary error per cell, 16 rows averaged
    wire_frac = wire / (Cl + Cs)
    sigma_alpha = math.sqrt((KC / math.sqrt(Cl / 2e-15) * (1 - alpha)) ** 2 + (0.1 * wire_frac) ** 2)
    # common alpha shift with corner: junction capacitance moves with process, MIM does not (same plates)
    jf = jn / (Cl + Cs)
    pc = NL["caps_by_corner"][proc]["0"]["c_drain_fixed_w"] / NL["caps_by_corner"]["tt"]["0"]["c_drain_fixed_w"] - 1 if "caps_by_corner" in NL else 0.0
    alpha_drift = -pc * jf
    # energy per event (J)
    gates = 4 * 2 * sum(1 for _ in CELL_W[view]) * 4                      # NAND inputs per input bit: 4 columns x 2 arms x weight bits x 4 bits
    cin = CARD["logic"]["lvt"]["fo"]["tt"]["27"]["1.8"]["cin_F"]          # gate cap of a minimum lvt inverter (card), one NAND input
    wdrv_cell = 2 * drv_width(view)                                       # both arms, um
    e_dac = (gates * cin * 4 + WIRE * 4 * 4 * math.sqrt(cell_area(view)) + 0.5 * 4 * wdrv_cell * cgg) * v * v
    e_hop = cgg * (I["w_sw"] + I["w_rst"]) * v * v                                             # sampling and reset switch gates, once per hop and line
    e_comp = cgg * (8 * 3 + 4 * 4 + 2 * 2 + 4 * 2) * v * v                                     # comparator: all gate widths of the deck in one cycle (W 8,8,8,4x4,2,2,4,4)
    return dict(view=view, proc=proc, temp=t, vdd=v, fo4=f, t_reset=t_reset, t_row=t_row, t_share=t_share, t_nov=t_nov, t_hop=t_hop, t_dac=t_dac,
                t_dec_lsb=t_dec(m, v_lsb / 2), tau=tau, t_meta=t_meta, t_log=t_log, t_conv=t_conv, t_up=t_up, t_ch=t_ch, t_bit=t_bit, nbit=nb,
                t_rst_c=t_rst_c, v_unit=v_unit, LSB4_V=LSB4, sigma_adc=sigma_adc, sigma_os=sigma_os, sigma_ci=sigma_ci, sigma_cu=sigma_cu, dac_inl=dac_inl,
                sigma_alpha=sigma_alpha, alpha_drift=alpha_drift, alpha=alpha, c_u=c_u, c_pk=Cs, Cl=Cl, Cs=Cs, wire=wire, jn=jn, noise_V=sv, inl_lsb=inl,
                e_dac=e_dac, e_hop=e_hop, e_comp=e_comp)

# ------------------------------------------------------------------------------------------------ digital part of the hybrid (liberty)
HD = CARD["logic"]["hd"]["fo"]

def hd_ratio(proc, t, v):
    """Speed of sky130_fd_sc_hd at a corner relative to tt 27 C 1.8 V, from the card's hd FO4 (hd inverters: the logic family of the liberty files)."""
    return HD[proc][CT[t]][VK[v]]["tp_fo4"] / HD["tt"]["27"]["1.8"]["tp_fo4"]

def dig(P, proc, t, v):
    """(stage delay + clock-to-Q + setup, area um2) of the pipelined (P = 1) or combinational (P = 0) column at a corner: the liberty values of tt_025C_1v80
    (the only lib at tt) scaled with the card's hd FO4 ratio. Checked against the ss and ff libraries (self_check)."""
    r = DIG["tt_025C_1v80"]
    s = hd_ratio(proc, t, v)
    return s * (r[f"P{P}"]["delay_s"] + r["clk_to_q_s"] + r["setup_s"]), r[f"P{P}"]["area_um2"]

# ------------------------------------------------------------------------------------------------ tile area (um2)
def adc_area(view):
    A, I = DIG["cell_areas_um2"], INTENTS[view]
    nb = I["nbit"]
    # per bit: 2 flops, 2 nand2, 2 inv (async latch + switch driver); comparator devices at one contacted pitch (W 52 um x (pitch)); 6 trim latches; clock buffers 8 inverters
    active = nb * (2 * A["dfxtp_1"] + 2 * A["nand2_1"] + 2 * A["inv_1"]) + 52 * (CARD["rules"]["contacted_poly_pitch"]["value"] + 0.55) + 6 * A["dlxtp_1"] + 8 * A["inv_1"]
    cdac = 2 * I["cdac_units"] * (1.0 + MIM_S) ** 2
    return max(1.3 * active, cdac)

def area(view, n_il, digital=None):
    I = INTENTS[view]
    cells = 64 * cell_area(view) + (16 * arm_groups((1,))[0] if view == "n08_casp" else 0)
    nadc = 4 * n_il + (1 if view == "n08_casp" else 0)
    adc = nadc * adc_area(view)
    drv = 16 * 4 * 8 * DIG["cell_areas_um2"]["inv_1"] * 1.3                                    # 8 inverters of drive per row-bit line, liberty area
    sw = (8 + (2 if view == "n08_casp" else 0)) * (I["w_rst"] + n_il * I["w_sw"]) * CARD["rules"]["contacted_poly_pitch"]["value"] * 1.3
    d = digital["area"] if digital else 0.0
    b = dict(cells=cells, adc=adc, row_drivers=drv, switches=sw, digital=d)
    b["overhead"] = 0.15 * sum(b.values())
    return sum(b.values()), b

# ------------------------------------------------------------------------------------------------ design (fixed per view): converters per column and digital copies
def t_issue(view, r, n_il):
    """Issue interval (s) the model computes, without the digital part."""
    nb = INTENTS[view]["nbit"]
    if view == "n04_hybrid_msb":
        return max(r["t_reset"] + r["t_row"] + r["t_nov"] + r["t_share"] + r["t_nov"] + r["t_dec_lsb"] + r["t_rst_c"], nb * r["t_bit"])
    return max(r["t_hop"], nb * r["t_bit"] / n_il)

CORNERS = [(p, t, v) for p in PROC for t in (-40, 27, 125) for v in (1.62, 1.8, 1.95, 1.98)]

def design(view):
    """n_il (largest converters per column that any corner needs to keep up with the hop, up to the view's 8) and the digital slice (pipelined or not, copies)
    that keeps up with the issue interval at every corner. One tile: the area is the same at every corner."""
    nb = INTENTS[view]["nbit"]
    rs = {c: corner(view, *c) for c in CORNERS}
    n_il = 1 if view == "n04_hybrid_msb" else min(8, max(math.ceil(nb * r["t_bit"] / r["t_hop"] - 1e-9) for r in rs.values()))
    # the interleaving is limited by the view's range [1:8]: beyond it the conversion limits the issue interval
    need = {c: t_issue(view, r, n_il) for c, r in rs.items()}
    dig_ = None
    if view != "n01_ascpa":
        for P in (0, 1):
            M = 1
            for c, need_c in need.items():
                T, A = dig(P, *c)
                M = max(M, math.ceil(T / need_c - 1e-9))
            T, A = dig(P, "tt", 27, 1.8)
            area = M * (4 * A - 3 * 64 * DIG["cell_areas_um2"]["dfxtp_1"])
            if dig_ is None or area < dig_["area"]:
                dig_ = dict(P=P, M=M, area=area)
    return dict(n_il=n_il, dig=dig_, rs=rs, need=need)

_DESIGN = {}
def design_of(view):
    if view not in _DESIGN:
        _DESIGN[view] = design(view)
    return _DESIGN[view]

# ------------------------------------------------------------------------------------------------ parameters of one view at one corner
def params(view, proc, t, v, ref_every=64):
    """Parameters at one corner of the tile that `design` fixes. Returns (parameters, area um2, area breakdown, detail)."""
    D_ = design_of(view)
    r = D_["rs"][(proc, t, v)]
    nb = INTENTS[view]["nbit"]
    n_il = D_["n_il"]
    t_need = t_issue(view, r, n_il)
    d = None
    if D_["dig"]:
        T = dig(D_["dig"]["P"], proc, t, v)[0]
        d = dict(P=D_["dig"]["P"], M=D_["dig"]["M"], T_dig=T, area=D_["dig"]["area"], lib="tt_025C_1v80 scaled by card hd FO4")
        t_need = max(t_need, T / d["M"])
    e_dmac = DIG["tt_025C_1v80"]["P1"]["energy"]["E_per_vector_J"] / 16 * (v / 1.8) ** 2
    if view == "n01_ascpa":
        p = dict(n_st=1, c_u=r["c_u"], sigma_cu=r["sigma_cu"], dac_inl=r["dac_inl"], c_pk=r["c_pk"], alpha=r["alpha"], sigma_alpha=r["sigma_alpha"],
                 alpha_drift=r["alpha_drift"], sigma_ci=r["sigma_ci"], t_hop=r["t_hop"], nbit=nb, t_bit=r["t_bit"], n_il=n_il, sigma_os=r["sigma_os"],
                 sigma_adc=r["sigma_adc"], e_dac=r["e_dac"], e_hop=r["e_hop"])
    elif view == "n04_hybrid_msb":
        # the model merges line and converter loading into one c_line: c_par = CDAC sampling capacitance + wire + junctions
        c_par = r["Cs"] + r["wire"] + r["jn"]
        sigma_cp = math.sqrt((KC / math.sqrt(c_par / 2e-15)) ** 2 + (0.1 * r["wire"] / c_par) ** 2 + (r["alpha_drift"] * (r["Cl"] + r["Cs"]) / c_par) ** 2)
        sigma_cc = r["noise_V"] / r["v_unit"]
        p = dict(c_u=C_CELL, sigma_cu=r["sigma_cu"], c_par=c_par, sigma_cp=sigma_cp, dac_inl=r["dac_inl"],
                 t_cmp=r["t_reset"] + r["t_row"] + r["t_nov"], t_sh=r["t_share"] + r["t_nov"], t_cc=r["t_rst_c"] + r["t_dec_lsb"],
                 t_add=6 * d["T_dig"], nbit=nb, t_bit=r["t_bit"], sigma_os=r["sigma_os"], sigma_adc=r["sigma_adc"], sigma_cc=sigma_cc,
                 e_dac=r["e_dac"], e_dmac=e_dmac, e_cc=r["e_comp"])
    else:
        p = dict(n_st=1, c_u=r["c_u"], sigma_cu=r["sigma_cu"], dac_inl=r["dac_inl"], c_pk=r["c_pk"], alpha=r["alpha"], sigma_alpha=r["sigma_alpha"],
                 alpha_drift=r["alpha_drift"], sigma_ci=r["sigma_ci"], ref_every=ref_every, t_hop=max(r["t_hop"], d["T_dig"] / d["M"]), nbit=nb,
                 t_bit=r["t_bit"], n_il=n_il, sigma_os=r["sigma_os"], sigma_adc=r["sigma_adc"], e_dac=r["e_dac"], e_hop=r["e_hop"], e_dmac=e_dmac, t_add=6 * d["T_dig"])
    p["vdd_nom"] = v
    tot, br = area(view, n_il, d)
    info = dict(r, n_il=n_il, t_need=t_need, digital=d, e_dmac=e_dmac)
    return p, tot, br, info


def self_check():
    # MIM fit reproduces the card's other plates
    c = CARD["passives"]["mim"]["cap_mim_m3_1"]
    for k in ("5x5", "10x10", "20x20"):
        s = float(k.split("x")[0])
        est = A_MIM * s * s + P_MIM * 4 * s
        assert abs(est / c[k]["C_F"] - 1) < 0.02, (k, est, c[k]["C_F"])
    assert abs(C_SUB / 2.642e-15 - 1) < 0.01
    assert abs(side_for(C_SUB) - 1.0) < 1e-9 and abs(A_MIM * side_for(C_CELL) ** 2 + P_MIM * 4 * side_for(C_CELL) - C_CELL) < 1e-22
    for v, g in ARM.items():
        assert g[1] == 15 * sum(CELL_W[v]), (v, g)                    # sub-units per arm: 15 (all x bits) x sum of weight bits
        assert INTENTS[v]["units_line"] == 16 * sum(CELL_W[v])          # one arm, 16 rows
    # decision-time law: monotone, and equal to the simulated point at the anchor voltages
    m = SIM[("tt", 27, 1.8)]
    assert abs(t_dec(m, 8e-3) - m["td1"]) < 1e-15 and abs(t_dec(m, 0.5e-3) - m["td0"]) < 1e-15 and t_dec(m, 1e-4) > m["td0"]
    # corners: at the slow cold low corner the comparator is slower than at tt, and the hop is longer
    a = corner("n08_casp", "ss", -40, 1.62); b = corner("n08_casp", "tt", 27, 1.8)
    assert a["t_conv"] > b["t_conv"] and a["t_hop"] > b["t_hop"]
    assert 0 < b["alpha"] <= 1 and b["c_u"] < C_CELL
    for v in INTENTS:
        for c in (("tt", 27, 1.8), ("ss", -40, 1.62), ("fs", 125, 1.62)):
            q = corner(v, *c)
            I = INTENTS[v]
            # every row on at full input: the line charge, shared over line + CDAC, stays below the supply (passive, linear)
            assert I["units_line"] * C_CELL * c[2] / (q["Cl"] + q["Cs"]) < c[2]
            # the converter's full scale +-2^(nbit-1) LSB (at LSB = 4 product units) fits in the CDAC's differential range +-VDD (CDAC step = VDD * unit / array)
            assert 2 ** (I["nbit"] - 1) * q["LSB4_V"] < c[2]
            # the parts add up
            assert abs(q["t_hop"] - (q["t_reset"] + q["t_row"] + q["t_share"] + 2 * q["t_nov"])) < 1e-18
            assert abs(q["t_nov"] - 2 * fo4(*c)) < 1e-18
            # a conversion takes longer than its decision times, and includes the metastability time
            assert q["t_ch"] > q["t_conv"] + q["t_meta"] > q["t_conv"]
            # line and array capacitances: alpha and the model's c_u consistent with the physical capacitor
            assert abs(q["alpha"] * C_CELL / q["c_u"] - 1) < 1e-12
            assert abs(q["v_unit"] - C_CELL * c[2] / 15 / (q["Cl"] + q["Cs"])) < 1e-18
    # digital scaling (card hd FO4) against the liberty files of the same corner: stage delay of P1, ratio to tt
    for lib, c in (("ss_n40C_1v60", ("ss", -40, 1.62)), ("ff_n40C_1v95", ("ff", -40, 1.95))):
        real = DIG[lib]["P1"]["delay_s"] / DIG["tt_025C_1v80"]["P1"]["delay_s"]
        est = hd_ratio(*c)
        assert abs(est / real - 1) < 0.2, (lib, real, est)
    # params inside the views' ranges is checked by floor.py's engine at run time; here only signs and integers
    for v in INTENTS:
        p, A, b, info = params(v, "ss", -40, 1.62)
        assert p["nbit"] == INTENTS[v]["nbit"] and A > 0
        assert all(isinstance(x, (int, float)) and math.isfinite(x) for x in p.values()), v
    print("self-check ok")

def main():
    self_check()
    out = {"assumed": ASSUMED, "intents": INTENTS, "kit": str(KIT), "card_sha256": __import__("hashlib").sha256((KIT / "card.json").read_bytes()).hexdigest(), "views": {}}
    corners = CORNERS
    for view in INTENTS:
        d = {}
        for c in corners:
            p, A, br, info = params(view, *c)
            d["%s/%d/%g" % c] = {"params": p, "area_um2": A, "area_breakdown_um2": br,
                                 "info": {k: info[k] for k in ("t_hop", "t_bit", "t_conv", "t_ch", "t_dac", "t_row", "t_share", "t_reset", "t_rst_c", "tau", "t_meta", "n_il", "LSB4_V", "noise_V", "inl_lsb", "alpha", "e_comp")}}
            if info["digital"]:
                d["%s/%d/%g" % c]["info"]["digital"] = {k: info["digital"][k] for k in ("P", "M", "T_dig", "area", "lib")}
        # area is fixed by the design: the tile must be built for the worst corner: n_il and digital copies from it
        out["views"][view] = {"corners": d}
    json.dump(out, open(HERE / "params.json", "w"), indent=1)

if __name__ == "__main__":
    main()
