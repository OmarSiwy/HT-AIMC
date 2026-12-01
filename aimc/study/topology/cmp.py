"""Comparator bench, same for every candidate: decision time at 10 uV / 0.5 mV / 8 mV (the conditions of charge_pipe/decks.py: input common mode 0.6 VDD, 2 fF and 6 fF
node wiring, 30 ps clock edges), reset time, energy per decision, input-referred noise and offset sensitivities.

Noise is SIMULATED as a linear time-varying analysis on the transistor deck (impulse sensitivity, Kim et al., TCAS-I 56(8) 2009, doi 10.1109/TCSI.2009.2028449):
a charge q is injected across one device at time tau in a balanced transient; the shift of the differential output at t_obs, divided by the response to a known
input step, is Gamma(tau) in V of input per C. sigma^2 = sum_devices 2 * integral Gamma^2 * 2 k T gamma g(tau) dtau (two devices per pair, two-sided white noise),
g = max(gm, gds) saved from the same transient, gamma from the card (card.gamma, per device type), plus kT C of the nodes the reset switches release.
Offset: the same normalised response to a 50 uV gate shift or a 1e-4 width change of one device of each pair, times the card's pair mismatch (prim.avt_at).

usage: cmp.py [CAND ...] [corner ...]   -> results/cmp_<cand>.json      candidates: see CAND below."""
import json, math, sys
from concurrent.futures import ThreadPoolExecutor
from sim import *

CW, CO = 2e-15, 6e-15            # ASSUMED wiring at internal and output nodes: charge_pipe's values, kept so old and new see the same bench
T0, EDGE = 0.3e-9, 30e-12        # clock rise start, edge time (charge_pipe: 30 p)
VID = (10e-6, 0.5e-3, 8e-3)
VREF, VOBS, Q, NT = 20e-6, 20e-3, 2e-19, 36
VCM = 0.6                        # input common mode as a fraction of VDD (charge_pipe's bench; c01_cmp.py sets 0.9, charge_static's)
GAMMA = {NL: CARD["gamma"]["data"]["nfet_01v8_lvt"]["0.15"]["gamma"], P: CARD["gamma"]["data"]["pfet_01v8"]["0.15"]["gamma"]}
# sizes in um (intents). c0 = charge_pipe geom.CMP. cx: extra capacitance on the integration nodes, F.
CAND = {
 "c0": dict(kind="sa", tail=8, inp=8, nlat=4, plat=4, rst_x=2, rst_o=4, cx=0.0),
 "c1": dict(kind="sa", tail=20, inp=20, nlat=8, plat=8, rst_x=4, rst_o=8, cx=30e-15),          # same topology, 2.5x input pair, 30 fF added integration capacitance
 "c1b": dict(kind="sa", tail=32, inp=32, nlat=12, plat=12, rst_x=8, rst_o=12, cx=120e-15),     # the sizing the two-pass mapping would need (4x gm, 4x integration time)
 "c2": dict(kind="dt", tail=12, inp=20, rst_x=4, cx=30e-15, tail2=12, s2=6, nlat=4, plat=6),    # double tail (Schinkel 2007)
}

