"""n01 parameter sets from this directory's benches (results/cmp_*.json, results/hop.json, results/ylsb.json) and, for the blocks that are not changed,
from the scratch copy of charge_pipe (params.json, results/sim/raw.json, geom.py, area2 items; sha256 in record.md). -> params.json, results/params_table.md
Sets (each at four corners and both mappings, because the settled line level and the converter's own LSB differ by mapping):
 base_sim  present topology measured by these benches: simulated comparator noise, simulated sampled noise, reset with the drivers returning, CDAC static error at the range the floor uses; n_il 8
 w24       base_sim with a 24 um sampling switch (12 um dummy)                                              [sizing]
 s64       base_sim with a 64-unit CDAC / sampling capacitor (half), n_il by rule                           [sizing]
 s64c1     s64 with comparator c1 (same topology, 2.5x)                                                     [sizing]
 d2        complementary drive (both arms fire), lines at 0.2 VDD, one 160 um equalising device per pair, 24 um switch, comparator c0, 128-unit CDAC
 d2s64c1   complementary drive, 24 um switch, 64-unit CDAC, comparator c1
 best_off  what two passes would need inside the blocks: present drive, 24 um switch, comparator c1b, 7-bit trim re-run in the background (temperature drift only, simulated),
           gain calibrated in the background (alpha_drift 0, ASSUMED), CDAC as is
 best_off4 best_off with four times the CDAC plate area (static error halved; area x4 is charged, the settling with a 4x sampling capacitor is NOT re-simulated: optimistic)
 best_off4c best_off4 with the static injection of the sampling switch also removed by the background calibration (sigma_ci set to the offset residual, ASSUMED)
n_il: 8 where the set says so; otherwise the smallest n <= 8 with t_ch / n <= t_hop at the four corners (charge_pipe's rule, on 4 corners instead of 60).
Formulas for t_hop, t_ch, sigma_os, sigma_ci are charge_pipe/derive.py's, with its ASSUMED gate counts (A), so that only the measured quantities differ."""
import json, math, os, re, sys
from sim import *
os.environ["AIMC_KIT"] = str(KIT)
sys.path.insert(0, str(SCR / "cp_copy"))
import geom as G
CP = json.load(open(SCR / "cp_copy/params.json"))
CPV = CP["views"]["n01_ascpa"]
RAW = {(r["proc"], r["temp"], r["vdd"]): r["m"] for r in json.load(open(SCR / "cp_copy/results/sim/raw.json"))}
LIBA = json.load(open(SCR / "cp_copy/results/digital.json"))["cell_areas_um2"]
HOP = json.load(open(HERE / "results/hop.json"))
HMS = {n: {r["corner"]: r for r in json.load(open(HERE / f"results/hop{'' if n == 128 else f'_cs{n}'}.json"))["corners"]} for n in (128, 64)}
CMP = {k: {r["corner"]: r for r in json.load(open(HERE / f"results/cmp_{k}.json"))} for k in ("c0", "c1", "c1b", "c2")}
YL = json.load(open(HERE / "results/ylsb.json"))
YTYP = {e: sum(x["median"] for x in YL[e]["all_passes"].values()) / len(YL[e]["all_passes"]) for e in ("off", "split")}      # typical converter LSB in product units, per mapping
A = dict(fo4=1.07, gates_cycle=3, gates_row=2, nov=2, meta=1e-3, trim_bits=6, drift=0.1, lat=2, act=0.5)                       # charge_pipe/derive.py A (ASSUMED there), unchanged
D, U = G.DES["n01"], G.units("n01")
TT, TR, LEV0, LEV1 = HOP["geom"]["tt"], HOP["geom"]["tr"], HOP["geom"]["lev0"], HOP["geom"]["lev1"]
NLC = CARD["switch"]["nfet_01v8_lvt"]["caps"]
KC = max(x["k_c_rel_sqrtum2"] for x in CARD["passives"]["mim_vpp_mismatch"]["cap_mim_m3_1"])
inl_lsb = lambda n: 0.5 * 128 * KC / math.sqrt(n)     # CDAC static error in its own LSB for n unit plates per side and 8 bits; n = 128 is charge_pipe's 0.5 sqrt(128) k_c
XFS = {"split": 0.25, "off": 0.42}       # line level every time is settled for: charge_pipe's 0.25 covers 'split' (p99.99 0.183); 'off' has p99.99 0.342, max 0.398 (results/line_stats2.json)

