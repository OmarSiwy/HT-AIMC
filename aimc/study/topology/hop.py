"""Transfer (hop) bench, same deck for old and new. One line as in charge_pipe/decks.py (in-cell drivers scaled with the driven fraction, floating line, met4 wire R and C from
the card, reset device and the other seven sampling switches as junction load, NMOS sampling switch at gate VDD with half-size dummy, CDAC as the sampling capacitor, opening edge).
 h0  present: line reset to 0, driven fraction x goes 0 -> VDD.                    switch widths 12 (present) and 24 um
 h1  complementary drive (both arms fire: +w up on one line, down on the other): lines rest at VR = 0.2 VDD, a fraction x goes up on line 'u' and down on line 'd',
     0.17 of the line rests at VDD (results/line_stats2.json rest_high_P mean); sample = V(u) - V(d).
 reset: r0 the line from X_FS VDD through the reset device (charge_pipe's bench); r0c the same after a real hop with the drivers returning at the same time;
        r1 complementary lines shorted by one equalising device (80 um) with the drivers returning, 8 um keepers to VR.
 noise: .noise on the linearised deck at the settled operating point (switch closed), integrated to 1 THz = sampled noise on the CDAC.
usage: [HOP_CDAC=64] hop.py [corner ...] -> results/hop.json (results/hop_cs64.json)"""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
from sim import *
os.environ["AIMC_KIT"] = str(KIT)
sys.path.insert(0, str(SCR / "cp_copy"))
import geom as G                                             # charge_pipe's geometry and intents, read from the scratch copy (sha in record.md)
LIBA = json.load(open(SCR / "cp_copy/results/digital.json"))["cell_areas_um2"]
D = G.DES["n01"]
CCELL, CWIRE, RWIRE = G.line("n01", LIBA)
NCD = int(os.environ.get("HOP_CDAC", D["cdac"]))             # CDAC units per side = sampling capacitor; 128 is charge_pipe's, HOP_CDAC=64 is the smaller one tried here
SFX = "" if NCD == D["cdac"] else f"_cs{NCD}"
CS, U = NCD * G.C_SUB, G.units("n01")
CJW = CARD["switch"]["nfet_01v8_lvt"]["caps"]["0"]["c_drain_fixed_w"]
LEV0 = (0.05, 0.10, 0.15, 0.20, 0.25, 0.34, 0.42)
LEV1 = (0.05, 0.10, 0.15, 0.183, 0.20, 0.25)
WSW = (12, 24)
TT = (0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5, 0.6, 0.8, 1.0, 1.5, 2.4)      # ns after the driver edge (charge_pipe's grid)
TR = (0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.7, 1.0)                     # ns after the reset edge
VRF, H0 = 0.2, 0.17
scale = lambda x: x * U * G.SUB / (8 * max(D["wbits"]))                       # driven capacitance in units of the largest group (charge_pipe)

def line(t, vdd, up, dn, wsw, vr, high, edge="hg", sw="sg", dm="sd", rst_w=None, rst_gate="0", rst_to="0"):
    """One line, tag t. up / dn: fractions driven 0->VDD / VDD->0 at the edge; high: fraction resting at VDD."""
    b, ic = [], {}
    rest = 1 - up - dn - high
    if up:
        b += [mos(f"un{t}", f"bu{t}", edge, "0", "0", NL, D["wn"] * scale(up)), mos(f"up{t}", f"bu{t}", edge, "vdd", "vdd", P, D["wp"] * scale(up)), f"cu{t} bu{t} hl{t} {up * CCELL}"]
    if dn:
        b += [mos(f"dn{t}", f"bd{t}", edge + "b", "0", "0", NL, D["wn"] * scale(dn)), mos(f"dp{t}", f"bd{t}", edge + "b", "vdd", "vdd", P, D["wp"] * scale(dn)), f"cd{t} bd{t} hl{t} {dn * CCELL}"]
    if high:
        b += [f"ch{t} hl{t} vdd {high * CCELL}"]
    b += [f"cg{t} hl{t} 0 {rest * CCELL + CWIRE / 2}", f"rw{t} hl{t} hm{t} {RWIRE / 2}", f"cw{t} hm{t} 0 {CWIRE / 2}",
          mos(f"rs{t}", f"hl{t}", rst_gate, rst_to, "0", NL, rst_w or D["w_rst"]),
          mos(f"sw{t}", f"hm{t}", sw, f"hs{t}", "0", NL, wsw), mos(f"dm{t}", f"hs{t}", dm, f"hs{t}", "0", NL, wsw / 2), f"cs{t} hs{t} 0 {CS}",
          mos(f"of{t}", f"hm{t}", "0", "0", "0", NL, wsw), f"co{t} hm{t} 0 {7 * wsw * CJW}"]
    ic = {f"hl{t}": vr, f"hm{t}": vr, f"hs{t}": vr}
    return b, ic