def comparator(t, S, vdd, vid=0.0, imp=None, dvt=None, dbeta=None, sup="vdd", clk="clk"):
    """One instance, tag t. imp=(key, time), dvt=(key, volts on one gate), dbeta=(key, relative width change of one device)."""
    L, vcm = [], VCM * vdd
    w = lambda k: S[k] * (1 + dbeta[1]) if dbeta and dbeta[0] == k else S[k]
    def gate(k, node):
        if dvt and dvt[0] == k:
            L.append(f"vdvt{t} {node}s{t} {node} {dvt[1]}")
            return f"{node}s{t}"
        return node
    L += [f"vip{t} ip{t} 0 {vcm + vid / 2:.9f}", f"vin{t} in{t} 0 {vcm - vid / 2:.9f}"]
    if S["kind"] == "sa":
        L += [mos(f"tl{t}", f"t{t}", clk, "0", "0", NL, S["tail"]),
              mos(f"ia{t}", f"x{t}", gate("inp", f"ip{t}"), f"t{t}", "0", NL, w("inp")), mos(f"ib{t}", f"y{t}", f"in{t}", f"t{t}", "0", NL, S["inp"]),
              mos(f"na{t}", f"on{t}", gate("nlat", f"op{t}"), f"x{t}", "0", NL, w("nlat")), mos(f"nb{t}", f"op{t}", f"on{t}", f"y{t}", "0", NL, S["nlat"]),
              mos(f"pa{t}", f"on{t}", gate("plat", f"op{t}"), sup, sup, P, w("plat")), mos(f"pb{t}", f"op{t}", f"on{t}", sup, sup, P, S["plat"])]
        L += [mos(f"r{n}{t}", f"{n}{t}", clk, sup, sup, P, S["rst_x" if n in "xy" else "rst_o"]) for n in ("x", "y", "on", "op")]
        nodes = dict(inp=(f"x{t}", f"t{t}"), nlat=(f"on{t}", f"x{t}"), plat=(f"on{t}", sup), kx=(f"x{t}", "0"), ko=(f"on{t}", "0"), tail=(f"t{t}", "0"))
    else:
        L += [mos(f"tl{t}", f"t{t}", clk, "0", "0", NL, S["tail"]),
              mos(f"ia{t}", f"x{t}", gate("inp", f"ip{t}"), f"t{t}", "0", NL, w("inp")), mos(f"ib{t}", f"y{t}", f"in{t}", f"t{t}", "0", NL, S["inp"]),
              mos(f"rx{t}", f"x{t}", clk, sup, sup, P, S["rst_x"]), mos(f"ry{t}", f"y{t}", clk, sup, sup, P, S["rst_x"]),
              mos(f"t2{t}", f"u{t}", clk + "b", sup, sup, P, S["tail2"]),
              mos(f"pa{t}", f"on{t}", gate("plat", f"op{t}"), f"u{t}", sup, P, w("plat")), mos(f"pb{t}", f"op{t}", f"on{t}", f"u{t}", sup, P, S["plat"]),
              mos(f"na{t}", f"on{t}", gate("nlat", f"op{t}"), "0", "0", NL, w("nlat")), mos(f"nb{t}", f"op{t}", f"on{t}", "0", "0", NL, S["nlat"]),
              mos(f"sa{t}", f"on{t}", gate("s2", f"x{t}"), "0", "0", NL, w("s2")), mos(f"sb{t}", f"op{t}", f"y{t}", "0", "0", NL, S["s2"])]
        nodes = dict(inp=(f"x{t}", f"t{t}"), s2=(f"on{t}", "0"), nlat=(f"on{t}", "0"), plat=(f"on{t}", f"u{t}"), kx=(f"x{t}", "0"), tail=(f"t{t}", "0"))
    L += [f"c{n}{t} {n}{t} 0 {CW + S['cx'] if n in 'xy' else S.get('co', CO)}" for n in ("x", "y", "on", "op")]
    if imp:
        a, b = nodes[imp[0]]
        L.append(f"iimp{t} {a} {b} pulse(0 {Q / 1e-12} {imp[1]} 0.1p 0.1p 0.9p 1)")
    return L

KEYS = {"sa": dict(inp=("ia", NL), nlat=("na", NL), plat=("pa", P)), "dt": dict(inp=("ia", NL), s2=("sa", NL), nlat=("na", NL), plat=("pa", P))}
KT = {"sa": ("kx", "ko"), "dt": ("kx",)}

def clocks(vdd, width):
    return [f"vdd vdd 0 {vdd}", f"vclk clk 0 pulse(0 {vdd} {T0} {EDGE} {EDGE} {width} 1)", f"vclkb clkb 0 pulse({vdd} 0 {T0} {EDGE} {EDGE} {width} 1)"]

def timing(cand, c):
    """Decision times, reset time, t_obs, energy."""
    S, (p, T, v) = CAND[cand], c
    b, m = clocks(v, 4e-9) + [f".temp {T}"], []
    for k, vid in enumerate(VID + (VREF,)):
        b += comparator(f"a{k}", S, v, vid)
        m += [f"let da{k}=abs(v(ona{k})-v(opa{k}))", f"meas tran td{k} trig v(clk) val={v / 2} rise=1 targ da{k} val={v / 2 if k < 3 else VOBS} rise=1"]
        if k < 3:
            m += [f"meas tran tr{k} trig v(clk) val={v / 2} fall=1 targ da{k} val={0.1 * v} fall=last"]
    b += [f"vsupe supe 0 {v}", f"vclke clke 0 pulse(0 {v} {T0} {EDGE} {EDGE} 4n 1)", f"vclkeb clkeb 0 pulse({v} 0 {T0} {EDGE} {EDGE} 4n 1)"] + comparator("e", S, v, 0.5e-3, sup="supe", clk="clke")
    m += [f"meas tran qsup integ i(vsupe) from={T0 - 50e-12} to={T0 + 5.9e-9}", f"meas tran qclk integ i(vclke) from={T0 - 10e-12} to={T0 + 1e-9}",
          f"meas tran qclkb integ i(vclkeb) from={T0 + 4e-9} to={T0 + 5e-9}"]
    out, _ = run(f"cmp_{cand}_t_{p}_{T}_{v}", p, "\n".join(b + [".control", "option reltol=1e-5", f"tran 1p {T0 + 6e-9} 0 2p", *m, ".endc", ".end"]))
    r = meas(out)
    assert all(f"td{k}" in r for k in range(4)) and r["td0"] > r["td1"] > r["td2"] > 0, r
    return r