def fo4(c):
    return A["fo4"] * CARD["logic"]["lvt"]["fo"][c[0]][CT[c[1]]]["%g" % c[2]]["tp_fo4"]

def interp_log(ts, res, tol):
    """First time the |residual| is <= tol and stays there; log interpolation between grid points (charge_pipe's resid)."""
    r = [max(abs(x), 1e-7) for x in res]
    for j in range(len(ts)):
        if all(x <= tol for x in r[j:]):
            if j == 0:
                return ts[0] * 1e-9
            f = (math.log(r[j - 1]) - math.log(tol)) / (math.log(r[j - 1]) - math.log(r[j]))
            return (ts[j - 1] + f * (ts[j] - ts[j - 1])) * 1e-9
    raise AssertionError("does not settle on the grid")

def series(m, topo, w, i):
    """(values at TT, final, opened) of level i: h0 one line; h1 the difference of the two complementary lines."""
    if topo == "h0":
        k = f"a{w}x{i}"
        return [m[f"{k}_{j}"] for j in range(len(TT))], m[f"{k}_12"], m[f"{k}_h"]
    u, d = f"u{w}x{i}", f"d{w}x{i}"
    return [m[f"{u}_{j}"] - m[f"{d}_{j}"] for j in range(len(TT))], m[f"{u}_12"] - m[f"{d}_12"], m[f"{u}_h"] - m[f"{d}_h"]

def hop(c, topo, w, enc, ncd=128):
    """Unit voltage, settling time at the mapping's level, gain at that time, nonlinearity, from the hop bench."""
    m, lev = HMS[ncd][ckey(c)]["m"], LEV0 if topo == "h0" else LEV1
    top = XFS[enc] if topo == "h0" else 0.25                       # the complementary lines are only simulated to 0.25 (their high line is then at 0.68 to 0.76 V)
    idx = [i for i, x in enumerate(lev) if x <= top + 1e-9]
    S = {i: series(m, topo, w, i) for i in idx}
    unit = (S[idx[-1]][2] - S[idx[0]][2]) / ((lev[idx[-1]] - lev[idx[0]]) * 15 * U)
    it = idx[-1]
    t_sh = interp_log(TT, [x - S[it][1] for x in S[it][0]], 0.5 * unit)
    def at(i, T):                                                   # held value if the switch opened at T: final - residual(T) + opening step
        r = [max(abs(x - S[i][1]), 1e-7) for x in S[i][0]]
        t = T * 1e9
        j = next((k for k in range(1, len(TT)) if TT[k] >= t), len(TT) - 1)
        f = (t - TT[j - 1]) / (TT[j] - TT[j - 1])
        return S[i][1] - math.copysign(math.exp((1 - f) * math.log(r[j - 1]) + f * math.log(r[j])), S[i][1] - S[i][0][0]) + (S[i][2] - S[i][1])
    xs, ys = [lev[i] for i in idx], [at(i, t_sh) for i in idx]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    g = sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / sum((a - mx) ** 2 for a in xs)
    nl = max(abs(b - my - g * (a - mx)) for a, b in zip(xs, ys))
    g_final = sum((a - mx) * (S[i][2] - sum(S[k][2] for k in idx) / len(idx)) for a, i in zip(xs, idx)) / sum((a - mx) ** 2 for a in xs)
    return dict(unit=unit, t_sh=t_sh, g=g, nl=nl, g_final=g_final, inj=[S[i][2] - S[i][1] for i in idx])

