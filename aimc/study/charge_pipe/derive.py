"""Charge pipelined family: kit card + deck measurements in, view parameters out. `python3 derive.py [kit_dir]` runs the asserts and writes params.json.
Inputs: card.json (through prim.py and geom.py), results/sim/raw.json (decks.py), results/digital.json (digital.py), results/line_stats.json (line_stats.py)."""
import hashlib, json, math, sys
import geom as G
import sizes
from geom import CARD, HERE, KIT
sys.path.insert(0, str(HERE.parents[1] / "flow"))
import prim
SIM = {(r["proc"], r["temp"], r["vdd"]): r["m"] for r in json.load(open(HERE / f"results/sim/raw{G.SFX}.json"))}
DIG = json.load(open(HERE / "results/digital.json"))
LIBA = DIG["cell_areas_um2"]
EN = json.load(open(HERE / "results/energy.json"))
CORNERS = [(p, t, v) for p in ("tt", "ss", "ff", "sf", "fs") for t in (-40, 27, 125) for v in (1.62, 1.8, 1.95, 1.98)]
TT, TT0 = (0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5, 0.6, 0.8, 1.0, 1.5, 2.4), ("tt", 27, 1.8)
TB, LEV = (0.3, 0.5, 0.8, 1.2, 2, 3, 5, 10), (0.05, 0.10, 0.15, 0.20, 0.25)
VIEWS = {"n01_ascpa": "n01", "n04_hybrid_msb": "lsb", "n08_casp": "lsb"} if G.NR == 16 else {"n01_ascpa": "n01"}   # n04 and n08 keep YLSB = 4 and NR 16
NL = CARD["switch"]["nfet_01v8_lvt"]["caps"]
KC = max(x["k_c_rel_sqrtum2"] for x in CARD["passives"]["mim_vpp_mismatch"]["cap_mim_m3_1"])       # largest of the card's four sizes
DENS = CARD["passives"]["mim"]["cap_mim_m3_1"]["5x5"]["density_F_um2"]
CT, VK = {-40: "m40", 27: "27", 125: "125"}, {1.62: "1.62", 1.8: "1.8", 1.95: "1.8", 1.98: "1.98"}  # the card has no 1.95 V row: 1.8 V (slower)
A = dict(fo4=1.07, gates_cycle=3, gates_row=2, nov=2, meta=1e-3, trim_bits=6, drift=0.1, wirevar=0.1, dv_int=0.5, c_int_wire=2e-15, util=1.3, ovh=0.15, act=0.5, rowbuf=8, lat=2)
ASSUMED = {
 "fo4 1.07": "upper end of ASK 8's 3 to 7 % (measured by the orchestrator, not by me)", "gates_cycle 3": "FO4 delays from comparator output to CDAC switch, per bit",
 "gates_row 2": "FO4 delays from row latch to cell driver", "nov 2": "FO4 per non-overlap gap", "lat 2": "FO4 for the output latch",
 "meta 1e-3": "near-metastable overdrive resolved, in units of one product unit; below it a timeout forces the decision (error <= 1 LSB): that logic is not designed",
 "trim_bits 6, drift 0.1": "comparator offset trim over +-3 sigma; residual drift 10 % of the untrimmed sigma", "wirevar 0.1": "line-to-line wire capacitance variation",
 "dv_int 0.5 V, c_int_wire 2 fF": "comparator integration swing and node wiring; also 2 fF / 6 fF node loads in decks.py", "util 1.3, ovh 0.15": "area utilisation and tile overhead",
 "act 0.5": "activity of the in-cell drivers", "rowbuf 8": "inverters per row and input bit",
 "CDAC reference": "ideal rail, no settling or noise; its generator has no area or power here", "CM shift": "CDAC bottom plates lift the samples to the 0.6 VDD common mode of the comparator deck",
 "sizes": "every width and count in geom.py is an intent, chosen by me; three were changed after seeing deck results (record.md)",
 "forced decisions, redundancy, clock generation": "not designed", "fringe": "no layout: wires at card dense C and R, no via or contact R"}

N01_LSB = float(__import__("os").environ.get("N01_LSB", "1"))          # output LSB of n01 in product units that the timing must resolve: 1 = calibrated per tile, 4 = one fixed LSB for every tile and pass

def fo4(c):
    return A["fo4"] * CARD["logic"]["lvt"]["fo"][c[0]][CT[c[1]]][VK[c[2]]]["tp_fo4"]

