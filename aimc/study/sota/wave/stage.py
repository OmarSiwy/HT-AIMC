"""Transistor-level decks of the two summing stages (ngspice, single-section include through flow.section_text; runner after study/topology/sim.py, read and re-typed here; scratch p3_wave only).
 smp    the passive stage: c01's own sampler (5 um hvt PMOS) between a 64-row line and the sampled converter node (CDAC 50 fF + 'huge' comparator gate). A differential converter that samples two
        signal lines of opposite sign (instead of a line and a dummy) IS the sum of two segments; what the deck gives is the single-ended curve held(line) at 9 levels: gain, pedestal, curvature,
        settling error at the end of t_sh. Line swing +-0.16 V around 0.9 VDD (the largest power-of-two range in use, 128 LSB of 8 units).
 smpn   noise of that stage: .noise at the tracking operating point, integrated 1 MHz .. 10 THz at the held node (the kT/C that the opening sampler leaves on the converter node; the line is kept at its
        level by a noiseless 1 Mohm, corner 0.1 MHz, so the reset noise of the whole line, which the view already has, is not in the number). Analytic: kT C_L / (C_h (C_L + C_h)).
 smpt   the same number by a time-domain run: the sampler replaced by a linear resistor of its simulated on-resistance with a white trnoise source in series (independent of .noise).
 buf    the active stage of the document: a unity-gain buffer that copies the held partial sum onto the next 64-row line (1.53 pF). Five-transistor OTA, lvt NMOS pair, PMOS mirror, ideal tail source
        (generous). Two sizings fixed before the runs: 'fast' L 0.15 / 0.25 um, 'long' L 0.5 / 0.5 um; gm for 8.3 time constants in t_dac at ss/-40/1.62 at gm/Id 10 (card).
        DC transfer (gain error and usable range), 100 mV step (time to 66 uV = 1/4 of the typical LSB), integrated output noise on the line, supply current. Offset from the card's mismatch (Pelgrom).
usage: stage.py smp|smpn|smpt|buf [corner ...]  -> results/<name>.json"""
import json, math, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
AIMC = HERE.parents[2]
sys.path[:0] = [str(AIMC / "flow")]
import flow, prim
SCR = Path("/tmp/claude-1000/-home-omare-Documents-Projects-Research-HT-AIMC/0a750a55-d20a-474a-8388-47784607e323/scratchpad/p3_wave")
CARD = json.load(open(AIMC / "flow/kit/sky130A/card.json"))
LIB, _ = flow.models()
INI = (LIB.parents[2] / "libs.tech/ngspice/spinit").read_text().replace("num_threads=8", "num_threads=1")
NL, P, PH = "sky130_fd_pr__nfet_01v8_lvt", "sky130_fd_pr__pfet_01v8", "sky130_fd_pr__pfet_01v8_hvt"
SD = CARD["rules"]["sd_extension_end"]["value"]
CORNERS = [("tt", 27, 1.8), ("ss", -40, 1.62), ("ss", 125, 1.62), ("fs", 125, 1.62), ("sf", 125, 1.62)]
ckey = lambda c: "%s/%d/%g" % c
CS = json.load(open(AIMC / "study/charge_static/params.json"))["views"]["c01_tall_seg"]          # read-only: c01's widths, line capacitance and phase times per corner
W, NIL = CS["widths"], CS["n_il"]
CG = CARD["switch"]["nfet_01v8_lvt"]["caps"]["0"]["cgg_on_w"]
CJP = CARD["switch"]["pfet_01v8_hvt"]["caps"]["0"]["c_drain_fixed_w"]
C_HOLD = 50e-15 + 40 * CG                                  # c01: c_s + gate of the 40 um pair
FS = 0.16
K = prim.K


def mos(name, d, g, s, b, dev, w, l=0.15, wf=5.0):
    n = max(1, math.ceil(w / wf - 1e-9)); w1 = w / n
    return "\n".join(f"x{name}_{i} {d} {g} {s} {b} {dev} w={w1:g} l={l} nf=1 ad={w1 * SD:.4g} as={w1 * SD:.4g} pd={2 * (w1 + SD):.4g} ps={2 * (w1 + SD):.4g}" for i in range(n))