def deck(c):
    p, T, v = c
    vr = VRF * v
    src = lambda n, a, bb, t: f"v{n} {n} 0 pulse({a} {bb} {t} 30p 30p 20n 60n)"
    b = [f"vdd vdd 0 {v}", f".temp {T}", f"vvr vr 0 {vr}", src("hg", v, 0, "2n"), src("hgb", 0, v, "2n"), src("sg", v, 0, "4.5n"), src("sd", 0, v, "4.5n")]
    ic, m = {}, []
    def add(t, *a, **k):
        bb, i = line(t, v, *a, **k); b.extend(bb); ic.update(i)
        m.extend([f"meas tran {t}_{j} find v(hs{t}) at={2.015 + tt}n" for j, tt in enumerate(TT)] + [f"meas tran {t}_h find v(hs{t}) at=5n", f"meas tran {t}_i find v(hl{t}) at=1.9n"])
    for w in WSW:
        for i, x in enumerate(LEV0):
            add(f"a{w}x{i}", x, 0, w, 0.0, 0.0)
        for i, x in enumerate(LEV1):
            add(f"u{w}x{i}", x, 0, w, vr, H0, rst_w=80, rst_to="vr"); add(f"d{w}x{i}", 0, x, w, vr, H0, rst_w=80, rst_to="vr")
    # resets. r0: charge_pipe's bench
    tol = G.X_FS * v / 2 ** (D["nbit"] + 1)
    b += [src("rg", 0, v, "2n"), f"cq q 0 {CCELL + CWIRE}", mos("q", "q", "rg", "0", "0", NL, D["w_rst"])]
    ic["q"] = G.X_FS * v
    m += [f"meas tran tq trig v(rg) val={v / 2} rise=1 targ v(q) val={tol} fall=last"]
    # r0c and r1: a real hop at 0.25 (edge 2 n, sample 4.5 n), then at 5 n the drivers return and the reset / equalising device turns on
    b += [f"vhr hr 0 pwl(0 {v} 2n {v} 2.03n 0 5n 0 5.03n {v})", f"vhrb hrb 0 pwl(0 0 2n 0 2.03n {v} 5n {v} 5.03n 0)", src("r5", 0, v, "5n")]
    bb, i = line("rc", v, G.X_FS, 0, 12, 0.0, 0.0, edge="hr", rst_gate="r5"); b += bb; ic.update(i)
    for w in (80, 160):
        for s, (u, d) in (("u", (G.X_FS, 0)), ("d", (0, G.X_FS))):
            bb, i = line(f"e{w}{s}", v, u, d, 12, vr, H0, edge="hr", rst_w=8, rst_gate="r5", rst_to="vr"); b += bb; ic.update(i)
        b += [mos(f"eq{w}", f"hle{w}u", "r5", f"hle{w}d", "0", NL, w)]
    m += [f"let ed{w}=v(hle{w}u)-v(hle{w}d)" for w in (80, 160)] + [f"let ec{w}=(v(hle{w}u)+v(hle{w}d))/2" for w in (80, 160)]
    for j, t in enumerate(TR):
        m += [f"meas tran rc_{j} find v(hlrc) at={5.015 + t}n"] + [f"meas tran e{w}_{j} find ed{w} at={5.015 + t}n" for w in (80, 160)]
        m += [f"meas tran ecm{w}_{j} find ec{w} at={5.015 + t}n" for w in (80, 160)]
    ics = [f".ic v({k})={x}" for k, x in ic.items()]
    return "\n".join(b + ics + [".control", "option reltol=1e-5", "tran 2p 6.1n 0 4p", *m, ".endc", ".end"])