def t_dec(m, v):
    """Decision time at overdrive v: log-linear through the simulated 10 uV, 0.5 mV, 8 mV; below 10 uV with the slope of the lower pair; above 8 mV the 8 mV value."""
    if v >= 8e-3:
        return m["td2"]
    lo = v < 0.5e-3
    tau = (m["td0"] - m["td1"]) / math.log(50) if lo else (m["td1"] - m["td2"]) / math.log(16)
    return m["td1"] + tau * math.log(0.5e-3 / v)

def held(m, d, T):
    """Voltage left on the CDAC at each level when the switch opens T after the driver edge: settled part (log interpolation of the residual) + opening step."""
    out = []
    for i in range(len(LEV)):
        fin, opened = m[f"h{d}{i}_12"], m[f"h{d}{i}_h"]
        out.append(fin - resid(m, d, i, T) + (opened - fin))
    return out

def resid(m, d, i, T):
    r = [max(m[f"h{d}{i}_12"] - m[f"h{d}{i}_{j}"], 1e-6) for j in range(len(TT))]
    t = T * 1e9
    j = next((k for k in range(1, len(TT)) if TT[k] >= t), len(TT) - 1)
    f = (t - TT[j - 1]) / (TT[j] - TT[j - 1])
    return math.exp((1 - f) * math.log(r[j - 1]) + f * math.log(r[j]))

def t_settle(m, d, tol):
    """Smallest T with residual <= tol at X_FS VDD (level 4)."""
    for T in (x * 1e-12 for x in range(100, 2400, 5)):
        if resid(m, d, 4, T) <= tol:
            return T
    raise AssertionError("hop does not settle")

def fit(y):
    n, mx, my = len(LEV), sum(LEV) / len(LEV), sum(y) / len(y)
    g = sum((a - mx) * (b - my) for a, b in zip(LEV, y)) / sum((a - mx) ** 2 for a in LEV)
    return g, max(abs(b - my - g * (a - mx)) for a, b in zip(LEV, y))