def run(name, corner, body, klu=True, timeout=3000):
    d = SCR / "runs" / name; d.mkdir(parents=True, exist_ok=True)
    inc = SCR / "lib" / f"{corner}.spice"; inc.parent.mkdir(exist_ok=True)
    txt = flow.section_text(LIB, corner)
    if not (inc.exists() and inc.read_text() == txt):
        inc.write_text(txt)
    (d / "deck.sp").write_text(f"* {name} {corner}\n.option scale=1.0u\n.include {inc}\n" + body)
    (d / ".spiceinit").write_text(INI if klu else re.sub(r"(?im)^\s*option\s+klu.*$", "", INI))     # ngspice 45: .noise does not run with KLU
    r = subprocess.run(["ngspice", "-b", "deck.sp"], cwd=d, capture_output=True, text=True, timeout=timeout, env={**os.environ, "HOME": str(d), "OMP_NUM_THREADS": "1"})
    (d / "log").write_text(r.stdout + r.stderr)
    bad = re.findall(r"(?i)singular matrix|stepping failed|too small|simulation\(s\) aborted|interrupted due to error|measure .*failed|no such vector|fatal|unknown subckt", r.stdout + r.stderr)
    assert not bad and r.returncode == 0, (name, r.returncode, sorted(set(bad)))
    return r.stdout, d


meas = lambda out: {k.lower(): float(v) for k, v in re.findall(r"^(\w+)\s*=\s*([-+0-9.eE]+)", out, re.M)}


def line(c):
    q = CS["corners"][ckey(c)]
    cl = q["info"]["c_line_F"]
    return cl, cl - C_HOLD - (NIL * W["w_s"] + W["w_rst"]) * CJP, q["params"]["t_dac"], q["params"]["t_sh"]


def smp(c):
    p, T, v = c
    cl, lin, tdac, tsh = line(c)
    t1 = 0.3e-9 + tdac; t2 = t1 + 30e-12; t3 = t2 + tsh
    lev = [-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1]
    b = [f"vdd vdd 0 {v}", f".temp {T}", f"vr vr 0 {0.9 * v}", f"vg g 0 pwl(0 0 {t1:.5g} 0 {t1 + 20e-12:.5g} {v})", f"vs s 0 pwl(0 0 {t3:.5g} 0 {t3 + 20e-12:.5g} {v})", "vz z 0 0", f"voff off 0 {v}"]
    m = []
    for i, L in enumerate(lev + [-1, 1]):
        n, gate = f"k{i}", "s" if i < len(lev) else "z"                    # the last two copies keep the sampler closed: the settled value
        a = L * FS * cl / (0.5 * lin)
        b += [f"vx{n} x{n} 0 pwl(0 0 {t2:.5g} 0 {t2 + 20e-12:.5g} {a:.6g})", f"cb{n} l{n} x{n} {0.5 * lin:.5g}", f"cg{n} l{n} 0 {0.5 * lin:.5g}",
              mos(f"r{n}", f"l{n}", "g", "vr", "vdd", PH, W["w_rst"]), mos(f"s{n}", f"l{n}", gate, f"h{n}", "vdd", PH, W["w_s"]),
              mos(f"o{n}", f"l{n}", "off", f"o{n}", "vdd", PH, (NIL - 1) * W["w_s"]), f"co{n} o{n} 0 {(NIL - 1) * C_HOLD:.5g}", f"ro{n} o{n} vr 1", f"ch{n} h{n} 0 {C_HOLD:.5g}"]
        m += [f"meas tran b{n} find v(h{n}) at={t3 - 5e-12:.6g}", f"meas tran a{n} find v(h{n}) at={t3 + 0.2e-9:.6g}", f"meas tran e{n} find v(h{n}) at={t3 + 3e-9:.6g}", f"meas tran p{n} find v(l{n}) at={t1 + 25e-12:.6g}"]
    out, _ = run(f"smp_{p}_{T}_{v}", p, "\n".join(b + [".control", "option reltol=1e-5 vntol=1e-8 abstol=1e-13 gmin=1e-15", f"tran 10p {t3 + 3.05e-9:.6g} 0 20p", *m, ".endc", ".end"]))
    r = meas(out)
    n = len(lev)
    x = np.array(lev) * FS
    held = np.array([r[f"ak{i}"] for i in range(n)])
    co = np.polyfit(x, held, 3)[::-1]                                         # held = h0 + g1 x + g2 x^2 + g3 x^3, x = ideal line step with the converter node attached
    lin_fit = np.polyfit(x, held, 1)
    return dict(corner=ckey(c), t_sh=tsh, levels_V=list(x), held_V=list(held), before_V=[r[f"bk{i}"] for i in range(n)], rest_V=0.9 * v, reset_pedestal_V=r["pk4"] - 0.9 * v,
                h0_minus_rest_V=co[0] - 0.9 * v, g1=co[1], g2_per_V=co[2], g3_per_V2=co[3], inl_max_V=float(np.abs(held - np.polyval(lin_fit, x)).max()),
                opening_step_V=[r[f"ak{i}"] - r[f"bk{i}"] for i in range(n)],
                settle_err_V=[r[f"bk{0}"] - r[f"ek{n}"], r[f"bk{n - 1}"] - r[f"ek{n + 1}"]], highest_line_V=float(max(r[f"bk{n-1}"], 0.9 * v + FS)), vdd=v)