def reset(c, topo, ncd=128):
    """Reset with the cell drivers returning at the same time (bench r0c / r1), to charge_pipe's tolerance X_FS VDD 2^-9 (twice that for the doubled differential signal)."""
    m, tol = HMS[ncd][ckey(c)]["m"], G.X_FS * c[2] / 2 ** (D["nbit"] + 1)
    if topo == "h0":
        return interp_log(TR, [m[f"rc_{j}"] for j in range(len(TR))], tol)
    return interp_log(TR, [m[f"e160_{j}"] for j in range(len(TR))], 2 * tol)

def t_dec(td, v):
    """charge_pipe's: log-linear through the simulated 10 uV, 0.5 mV, 8 mV points."""
    if v >= 8e-3:
        return td[2]
    tau = (td[0] - td[1]) / math.log(50) if v < 0.5e-3 else (td[1] - td[2]) / math.log(16)
    return td[1] + tau * math.log(0.5e-3 / v)

SETS = {"base_sim": dict(topo="h0", w=12, cmp="c0", n_il=8), "w24": dict(topo="h0", w=24, cmp="c0", n_il=8), "s64": dict(topo="h0", w=12, cmp="c0", ncd=64), "s64c1": dict(topo="h0", w=12, cmp="c1", ncd=64),
        "d2": dict(topo="h1", w=24, cmp="c0", n_il=8), "d2s64c1": dict(topo="h1", w=24, cmp="c1", ncd=64),
        "best_off": dict(topo="h0", w=24, cmp="c1b", trim=7, tdrift=True, gaincal=True, n_il=8), "best_off4": dict(topo="h0", w=24, cmp="c1b", trim=7, tdrift=True, gaincal=True, cdac_x=4, n_il=8),
        "best_off4c": dict(topo="h0", w=24, cmp="c1b", trim=7, tdrift=True, gaincal=True, cdac_x=4, n_il=8, cical=True)}

def tdrift(cmp):
    """Offset drift with temperature alone, as a fraction of the untrimmed sigma: ss -40 -> ss 125 at 1.62 V, simulated sensitivities x card mismatch."""
    a, b = CMP[cmp]["ss/-40/1.62"], CMP[cmp]["ss/125/1.62"]
    M = a["mismatch_card"]
    return math.sqrt(sum(((a["sens_vt"][k] - b["sens_vt"][k]) * M[k][0]) ** 2 + ((a["sens_beta"][k] - b["sens_beta"][k]) * M[k][1]) ** 2 for k in M)) / a["sigma_os"]