def corner(view, c):
    d, m, f, (p, T, v) = VIEWS[view], SIM[c], fo4(c), c
    D, nb = G.DES[d], G.DES[d]["nbit"]
    Ccell, Cw, _ = G.line(d, LIBA)
    Cs, U = D["cdac"] * G.C_SUB, G.units(d)
    Cj = NL["0"]["c_drain_fixed_w"] * (D["w_rst"] + 8 * D["w_sw"])
    tol = v * Ccell / (15 * U * (Ccell + Cw + Cj + Cs)) * (0.5 * N01_LSB if d == "n01" else 2.0)             # 1/2 LSB: n01 at 1 unit, n04/n08 at their fixed 4 units
    t_sh = t_settle(m, d, tol)
    g, nl = fit(held(m, d, t_sh))
    m0 = SIM[TT0]
    g0 = fit([m0[f"h{d}{i}_h"] for i in range(len(LEV))])[0] / TT0[2]
    unit = g / (15 * U)                                                                            # V per product unit on the CDAC, simulated
    nov, row = A["nov"] * f, A["gates_row"] * f
    t_hop = m["tq" + d] + nov + row + t_sh + nov
    dac = max(m["tbup" + d], m["tbdn" + d])
    rst = max(m["tr0"], m["tr1"], m["tr2"])
    L4 = 4 * unit * math.sqrt(G.NR / 16)                                                           # the LSB the floor's noise parameters are written in: YLSB_SHIP(NR)
    lsb = unit * (N01_LSB if d == "n01" else 4)
    bits = sum(t_dec(m, lsb / 2 * 2 ** k) + A["gates_cycle"] * f + max(dac, rst) for k in range(nb))
    meta = t_dec(m, A["meta"] * unit) - t_dec(m, lsb / 2)
    t_ch = m["tz" + d] + nov + row + t_sh + nov + (dac + nov) + bits + meta + A["lat"] * f
    gm = CARD["gamma"]["data"]["nfet_01v8_lvt"]["0.15"]
    cint = NL["0.9"]["c_drain_fixed_w"] * (G.CMP["inp"] + G.CMP["nlat"]) + NL["0.9"]["cgg_on_w"] * G.CMP["nlat"] + A["c_int_wire"]
    sv = prim.comparator_noise(gm["gm_S"] / gm["id_A"], gm["gamma"], cint, A["dv_int"], 273.15 + T)
    inl = 0.5 * math.sqrt(D["cdac"]) * KC                                                          # CDAC static error, its own LSB (1 um2 unit plates)
    s_adc = math.sqrt((sv / L4) ** 2 + (inl * (lsb / L4)) ** 2 + (nl / L4) ** 2)
    avt = prim.avt_at(CARD["mismatch"]["nfet_01v8_lvt"], G.CMP["inp"], 0.15)
    vos = prim.offset_sigma(avt["avt_pair_Vum"], avt["abeta_pair_um"], G.CMP["inp"], 0.15, gm["gm_S"] / gm["id_A"])
    s_os = vos * math.hypot(6 / 2 ** A["trim_bits"] / math.sqrt(12), A["drift"]) / L4
    av_sw = prim.avt_at(CARD["mismatch"]["nfet_01v8_lvt"], D["w_sw"], 0.15)["avt_single_Vum"] / math.sqrt(D["w_sw"] * 0.15)
    s_ci = 0.5 * NL["0"]["cgg_on_w"] * D["w_sw"] * av_sw / (Cs * unit) * math.sqrt(1.5)            # switch + half-size dummy, independent
    tot = Ccell + Cw + Cj + Cs
    return dict(c=c, f=f, t_rst=m["tq" + d], nov=nov, row=row, t_sh=t_sh, t_hop=t_hop, dac=dac, rst=rst, bits=bits, meta=meta, t_ch=t_ch, t_bit=t_ch / nb, unit=unit, lsb=lsb,
                tau=(m["td0"] - m["td1"]) / math.log(50), s_adc=s_adc, s_os=s_os, s_ci=s_ci, s_cu=KC / math.sqrt(G.C_CELL / DENS), inl_dac=math.sqrt(8) / 15 * KC / 4,
                alpha=Cs / tot, drift=g / v / g0 - 1, nl=nl, sv=sv, vos=vos, s_al=math.hypot(KC / math.sqrt(Ccell / DENS), A["wirevar"] * Cw / tot), Cs=Cs, Cw=Cw, Cj=Cj, Ccell=Ccell,
                inj=[m[f"h{d}{i}_h"] - m[f"h{d}{i}_12"] for i in range(len(LEV))], t_dec_unit=t_dec(m, unit), cc_s=sv / unit)

def t_first(r):
    """n04: reset + drive, share, coarse comparison (a miss only skips a conversion, so resolved to one product unit, no metastability margin)."""
    return r["t_rst"] + r["nov"] + r["row"], r["t_sh"] + r["nov"], r["t_dec_unit"] + r["rst"]

def issue(view, r, n_il):
    return max(sum(t_first(r)), r["t_ch"]) if view == "n04_hybrid_msb" else max(r["t_hop"], r["t_ch"] / n_il)

def dig(P, c):
    """(s, um2) of the column logic: tt_025C_1v80 liberty values scaled by the card's hd FO4 ratio (compared with the ss and ff liberty files in self_check)."""
    h = CARD["logic"]["hd"]["fo"]
    s = h[c[0]][CT[c[1]]][VK[c[2]]]["tp_fo4"] / h["tt"]["27"]["1.8"]["tp_fo4"]
    r = DIG["tt_025C_1v80"]
    return s * (r[f"P{P}"]["delay_s"] + r["clk_to_q_s"] + r["setup_s"]), r[f"P{P}"]["area_um2"], s

_D = {}
def design(view):
    """One tile for all corners: converters per column (smallest n_il <= 8 that keeps up with the hop at every corner), and the digital copies that keep up everywhere."""
    if view not in _D:
        R = {c: corner(view, c) for c in CORNERS}
        n = 1 if view == "n04_hybrid_msb" else min(8, max(math.ceil(r["t_ch"] / r["t_hop"]) for r in R.values()))
        best = None
        if view != "n01_ascpa":
            for P in (0, 1):
                M = max(math.ceil(dig(P, c)[0] / issue(view, R[c], n)) for c in CORNERS)
                a = M * (4 * dig(P, TT0)[1] - 3 * 64 * LIBA["dfxtp_1"])                              # the 64 input flops are shared by the 4 columns
                best = min([b for b in (best, dict(P=P, M=M, area=a)) if b], key=lambda b: b["area"])
        _D[view] = dict(R=R, n_il=n, dig=best)
    return _D[view]