def smp_noise_deck(c, linear_r=None, tran=None):
    p, T, v = c
    cl, lin, _, _ = line(c)
    b = [f"vdd vdd 0 {v}", f".temp {T}", f"vr vr 0 {0.9 * v} ac 1", f"voff off 0 {v}", "vz z 0 0", f"cl l 0 {lin:.5g}", f"rk l vr 1e6 noisy=0", f".nodeset v(l)={0.9 * v} v(h)={0.9 * v} v(o)={0.9 * v}", f"ch h 0 {C_HOLD:.5g}",
         mos("r", "l", "off", "vr", "vdd", PH, W["w_rst"]), mos("o", "l", "off", "o", "vdd", PH, (NIL - 1) * W["w_s"]), "ro o vr 1 noisy=0"]
    if linear_r is None:
        b += [mos("s", "l", "z", "h", "vdd", PH, W["w_s"])]
    else:
        dt = tran[0]
        b += [f"rs l n1 {linear_r:.6g} noisy=0", f"vn n1 h dc 0 trnoise({math.sqrt(2 * K * (273.15 + T) * linear_r / dt):.6g} {dt:.3g} 0 0)", f"cj h 0 {W['w_s'] * CJP:.5g}", f"cj2 l 0 {W['w_s'] * CJP:.5g}"]
    return b


def smpn(c):
    p, T, v = c
    cl, lin, _, _ = line(c)
    b = smp_noise_deck(c)
    out, _ = run(f"smpn_{p}_{T}_{v}", p, "\n".join(b + [".control", "op", "let ron = (v(l)-v(h))", "noise v(h) vr dec 40 1e6 1e13", "setplot noise2", "print onoise_total", "setplot op1",
                                                           f"let gds = @m.xs_0.m{PH}[gds]", "print gds", ".endc", ".end"]), klu=False)
    r = meas(out)
    cL = cl - C_HOLD                                                           # everything on the line side, junctions included
    ch = C_HOLD + W["w_s"] * CJP
    ana = math.sqrt(K * (273.15 + T) * cL / (ch * (cL + ch)))
    return dict(corner=ckey(c), sigma_noise_V=r["onoise_total"], analytic_V=ana, ktc_hold_alone_V=prim.ktc_vrms(C_HOLD, 273.15 + T), ron_ohm=1 / r["gds"], c_hold_F=C_HOLD, c_line_side_F=cL,
                differential_V=math.sqrt(2) * r["onoise_total"])


def smpt(c, ron):
    p, T, v = c
    dt, tend = 2e-12, 400e-9
    b = smp_noise_deck(c, linear_r=ron, tran=(dt,))
    out, d = run(f"smpt_{p}_{T}_{v}", p, "\n".join(b + [f".ic v(l)={0.9 * v} v(h)={0.9 * v}", ".control", f"tran {dt} {tend} 0 {dt} uic", "wrdata h.txt v(h) v(l)", ".endc", ".end"]))
    a = np.loadtxt(d / "h.txt")
    t, h, l = a[:, 0], a[:, 1], a[:, 3]
    k = t > 5e-9
    step = max(1, int(0.5e-9 / dt))
    s = float(h[k].std(ddof=1))
    (d / "h.txt").unlink()
    return dict(corner=ckey(c), sigma_tran_V=s, n_independent=int(k.sum() / step), se_V=s / math.sqrt(2 * (k.sum() / step - 1)), ron_ohm=ron, dt=dt, t_end=tend, line_sigma_V=float(l[k].std(ddof=1)))


BUF = dict(fast=dict(wn=64, ln=0.15, wp=128, lp=0.25, it=3.2e-3), long=dict(wn=150, ln=0.5, wp=300, lp=0.5, it=3.2e-3))