def one(name, c, enc):
    s, v, f = SETS[name], c[2], fo4(c)
    ncd = s.get("ncd", 128)
    CS = ncd * G.C_SUB
    h, cm, raw, cp = hop(c, s["topo"], s["w"], enc, ncd), CMP[s["cmp"]][ckey(c)], RAW[c], CPV["corners"][ckey(c)]["params"]
    h_tt = hop(CORNERS[0], s["topo"], s["w"], enc, ncd)
    unit, L4 = h["unit"], 4 * h["unit"]
    nov = row = A["nov"] * f
    t_rst = reset(c, s["topo"], ncd)
    t_hop = t_rst + nov + row + h["t_sh"] + nov
    dac = max(raw["tbupn01"], raw["tbdnn01"])
    bits = sum(t_dec(cm["td"], unit / 2 * 2 ** k) + A["gates_cycle"] * f + max(dac, cm["t_reset"]) for k in range(D["nbit"]))
    meta = t_dec(cm["td"], A["meta"] * unit) - t_dec(cm["td"], unit / 2)
    t_ch = raw["tzn01"] + nov + row + h["t_sh"] + nov + (dac + nov) + bits + meta + A["lat"] * f
    inl = inl_lsb(ncd * s.get("cdac_x", 1)) * YTYP[enc] / 4
    s_adc = math.sqrt((cm["sigma_n"] / L4) ** 2 + inl ** 2 + (h["nl"] / L4) ** 2)
    drift = tdrift(s["cmp"]) if s.get("tdrift") else A["drift"]
    s_os = cm["sigma_os"] * math.hypot(6 / 2 ** s.get("trim", A["trim_bits"]) / math.sqrt(12), drift) / L4
    av = prim.avt_at(CARD["mismatch"]["nfet_01v8_lvt"], s["w"], 0.15)["avt_single_Vum"] / math.sqrt(s["w"] * 0.15)
    s_ci = 0.5 * NLC["0"]["cgg_on_w"] * s["w"] * av / (CS * unit) * math.sqrt(1.5)
    if s.get("cical"):                                              # the background zero-input conversion goes through the sampling switch, so its static injection is trimmed with the offset
        s_ci = s_os
    kT = prim.K * (273.15 + c[1])
    sn = HMS[ncd][ckey(c)]["noise_vrms"]
    s_kt = sn["h0"] if s["topo"] == "h0" else (sn["h1_up"] + sn["h1_dn"]) / 2
    e_dac = cp["e_dac"]
    if s["topo"] == "h1":                                           # both arms toggle (driver term of charge_pipe's e_dac once more) and 4 XOR2 inputs per cell on each of 4 input lines
        e_dac += (A["act"] * 4 * 2 * G.drv_width("n01") * NLC["0"]["cgg_on_w"] + 4 * 4 * 2 * G.CIN) * v * v
    w_rst = D["w_rst"] if s["topo"] == "h0" else 160 / 2 + 8        # per line: reset to ground, or half of one equalising device plus a keeper
    p = dict(vdd_nom=v, sigma_cu=cp["sigma_cu"], dac_inl=cp["dac_inl"], nbit=D["nbit"], t_bit=t_ch / D["nbit"], sigma_os=s_os, sigma_adc=s_adc, e_dac=e_dac, n_st=1,
             c_u=15 * CS * unit / v, c_pk=(s_kt * CS) ** 2 / kT, alpha=cp["alpha"], sigma_alpha=cp["sigma_alpha"],
             alpha_drift=0.0 if s.get("gaincal") else h["g"] / v / (h_tt["g_final"] / 1.8) - 1, sigma_ci=s_ci, t_hop=t_hop, n_il=s.get("n_il", 0),
             e_hop=NLC["0"]["cgg_on_w"] * (1.5 * s["w"] + w_rst) * v * v)
    det = dict(unit=unit, t_rst=t_rst, t_sh=h["t_sh"], nov=nov, row=row, t_hop=t_hop, t_ch=t_ch, bits=bits, meta=meta, dac=dac, sigma_n_V=cm["sigma_n"], inl_lsb4=inl,
               nl_V=h["nl"], vos_V=cm["sigma_os"], drift_frac=drift, kt_V=s_kt, e_dec_J=cm["e_dec"], w_rst_line=w_rst, comparator_noise_units=cm["sigma_n"] / unit)
    return p, det

# ------------------------------------------------------------------ area: charge_pipe's inclusive items (area2.py, NR 16, n_il 8), with the changed blocks recomputed
ANALOG, DENS = 1.15, 0.70
def lib_area(cell):
    t = (Path(os.environ["PDK_ROOT"]) / "sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib").read_text()
    return float(re.search(r'cell \("sky130_fd_sc_hd__%s"\)\s*\{.*?area : ([\d.]+);' % cell, t, re.S)[1])

def cell_logic(xor=0):
    return 4 * LIBA["dlxtp_1"] + 2 * 4 * 3 * LIBA["nand2_1"] + 2 * 3 * 2 * LIBA["nand2_1"] + 2 * G.drv_width("n01") * LIBA["inv_16"] / G.INV16_W + xor * (lib_area("xor2_1") + LIBA["inv_1"])