def area(view, n_il, dg):
    d = VIEWS[view]
    D, nb, ref = G.DES[d], G.DES[d]["nbit"], view == "n08_casp"
    sw_w = sum((G.CMP["tail"], 2 * G.CMP["inp"], 2 * G.CMP["nlat"], 2 * G.CMP["plat"], 2 * G.CMP["rst_x"], 2 * G.CMP["rst_o"]))
    act = nb * (2 * LIBA["dfxtp_1"] + 2 * LIBA["nand2_1"] + 2 * LIBA["inv_1"]) + A["trim_bits"] * LIBA["dlxtp_1"] + (sw_w + nb * 3 * D["w_dac"] / 2) * G.CPP
    adc = max(A["util"] * act, 2 * D["cdac"] * (1 + G.MIM_S) ** 2)
    b = dict(cells=64 * G.cell_area(d, LIBA) + (16 * G.arm_area((1,)) if ref else 0), adc=(4 * n_il + (n_il if ref else 0)) * adc,
             rows=16 * 4 * A["rowbuf"] * LIBA["inv_1"] * A["util"], switches=(8 + ref) * (D["w_rst"] + 1.5 * n_il * D["w_sw"]) * G.CPP * A["util"], digital=dg["area"] if dg else 0.0)
    b["overhead"] = A["ovh"] * sum(b.values())
    return sum(b.values()), dict(b, per_cell=G.cell_area(d, LIBA), per_adc=adc)

def params(view, c, bbd=False):
    De, d, v = design(view), VIEWS[view], c[2]
    r, n, D = De["R"][c], De["n_il"], G.DES[d]
    dg = De["dig"]
    e_dac = (4 * 2 * len(D["wbits"]) * 4 * G.CIN + 4 * 4 * G.WIRE_C * math.sqrt(G.cell_area(d, LIBA)) + A["act"] * 4 * 2 * G.drv_width(d) * NL["0"]["cgg_on_w"]) * v * v
    e_hop = NL["0"]["cgg_on_w"] * (1.5 * D["w_sw"] + D["w_rst"]) * v * v
    e_cmp = NL["0"]["cgg_on_w"] * (G.CMP["tail"] + 2 * (G.CMP["inp"] + G.CMP["nlat"] + G.CMP["plat"] + G.CMP["rst_x"] + G.CMP["rst_o"])) * v * v
    p = dict(vdd_nom=v, sigma_cu=r["s_cu"], dac_inl=r["inl_dac"], nbit=D["nbit"], t_bit=r["t_bit"], sigma_os=r["s_os"], sigma_adc=r["s_adc"], e_dac=e_dac)
    if dg:
        p.update(e_dmac=EN[f"hybrid_P{dg['P']}"]["E_total_J"] / 16 * (v / 1.8) ** 2, t_add=(6 if dg["P"] else 1) * dig(dg["P"], c)[0])
    if view == "n04_hybrid_msb":
        cp = r["Cs"] + r["Cw"] + r["Cj"]
        a, b, cc = t_first(r)
        p.update(c_u=G.C_CELL, c_par=cp, sigma_cp=math.hypot(KC / math.sqrt(cp / DENS), A["wirevar"] * r["Cw"] / cp, r["drift"] * (cp + r["Ccell"]) / cp), t_cmp=a, t_sh=b, t_cc=cc, sigma_cc=r["cc_s"], e_cc=e_cmp)
    else:
        p.update(n_st=1, c_u=r["alpha"] * G.C_CELL, c_pk=r["Cs"], alpha=r["alpha"], sigma_alpha=r["s_al"], alpha_drift=r["drift"], sigma_ci=r["s_ci"], t_hop=r["t_hop"], n_il=n, e_hop=e_hop)
        if view == "n08_casp":
            p["ref_every"] = 64
        if bbd:                                                                                     # four bucket-brigade stages: two transfers per hop
            al = lambda cc: [(SIM[cc][f"b{i}b"] - SIM[cc][f"b{i}a"]) / (0.06 * cc[2]) for i in range(len(TB))]
            x, x0 = al(c), al(TT0)
            i = next(k for k in range(len(TB)) if x[k] >= 0.98 * max(x))
            i0 = next(k for k in range(len(TB)) if x0[k] >= 0.98 * max(x0))
            Cst = G.units(d) * G.C_CELL / 4
            p.update(n_st=4, alpha=min(x0[i0], 1) ** 2, alpha_drift=(x[i] / x0[i0]) ** 2 - 1, c_u=G.C_CELL, c_pk=Cst, t_hop=2 * (TB[i] * 1e-9 + r["nov"]) + r["t_rst"] + r["row"])
    tot, br = area(view, n, dg)
    return p, tot, br, r