def noise_deck(c, m):
    """Settled operating point at level 0.25, switch closed. The floating line is held at the level the transient reached by 1e9 ohm (its own noise sits below 100 Hz,
    under the band). Output: V on the CDAC; integrated from 1 kHz to 1 THz = the noise the opening switch samples. Three lines: present, complementary up, complementary down."""
    p, T, v = c
    b = [f"vdd vdd 0 {v}", f".temp {T}", f"vvr vr 0 {VRF * v}", "vhg hg 0 0", f"vhgb hgb 0 {v}", f"vsg sg 0 {v} ac 1", "vsd sd 0 0"]
    for t, a, key in (("n0", (G.X_FS, 0, 12, 0.0, 0.0), "a12x4_12"), ("n1", (G.X_FS, 0, 12, VRF * v, H0), "u12x5_12"), ("n2", (0, G.X_FS, 12, VRF * v, H0), "d12x5_12")):
        bb, ic = line(t, v, *a, **(dict(rst_w=80, rst_to="vr") if t != "n0" else {}))
        b += bb + [f"vk{t} k{t} 0 {m[key]}", f"rk{t} hl{t} k{t} 1e9"] + [f".nodeset v({n}{t})={m[key]}" for n in ("hl", "hm", "hs")]
    ctl = [".control"]
    for t in ("n0", "n1", "n2"):
        ctl += [f"noise v(hs{t}) vsg dec 20 1e3 1e12", "print onoise_total", "destroy all"]
    return "\n".join(b + ctl + [".endc", ".end"])

def one(c):
    p, T, v = c
    out, d = run(f"hop{SFX}_{p}_{T}_{v}", p, deck(c))
    m = meas(out)
    for k, x in m.items():
        if k.endswith("_i"):
            assert abs(x - (0.0 if k.startswith(("a", "rc")) else VRF * v)) < 2e-3, (c, k, x)        # the floating line is where the deck put it just before the edge
    assert abs(m["ecm80_9"] - VRF * v) < 0.05 * v
    on, dn = run(f"hopn{SFX}_{p}_{T}_{v}", p, noise_deck(c, m), klu=False)
    nz = [float(x) for x in re.findall(r"onoise_total\s*=\s*([-+0-9.eE]+)", on)]
    assert len(nz) == 3, on[-2000:]
    return dict(corner=ckey(c), m=m, noise_vrms=dict(h0=nz[0], h1_up=nz[1], h1_dn=nz[2]), deck_sha=sha(d / "deck.sp"))

if __name__ == "__main__":
    cs = [c for c in CORNERS if ckey(c) in sys.argv[1:]] or CORNERS
    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(one, cs))
    if len(cs) == len(CORNERS):
        json.dump(dict(geom=dict(ccell=CCELL, cwire=CWIRE, rwire=RWIRE, cs=CS, units=U, des=D, vr_frac=VRF, high=H0, lev0=LEV0, lev1=LEV1, tt=TT, tr=TR), corners=res), open(HERE / f"results/hop{SFX}.json", "w"), indent=0)
    for r in res:
        print(r["corner"], len(r["m"]), "measures; sampled noise uV", {k: round(x * 1e6, 1) for k, x in r["noise_vrms"].items()})