def arm_flip():
    """One arm with the LINE on the met3 bottom plate (one sheet per arm) and the twelve driven groups on capm top plates: capm spacing 0.84 um (card rules.mim min_space)
    between groups, plate surround and one 1.2 um bottom-plate spacing around the sheet (taken on a square of the summed area)."""
    s = [G.side_for(G.C_SUB * w * a) for w in D["wbits"] for a in (1, 2, 4, 8)]
    core = sum((x + G.MIM_S) ** 2 for x in s)
    side = math.sqrt(core) + 2 * G.MIM_SUR + G.BOT_SPACE
    return side * side

def adc_act(cmp):
    """charge_pipe area2.adc()'s logic and device area, with this comparator's widths and its integration capacitors as MOS gate (cgg_on_w / L per um2, x2 layout)."""
    import cmp as C
    K, nb = C.CAND[cmp], D["nbit"]
    sw_w = K["tail"] + 2 * (K["inp"] + K["nlat"] + K["plat"] + K["rst_x"] + K["rst_o"])
    return (nb * (2 * LIBA["dfxtp_1"] + 2 * LIBA["nand2_1"] + 2 * LIBA["inv_1"]) + 6 * LIBA["dlxtp_1"]) / DENS + (sw_w + nb * 3 * D["w_dac"] / 2) * G.CPP + 2 * 2 * K["cx"] / (NLC["0"]["cgg_on_w"] / 0.15)

def adc_cap_area(n):
    return 2 * (n * (G.side_for(G.C_SUB) + G.MIM_S) ** 2 + 8 * (G.BOT_SPACE + 2 * G.MIM_SUR) * math.sqrt(n) * (G.side_for(G.C_SUB) + G.MIM_S))       # charge_pipe area2.adc()

def area(name, t_iss, n_il=8):
    """Inclusive area per tile (um2) and its items. Recombination copies M: the stage time of charge_pipe's sweep (area2_lsb1.json, M = 1 row) over this set's t_iss."""
    s = SETS[name]
    sw = json.load(open(SCR / "cp_copy2/results/area2_lsb1.json"))
    b = next(x for x in sw if x["view"] == "n01_ascpa" and x["nr"] == 16 and x["n_il"] == 8 and x["M"] == 1)
    it = {k: v[1] for k, v in b["items"].items()}
    key = lambda p: next(k for k in it if k.startswith(p))
    M = max(math.ceil(b["t_iss"][ckey(c)] / t_iss[ckey(c)] - 1e-9) for c in CORNERS)
    it[key("6 ")] *= M
    xor = 4 if s["topo"] == "h1" else 0
    it[key("2 ")] = ANALOG * 64 * max(2 * G.arm_area(D["wbits"]), cell_logic(xor) / DENS)
    w_rst = D["w_rst"] if s["topo"] == "h0" else 160 / 2 + 8
    it[key("4c")] = ANALOG * 8 * (w_rst + 1.5 * n_il * s["w"]) * G.CPP
    it[key("4a")] = ANALOG * 4 * n_il * max(adc_act(s["cmp"]), adc_cap_area(s.get("ncd", 128) * s.get("cdac_x", 1)))
    it[key("4b")] *= n_il / 8
    sub = sum(v for k, v in it.items() if not k.startswith(("7", "8", "1 ")))
    it[key("7a")], it[key("7b")] = 0.03 * sub, 0.005 * sub
    return sum(it.values()), it, M