def buf(c, kind):
    p, T, v = c
    S = BUF[kind]
    cl = line(c)[0]
    core = lambda t, inp: [mos(f"1{t}", f"d1{t}", inp, f"t{t}", "0", NL, S["wn"], S["ln"], 8.0), mos(f"2{t}", f"o{t}", f"o{t}", f"t{t}", "0", NL, S["wn"], S["ln"], 8.0),
                           mos(f"3{t}", f"d1{t}", f"d1{t}", "vdd", "vdd", P, S["wp"], S["lp"], 8.0), mos(f"4{t}", f"o{t}", f"d1{t}", "vdd", "vdd", P, S["wp"], S["lp"], 8.0),
                           f"it{t} t{t} 0 {S['it']}", f"cl{t} o{t} 0 {cl:.5g}"]
    mid = 0.6 * v                                    # second run: the first (results/buf_first_levels.json) stepped around 0.76 VDD, where the DC transfer showed the buffer does not follow
    b = [f"vdd vdd 0 {v}", f".temp {T}", f"vin in 0 {mid} ac 1", f"vst st 0 pwl(0 {mid - 0.05} 1n {mid - 0.05} 1.02n {mid + 0.05})"] + core("a", "in") + core("b", "st")
    ctl = [".control", "option reltol=1e-5 abstol=1e-13 vntol=1e-8", f"dc vin {0.3 * v:.4g} {v + 0.1:.4g} 0.01", "wrdata dc.txt v(oa) i(vdd)",
           f"alter vin dc = {mid}", "op", f"let gm1 = @m.x1a_0.m{NL}[gm]", f"let gds2 = @m.x2a_0.m{NL}[gds]", f"let gds4 = @m.x4a_0.m{P}[gds]", f"let gm3 = @m.x3a_0.m{P}[gm]", "print gm1 gds2 gds4 gm3",
           "noise v(oa) vin dec 40 1e3 1e12", "setplot noise2", "print onoise_total", "tran 1p 6n", "wrdata tr.txt v(ob)", ".endc", ".end"]
    out, d = run(f"buf_{kind}_{p}_{T}_{v}", p, "\n".join(b + ctl), klu=False)
    r = meas(out)
    a = np.loadtxt(d / "dc.txt"); x, y = a[:, 0], a[:, 1]
    g = np.gradient(y, x)
    res = dict(corner=ckey(c), kind=kind, sizes=S, c_load_F=cl, gm1_S=r["gm1"] * math.ceil(S["wn"] / 8), a0=r["gm1"] / (r["gds2"] + r["gds4"]), noise_out_V=r["onoise_total"], ktc_line_V=prim.ktc_vrms(cl, 273.15 + T),
               i_supply_A=S["it"], p_W=S["it"] * v, window={})
    ok = np.where(g >= 0.97 * g.max())[0]                                   # the input range over which the stage follows (slope within 3 % of its best)
    res["follows_from_V"], res["follows_to_V"], res["best_slope"] = float(x[ok[0]]), float(x[ok[-1]]), float(g.max())
    for name, rest in (("0.9vdd", 0.9 * v), ("0.76vdd", 0.76 * v), ("0.6vdd", 0.6 * v)):
        for sw in (0.08, 0.16, 0.33):
            k = (x >= rest - sw - 1e-6) & (x <= rest + sw + 1e-6)
            f = np.polyfit(x[k], y[k], 1)
            res["window"][f"{name}+-{sw}"] = dict(gain=float(f[0]), gain_min=float(g[k].min()), gain_max=float(g[k].max()), inl_max_V=float(np.abs(y[k] - np.polyval(f, x[k])).max()),
                                                   offset_sys_V=float(np.polyval(f, rest) - rest), above_vdd=bool(rest + sw > v))
    tr = np.loadtxt(d / "tr.txt"); t, o = tr[:, 0], tr[:, 1]
    fin = o[-1]; k = np.where((np.abs(o - fin) > 66e-6) & (t > 1e-9))[0]
    res["t_settle_66uV_s"] = float(t[k[-1]] - 1.02e-9) if len(k) else 0.0
    res["overshoot_V"] = float(o[t > 1e-9].max() - fin)
    mn, mp = CARD["mismatch"]["nfet_01v8_lvt"], CARD["mismatch"]["pfet_01v8"]
    sn = prim.avt_at(mn, S["wn"], S["ln"])["avt_pair_Vum"] / math.sqrt(S["wn"] * S["ln"]); sp = prim.avt_at(mp, S["wp"], S["lp"])["avt_pair_Vum"] / math.sqrt(S["wp"] * S["lp"])
    res["offset_sigma_V"] = math.hypot(sn, sp * r["gm3"] / r["gm1"] * math.ceil(S["wp"] / 8) / math.ceil(S["wn"] / 8))
    for f_ in ("dc.txt", "tr.txt"):
        (d / f_).unlink()
    return res


if __name__ == "__main__":
    what = sys.argv[1]
    cs = [c for c in CORNERS if ckey(c) in sys.argv[2:]] or CORNERS
    with ThreadPoolExecutor(3) as ex:
        if what == "smp":
            R = list(ex.map(smp, cs))
        elif what == "smpn":
            R = list(ex.map(smpn, cs))
        elif what == "smpt":
            N = {r["corner"]: r for r in json.load(open(HERE / "results/smpn.json"))}
            R = list(ex.map(lambda c: smpt(c, N[ckey(c)]["ron_ohm"]), cs))
        elif what == "buf":
            R = list(ex.map(lambda a: buf(*a), [(c, k) for k in BUF for c in cs]))
    json.dump(R, open(HERE / f"results/{what}.json", "w"), indent=1)
    for r in R:
        print(json.dumps({k: (float("%.4g" % x) if isinstance(x, float) else x) for k, x in r.items() if not isinstance(x, (list, dict))}))