SRC = {
 "c_u": "geom.C_CELL = 15 x card passives.mim 1x1; n01/n08: times alpha (share of the line charge that reaches the CDAC)", "c_pk": "CDAC: geom.DES cdac x card mim 1x1", "c_par": "CDAC + wires.met4 dense C x line length + switch.nfet_01v8_lvt c_drain_fixed_w",
 "alpha": "Cs / (Ccell + Cwire + Cj + Cs)", "alpha_drift": "decks.py hop: simulated gain at this corner over tt 27 C 1.8 V, switch opening included", "sigma_alpha": "card mim k_c, wire variation (ASSUMED)",
 "sigma_cp": "card mim k_c, wire variation (ASSUMED), corner gain drift (n04 has no common-gain parameter)", "sigma_cu": "card mim k_c over the unit's plate area", "dac_inl": "card mim k_c, code 8 boundary, 16 rows",
 "sigma_ci": "card A_VT of the switch and its dummy (prim.avt_at), cgg_on_w", "sigma_os": "prim.offset_sigma at 8/0.15 lvt, trim (ASSUMED)", "sigma_adc": "prim.comparator_noise (card gamma) + CDAC mismatch + hop nonlinearity (simulated)",
 "sigma_cc": "prim.comparator_noise over the simulated V per product unit", "t_hop": "decks.py: line reset + drive + settling to 1/2 LSB at 0.25 VDD, + FO4 gaps", "t_cmp": "line reset + gap + row path", "t_sh": "decks.py settling to 1/2 LSB + gap",
 "t_cc": "decks.py decision at one product unit + comparator reset", "t_bit": "channel time / nbit: CDAC reset, sample, CM shift, nbit (decision + 3 FO4 + max(CDAC step, comparator reset)), one near-metastable decision, latch",
 "n_il": "smallest that keeps up with the hop at all 60 corners, <= 8 (view range)", "nbit": "view default (nbit_guard)", "n_st": "1: see record.md; bucket-brigade 4 evaluated as the alternative", "ref_every": "intent (view range)",
 "t_add": "digital.json x card hd FO4 ratio (latency only)", "e_dmac": "digital.json gate-level toggles x liberty energy (zero-delay, no glitches, no clock tree: low)", "e_dac": "card cin_F, wires.met4, cgg_on_w x driver width", "e_hop": "card cgg_on_w x switch widths",
 "e_cc": "card cgg_on_w x comparator widths", "vdd_nom": "corner"}

def self_check():
    sh = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
    for k, f in (("card.json", KIT / "card.json"), ("geom.py", HERE / "geom.py"), ("digital.json", HERE / "results/digital.json")):
        assert json.load(open(HERE / f"results/sim/inputs{G.SFX}.json"))[k] == sh(f), f"decks were run with another {k}: rerun decks.py"
    for k, x in CARD["passives"]["mim"]["cap_mim_m3_1"].items():
        if "x" in k and k[0].isdigit():
            s = float(k.split("x")[0])
            assert abs((G.A_MIM * s * s + 4 * G.P_MIM * s) / x["C_F"] - 1) < 0.02, k
    assert abs(G.A_MIM * G.side_for(5e-14) ** 2 + 4 * G.P_MIM * G.side_for(5e-14) - 5e-14) < 1e-24
    ls = json.load(open(HERE / f"results/line_stats{'' if G.NR == 16 else f'_nr{G.NR}'}.json"))
    assert max(ls["split_n01"]["p99.99"], ls["split_lsb"]["p99.99"]) < G.X_FS                        # every time is settled for a swing the network stays inside 99.99 % of the time
    assert len(SIM) == len(CORNERS) == 60
    for c in CORNERS:
        m = SIM[c]
        assert m["td0"] > m["td1"] > m["td2"] > 0
        assert abs(t_dec(m, 10e-6) / m["td0"] - 1) < 1e-9 and abs(t_dec(m, 0.5e-3) / m["td1"] - 1) < 1e-9
    for lib, c in (("ss_n40C_1v60", ("ss", -40, 1.62)), ("ss_100C_1v60", ("ss", 125, 1.62)), ("ff_n40C_1v95", ("ff", -40, 1.98)), ("ff_100C_1v95", ("ff", 125, 1.98))):
        real = DIG[lib]["P1"]["delay_s"] / DIG["tt_025C_1v80"]["P1"]["delay_s"]
        assert abs(dig(1, c)[2] / real - 1) < 0.15, (lib, real, dig(1, c)[2])
    for view in VIEWS:
        De = design(view)
        for c in CORNERS:
            r = De["R"][c]
            calc = c[2] * r["Ccell"] / (15 * G.units(VIEWS[view]) * (r["Ccell"] + r["Cw"] + r["Cj"] + r["Cs"]))
            assert abs(r["unit"] / calc - 1) < 0.10, (view, c, r["unit"], calc)                      # simulated volts per unit against the charge-sharing arithmetic
            if De["dig"]:
                assert dig(De["dig"]["P"], c)[0] / De["dig"]["M"] <= issue(view, r, De["n_il"]) * (1 + 1e-12)
            assert r["t_ch"] > r["bits"] > 0 and all(isinstance(x, (int, float)) and math.isfinite(x) and (x > 0 or k == "alpha_drift") for k, x in params(view, c)[0].items())
    print("self-check ok")