def isf(cand, c, tobs):
    S, (p, T, v) = CAND[cand], c
    kind = S["kind"]
    grid = [T0 + (EDGE / 2 + tobs) * j / NT for j in range(NT)]
    b, m, cop = clocks(v, 1) + [f".temp {T}"], [], {}
    def add(tag, **kw):
        b.extend(comparator(tag, S, v, **kw)); m.append(f"let d{tag}=v(on{tag})-v(op{tag})"); m.append(f"meas tran m{tag} find d{tag} at={T0 + EDGE / 2 + tobs}")
    add("z"); add("r", vid=VREF)
    for k in list(KEYS[kind]) + list(KT[kind]) + ["tail"]:
        for j, tau in enumerate(grid if k in KEYS[kind] else [T0 + EDGE] if k != "tail" else [grid[NT // 3]]):
            add(f"{k[:2]}{j}", imp=(k, tau))
    for k in KEYS[kind]:
        add(f"v{k[:2]}", dvt=(k, 50e-6)); add(f"b{k[:2]}", dbeta=(k, 1e-4))
    vec = []
    for k, (pre, dev) in KEYS[kind].items():
        vec += [f"@m.x{pre}z.m{dev}[gm]", f"@m.x{pre}z.m{dev}[gds]"]
    for opt in ("reltol=1e-6 abstol=1e-13 vntol=1e-8", "reltol=1e-6", "reltol=3e-6", "reltol=1e-5"):     # the first transient point fails to converge in some decks: next tolerance set (tt c0: results equal to 4 digits over these)
        ctl = [".control", "option " + opt, "save all " + " ".join(vec), f"tran 0.25p {T0 + EDGE / 2 + tobs + 5e-12} 0 0.5p", *m, "wrdata gm.txt " + " ".join(vec), ".endc", ".end"]
        try:
            out, d = run(f"cmp_{cand}_isf_{p}_{T}_{v}", p, "\n".join(b + ctl))
            break
        except AssertionError as e:
            err = e
    else:
        raise err
    r = meas(out)
    g = np.loadtxt(d / "gm.txt")
    tt, cols = g[:, 0], g[:, 1::2]
    G = (r["mr"] - r["mz"]) / VREF
    kT, dtau, res = prim.K * (273.15 + T), (EDGE / 2 + tobs) / NT, dict(gain=G, zero=r["mz"], parts={}, options=opt)
    var = 0.0
    for i, (k, (pre, dev)) in enumerate(KEYS[kind].items()):
        gn = np.maximum(np.abs(np.interp(grid, tt, cols[:, 2 * i])), np.abs(np.interp(grid, tt, cols[:, 2 * i + 1])))
        gam = np.array([(r[f"m{k[:2]}{j}"] - r["mz"]) / Q / G for j in range(NT)])
        part = 2 * float(np.sum(gam ** 2 * 2 * kT * GAMMA[dev] * gn) * dtau)
        res["parts"][k] = part; var += part
        res.setdefault("gm_peak", {})[k] = float(np.abs(cols[:, 2 * i]).max())
        res.setdefault("lin", {})[k] = float(max(abs(r[f"m{k[:2]}{j}"] - r["mz"]) for j in range(NT)))
    cd = lambda dev, w: CARD["switch"]["nfet_01v8_lvt" if dev == NL else "pfet_01v8"]["caps"]["0.9"]["c_drain_fixed_w"] * w
    cg = lambda dev, w: CARD["switch"]["nfet_01v8_lvt" if dev == NL else "pfet_01v8"]["caps"]["0"]["cgg_on_w"] * w
    cn = dict(kx=CW + S["cx"] + cd(NL, S["inp"]) + cd(P, S["rst_x"]) + (cd(NL, S["nlat"]) if kind == "sa" else cg(NL, S["s2"])),
              ko=S.get("co", CO) + cd(NL, S["nlat"]) + cd(P, S["plat"]) + cd(P, S.get("rst_o", 0)) + cg(NL, S["nlat"]) + cg(P, S["plat"]))
    for k in KT[kind]:
        gam = (r[f"m{k[:2]}0"] - r["mz"]) / Q / G
        part = 2 * gam ** 2 * kT * cn[k]
        res["parts"][k] = part; res.setdefault("c_node", {})[k] = cn[k]; var += part
    res["tail_gamma_rel"] = abs((r["mta0"] - r["mz"]) / Q / G) / max(1e-30, max(abs((r[f"min{j}"] - r["mz"]) / Q / G) for j in range(NT)))
    res["sigma_n"] = math.sqrt(var)
    res["sens_vt"] = {k: (r[f"mv{k[:2]}"] - r["mz"]) / G / 50e-6 for k in KEYS[kind]}
    res["sens_beta"] = {k: (r[f"mb{k[:2]}"] - r["mz"]) / G / 1e-4 for k in KEYS[kind]}
    return res

def mism(cand):
    """Card pair mismatch (sigma VT in V, sigma beta relative) of each pair of the candidate."""
    S, out = CAND[cand], {}
    for k, (pre, dev) in KEYS[S["kind"]].items():
        a = prim.avt_at(CARD["mismatch"]["nfet_01v8_lvt" if dev == NL else "pfet_01v8"], S[k], 0.15)
        out[k] = (a["avt_pair_Vum"] / math.sqrt(S[k] * 0.15), a["abeta_pair_um"] / math.sqrt(S[k] * 0.15), a["size"])
    return out

def one(job):
    cand, c = job
    t = timing(cand, c)
    r = isf(cand, c, t["td3"])
    S, M = CAND[cand], mism(cand)
    r["sigma_os"] = math.sqrt(sum((r["sens_vt"][k] * M[k][0]) ** 2 + (r["sens_beta"][k] * M[k][1]) ** 2 for k in M))
    v = c[2]
    r.update(cand=cand, corner=ckey(c), td=[t["td0"], t["td1"], t["td2"]], t_reset=max(t[f"tr{k}"] for k in range(3)), t_obs=t["td3"],
             tau_lo=(t["td0"] - t["td1"]) / math.log(50), tau_hi=(t["td1"] - t["td2"]) / math.log(16),
             e_dec=(abs(t["qsup"]) + abs(t["qclk"]) + abs(t.get("qclkb", 0.0))) * v, e_supply=abs(t["qsup"]) * v,
             c_in=CARD["switch"]["nfet_01v8_lvt"]["caps"]["0"]["cgg_on_w"] * S["inp"], mismatch_card=M)
    return r

def card_noise(cand, c):
    """prim.comparator_noise with charge_pipe's inputs (gm/Id 10 point of card.gamma, their integration capacitance and 0.5 V swing, ASSUMED there)."""
    S, gm = CAND[cand], CARD["gamma"]["data"]["nfet_01v8_lvt"]["0.15"]
    nl = CARD["switch"]["nfet_01v8_lvt"]["caps"]
    cint = nl["0.9"]["c_drain_fixed_w"] * (S["inp"] + S.get("nlat", 0)) + nl["0.9"]["cgg_on_w"] * S.get("nlat", 0) + CW + S["cx"]
    return prim.comparator_noise(gm["gm_S"] / gm["id_A"], gm["gamma"], cint, 0.5, 273.15 + c[1])

if __name__ == "__main__":
    cands = [a for a in sys.argv[1:] if a in CAND] or list(CAND)
    extra = [(a.split("/")[0], int(a.split("/")[1]), float(a.split("/")[2])) for a in sys.argv[1:] if a.count("/") == 2 and a not in map(ckey, CORNERS)]     # other corners, for the offset drift only -> results/cmp_<cand>_extra.json
    cs = extra or [c for c in CORNERS if ckey(c) in sys.argv[1:]] or CORNERS
    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(one, [(k, c) for k in cands for c in cs]))
    for k in cands:
        rows = [r for r in res if r["cand"] == k]
        for r in rows:
            r["sigma_card_formula"] = card_noise(k, next(c for c in CORNERS + extra if ckey(c) == r["corner"]))
            print(f"{k} {r['corner']:12s} td {[round(x * 1e12) for x in r['td']]} ps rst {r['t_reset'] * 1e12:.0f} tau {r['tau_lo'] * 1e12:.0f}/{r['tau_hi'] * 1e12:.0f} ps  noise {r['sigma_n'] * 1e6:.0f} uV (card formula {r['sigma_card_formula'] * 1e6:.0f})"
                  f"  os {r['sigma_os'] * 1e3:.2f} mV  E {r['e_dec'] * 1e15:.0f} fJ  gain {r['gain']:.0f} zero {r['zero']:.2e} lin {max(r['lin'].values()) * 1e3:.1f} mV tail {r['tail_gamma_rel']:.1e}", flush=True)
        if extra:
            json.dump(rows, open(HERE / f"results/cmp_{k}_extra.json", "w"), indent=1)
        elif len(rows) == len(CORNERS):
            json.dump(rows, open(HERE / f"results/cmp_{k}.json", "w"), indent=1)