if __name__ == "__main__":
    out = dict(card_sha256=sha(KIT / "card.json"), inputs={f: sha(HERE / "results" / f) for f in ("hop.json", "hop_cs64.json", "cmp_c0.json", "cmp_c1.json", "cmp_c1b.json", "ylsb.json")}, ytyp=YTYP, assumed=A, sets={})
    rows = ["| set | corner | map | unit mV | t_rst | t_sh | t_hop | t_ch/n_il | t_iss ps | comparator noise (units) | sigma_adc | sigma_os | sigma_ci | alpha_drift |", "|" + "---|" * 14]
    for name in SETS:
        co, ar = {}, {}
        for enc in ("split", "off"):
            R = {ckey(c): one(name, c, enc) for c in CORNERS}
            n_il = SETS[name].get("n_il") or min(8, max(math.ceil(d["t_ch"] / d["t_hop"] - 1e-9) for _, d in R.values()))
            for c in CORNERS:
                p, d = R[ckey(c)]
                p["n_il"] = n_il; d["t_iss"] = max(d["t_hop"], d["t_ch"] / n_il)
                co.setdefault(ckey(c), {})[enc] = dict(params=p, detail=d)
                rows.append("| %s | %s | %s | %.3f | %.0f | %.0f | %.0f | %.0f/%d | %.0f | %.3f | %.3f | %.3f | %.3f | %+.4f |" % (name, ckey(c), enc, d["unit"] * 1e3, d["t_rst"] * 1e12, d["t_sh"] * 1e12, d["t_hop"] * 1e12,
                            d["t_ch"] * 1e12, n_il, d["t_iss"] * 1e12, d["comparator_noise_units"], p["sigma_adc"], p["sigma_os"], p["sigma_ci"], p["alpha_drift"]))
            tot, it, M = area(name, {k: co[k][enc]["detail"]["t_iss"] for k in co}, n_il)
            ar[enc] = dict(area_um2=tot, items=it, M=M, n_il=n_il)
        out["sets"][name] = dict(intent=SETS[name], corners=co, area=ar)
    # the reported baseline through the same area function (its own t_iss), and checks against charge_pipe's numbers
    out["cp_reported"] = dict(t_iss={k: CPV["corners"][k]["t_iss"] for k in map(ckey, CORNERS)}, area_bare_um2=CPV["area_um2"])
    out["cp_reported"]["area_incl_um2"], _, out["cp_reported"]["M"] = area("base_sim", out["cp_reported"]["t_iss"])
    for c in CORNERS:
        d, cp = out["sets"]["base_sim"]["corners"][ckey(c)]["split"]["detail"], CPV["corners"][ckey(c)]["detail"]
        assert abs(d["unit"] / cp["unit"] - 1) < 0.01 and abs(d["t_sh"] / cp["t_sh"] - 1) < 0.03 and abs(d["t_ch"] / cp["t_ch"] - 1) < 0.02, (c, d["unit"], cp["unit"], d["t_sh"], cp["t_sh"], d["t_ch"], cp["t_ch"])
    out["cell"] = dict(mim_two_arms_um2=2 * G.arm_area(D["wbits"]), logic_um2=cell_logic(), logic_with_xor_um2=cell_logic(4), flipped_two_arms_um2=2 * arm_flip(), density=DENS)
    json.dump(out, open(HERE / "params.json", "w"), indent=1)
    (HERE / "results/params_table.md").write_text("\n".join(rows) + "\n")
    print("\n".join(rows))
    print("typical LSB (units)", YTYP, "CDAC static error, own LSB, 128 / 64 units", round(inl_lsb(128), 3), round(inl_lsb(64), 3), "temperature drift of offset c0/c1/c1b", [round(tdrift(k), 3) for k in ("c0", "c1", "c1b")])
    print("cell", {k: round(v, 1) if isinstance(v, float) else v for k, v in out["cell"].items()})
    for name in SETS:
        a = out["sets"][name]["area"]["split"]
        ti = {k: v["split"]["detail"]["t_iss"] for k, v in out["sets"][name]["corners"].items()}
        print("%-10s split: n_il %d M %d area %6.0f um2 | t_iss ps %s | A TOPS (4 pass) %s | B TOPS in 100 mm2 %s" % (name, a["n_il"], a["M"], a["area_um2"], [round(x * 1e12) for x in ti.values()],
              [round(131.072 / 4 / (x * 1e9), 1) for x in ti.values()], [round(131.072 / 4 / (x * 1e9) / (a["area_um2"] * 1024e-6) * 100, 1) for x in ti.values()]))
    print("cp reported: bare", round(out["cp_reported"]["area_bare_um2"]), "inclusive", round(out["cp_reported"]["area_incl_um2"]), "M", out["cp_reported"]["M"])