if __name__ == "__main__":
    self_check()
    out = dict(card_sha256=hashlib.sha256((KIT / "card.json").read_bytes()).hexdigest(), raw_sha256=hashlib.sha256((HERE / f"results/sim/raw{G.SFX}.json").read_bytes()).hexdigest(), assumed=ASSUMED, sources=SRC, intents=G.DES, views={})
    for view in VIEWS:
        De, co = design(view), {}
        for c in CORNERS:
            p, tot, br, r = params(view, c)
            assert set(p) <= set(SRC), set(p) - set(SRC)
            co["%s/%d/%g" % c] = dict(params=p, t_iss=issue(view, r, De["n_il"]), detail={k: x for k, x in r.items() if k != "c"})
        bind = {k: max(co, key=lambda q: abs(co[q]["params"][k])) for k in co["tt/27/1.8"]["params"] if len({co[q]["params"][k] for q in co}) > 1}
        out["views"][view] = dict(area_um2=tot, area_breakdown_um2=br, n_il=De["n_il"], digital=De["dig"], binding_t_iss=max(co, key=lambda q: co[q]["t_iss"]), binding=bind, corners=co)
        if view == "n01_ascpa":
            out["views"][view]["alternative_bbd_n_st4"] = {"%s/%d/%g" % c: params(view, c, True)[0] for c in CORNERS}
    json.dump(out, open(HERE / f"params{G.SFX}{'' if N01_LSB == 1 else '_lsb%g' % N01_LSB}.json", "w"), indent=1)
    for view, x in out["views"].items():
        print(view, "n_il", x["n_il"], "digital", x["digital"], "area %.0f um2" % x["area_um2"], {k: round(v) for k, v in x["area_breakdown_um2"].items()})
        for q in ("tt/27/1.8", x["binding_t_iss"], "ss/-40/1.62"):
            y = x["corners"][q]; r = y["detail"]
            print("  %-11s t_iss %.0f | hop %.0f = rst %.0f sh %.0f nov2 %.0f row %.0f | ch %.0f = bits %.0f meta %.0f dac %.0f crst %.0f | tau %.0f | unit %.2f mV drift %+.4f nl %.2f mV | adc %.3f os %.3f ci %.3f" % (
                q, y["t_iss"] * 1e12, *(r[k] * 1e12 for k in ("t_hop", "t_rst", "t_sh")), 2e12 * r["nov"], r["row"] * 1e12, *(r[k] * 1e12 for k in ("t_ch", "bits", "meta", "dac", "rst", "tau")), r["unit"] * 1e3, r["drift"], r["nl"] * 1e3, r["s_adc"], r["s_os"], r["s_ci"]))
    b = out["views"]["n01_ascpa"]["alternative_bbd_n_st4"]
    for q in ("tt/27/1.8", max(b, key=lambda q: b[q]["t_hop"])):
        print("BBD n_st 4", q, "t_hop %.2f ns alpha %.3f drift %+.4f" % (b[q]["t_hop"] * 1e9, b[q]["alpha"], b[q]["alpha_drift"]))
