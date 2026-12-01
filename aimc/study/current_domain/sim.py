"""Small ngspice decks this family needs beyond the card. python3 sim.py OUTDIR [cell|comp|mc ...] (inside nix develop)
 cell: triode nfet as resistor (V_DS up to 0.2 V at L the card has no V_DS=0 data for), every section x temp x VDD
 comp: StrongARM decision time against overdrive and input common mode (card.checks: latch prediction +78 % at ss/-40/1.62)
 mc  : sigma(G)/G of one triode unit, 200 copies, *_mm sections
One section per deck, included with flow.section_text (the kit's own lines, includes absolute). Decks are kept in decks/, raw output in OUTDIR."""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from gmidw import raw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "flow"))
sys.dont_write_bytecode = True
from flow import section_text

PDK = Path(os.environ["PDK_ROOT"]) / "sky130A"
LIB = PDK / "libs.tech/ngspice/sky130.lib.spice"
SECT, TEMPS, VDDS = ["tt", "ss", "ff", "sf", "fs"], [-40, 27, 125], [1.62, 1.8, 1.95, 1.98]
W, LS = 0.42, [0.5, 1.0, 2.0, 4.0, 8.0]           # CHOICE: minimum width (rules.nfet_wmin_std), lengths swept
VCM, VRD = 0.4, 0.2                                # CHOICE: column virtual ground (TIA), row amplitude; rows go DOWN from V_CM to V_CM - V_RD
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/nonexistent")
N, P = "sky130_fd_pr__nfet_01v8", "sky130_fd_pr__pfet_01v8"
NL = "sky130_fd_pr__nfet_01v8_lvt"


def ng(name, lines, sect, temp, seed=None):
    d = OUT / name; d.mkdir(parents=True, exist_ok=True)
    head = [f"* {name}"] + ([f".option seed={seed}"] if seed else []) + [".option scale=1.0u", section_text(LIB, sect), f".temp {temp}"]
    deck = "\n".join(head + lines + [".end", ""])
    (d / "deck.sp").write_text(deck)
    (HERE / "decks" / f"{name}.sp").write_text(deck.replace(str(PDK), "$PDK_ROOT/sky130A"))
    (d / ".spiceinit").write_text((PDK / "libs.tech/ngspice/spinit").read_text().replace("num_threads=8", "num_threads=1"))
    r = subprocess.run(["ngspice", "-b", "deck.sp"], cwd=d, capture_output=True, text=True, timeout=1800)
    (d / "log").write_text(r.stdout + r.stderr)
    bad = [l for l in (r.stdout + r.stderr).splitlines() if re.search(r"^Error|too many args|Timestep too small|aborted|unknown subckt|singular matrix", l) and "incomplete or empty netlist" not in l]
    if bad or r.returncode < 0:
        raise RuntimeError(f"{name}: rc {r.returncode} {bad[:3]} (log {d / 'log'})")
    return d


def mos(n, d, g, s, b, dev, w, l):
    return f"x{n} {d} {g} {s} {b} {dev} w={w} l={l} nf=1 ad={w*0.265:.4f} as={w*0.265:.4f} pd={2*w+0.53:.3f} ps={2*w+0.53:.3f}"


def cell(a):
    s, t = a
    L = [f"vc c 0 {VCM}", f"vr r 0 {VCM}", "vg g 0 1.8"]
    for i, l in enumerate(LS):
        L += [f"vm{i} c d{i} 0", mos(f"a{i}", f"d{i}", "g", "r", 0, N, W, l)]
    L += [".control"]
    for v in VDDS:
        L += [f"alter vg {v}", f"dc vr {VCM} {VCM - VRD} {-VRD / 20}", f"write v{v}.raw " + " ".join(f"i(vm{i})" for i in range(len(LS)))]
    d = ng(f"cell_{s}_{t}", L + [".endc"], s, t)
    out = {}
    for v in VDDS:
        p = raw.read((d / f"v{v}.raw").read_bytes())[0]
        out[str(v)] = {str(l): [float(x) for x in np.array(p.vector(f"i(vm{i})"))] for i, l in enumerate(LS)}
        for l, y in out[str(v)].items():
            assert len(y) == 21 and abs(y[0]) < 1e-11 and all(b > a for a, b in zip(y[1:], y[2:])), ("cell sweep", s, t, v, l)
    return s, t, out


def comp(a):
    """StrongARM: tail 8, input 4, n 4, p 2 (um, lvt n), reset p WR. One testbench per overdrive; tight tolerances so that small overdrives are not lost
    in the solver error. Waveform window long enough for the smallest overdrive. t_dec: clk 50 % -> |diff| = VDD/2, interpolated."""
    s, t = a
    out, over = {}, [20e-3, 2e-3, 0.2e-3, 20e-6, 2e-6, 0.2e-6]
    n = len(over)
    for cmf, WR in ((0.7, 2), (0.7, 6), (0.85, 2), (0.85, 6), (0.5, 2)):
        L = [".option reltol=1e-6 vntol=1e-10 abstol=1e-15", "vdd vdd 0 1.8", "vck ck 0 pulse(0 1.8 2n 20p 20p 30n 80n)"]
        for k in range(n):
            L += [f"vp{k} ip{k} 0 1", f"vn{k} in{k} 0 1",
                  mos(f"t{k}", f"s{k}", "ck", 0, 0, NL, 8, 0.15),
                  mos(f"i1{k}", f"x{k}", f"ip{k}", f"s{k}", 0, NL, 4, 0.15), mos(f"i2{k}", f"y{k}", f"in{k}", f"s{k}", 0, NL, 4, 0.15),
                  mos(f"n1{k}", f"om{k}", f"op{k}", f"x{k}", 0, NL, 4, 0.15), mos(f"n2{k}", f"op{k}", f"om{k}", f"y{k}", 0, NL, 4, 0.15),
                  mos(f"p1{k}", f"om{k}", f"op{k}", "vdd", "vdd", P, 2, 0.15), mos(f"p2{k}", f"op{k}", f"om{k}", "vdd", "vdd", P, 2, 0.15)]
            L += [mos(f"r{j}{k}", f"{nd}{k}", "ck", "vdd", "vdd", P, WR, 0.15) for j, nd in enumerate(("om", "op", "x", "y"))]
            for nd in ("om", "op"):                # load: one inverter per output, 1/2 um
                L += [mos(f"ln{nd}{k}", f"q{nd}{k}", f"{nd}{k}", 0, 0, N, 1, 0.15), mos(f"lp{nd}{k}", f"q{nd}{k}", f"{nd}{k}", "vdd", "vdd", P, 2, 0.15)]
        L += [".control"]
        for v in VDDS:
            L += [f"alter vdd {v}", f"alter @vck[pulse] = [ 0 {v} 2n 20p 20p 30n 80n ]"]
            for k, dv in enumerate(over):
                L += [f"alter vp{k} {cmf * v + dv / 2:.9f}", f"alter vn{k} {cmf * v - dv / 2:.9f}"]
            L += ["tran 5p 45n 0 5p", f"write v{v}.raw v(ck) i(vdd) " + " ".join(f"v(om{k}) v(op{k})" for k in range(n))]
        d = ng(f"comp_{s}_{t}_{cmf}_{WR}", L + [".endc"], s, t)
        for v in VDDS:
            p = raw.read((d / f"v{v}.raw").read_bytes())[0]
            g = lambda x: np.array(p.vector(x)).real
            tt = g("time")
            r = {"over_V": over, "t_dec_s": [], "t_rst_s": []}
            for k in range(n):
                df = np.abs(g(f"v(om{k})") - g(f"v(op{k})")); h = np.where((tt > 2.01e-9) & (tt < 32e-9) & (df > v / 2))[0]
                if len(h):
                    i = h[0]; r["t_dec_s"].append(float(np.interp(v / 2, [df[i - 1], df[i]], [tt[i - 1], tt[i]]) - 2.01e-9))
                else:
                    r["t_dec_s"].append(None)
                lo = np.minimum(g(f"v(om{k})"), g(f"v(op{k})"))
                off = (tt > 32.05e-9) & ((df > 1e-3) | (lo < 0.95 * v))
                r["t_rst_s"].append(float(tt[off][-1] - 32.03e-9) if off.any() else 0.0)
            assert tt[-1] > 44.9e-9, (s, t, v)
            r["q_vdd_C"] = float(-np.trapezoid(g("i(vdd)"), tt) / n)   # per comparator, one decide + reset
            out.setdefault(str(v), {})[f"{cmf}/{WR}"] = r
            (d / f"v{v}.raw").unlink()             # 6 x 9 vectors x 9000 points: not kept (free disk)
    return s, t, out


def mc(a):
    s, t = a
    M = 200
    L = [f"vc c 0 {VCM}", f"vr r 0 {VCM - VRD / 2}", "vg g 0 1.62"]
    for i, l in enumerate(LS):
        for k in range(M):
            L += [f"v{i}_{k} c d{i}_{k} 0", mos(f"m{i}_{k}", f"d{i}_{k}", "g", "r", 0, N, W, l)]
    L += [".control", "op", "write o.raw all", ".endc"]
    d = ng(f"mc_{s}_{t}", L, s, t, seed=1)
    p = raw.read((d / "o.raw").read_bytes())[0]
    out = {}
    for i, l in enumerate(LS):
        x = np.array([np.array(p.vector(f"i(v{i}_{k})")).real.ravel()[0] for k in range(M)])
        out[str(l)] = {"mean_A": float(x.mean()), "sigma_rel": float(x.std(ddof=1) / x.mean()), "n": M, "distinct": int(len(set(x)))}
    return s, t, out


def cdac(a):
    """Full-swing settling of the MSB half of the CDAC (16 unit MIM caps of 1x1 um, 42.3 fF) through one NMOS to ground and one PMOS to VDD, each driven by a
    20 ps gate edge. Time from the gate's 50 % crossing to within VDD 2^-9 of the rail (1/2 LSB of 8 bits). One deck per VDD: the initial voltage is VDD."""
    s, t = a
    C, WN, WP, out = 16 * 2.64225e-15, 2, 4, {}
    for v in VDDS:
        L = ["vdd vdd 0 %g" % v, f"vgn gn 0 pulse(0 {v} 1n 20p 20p 30n 60n)", f"vgp gp 0 pulse({v} 0 1n 20p 20p 30n 60n)",
             mos("n", "dn", "gn", 0, 0, N, WN, 0.15), f"cn dn 0 {C} ic={v}", mos("p", "dp", "gp", "vdd", "vdd", P, WP, 0.15), f"cp dp 0 {C} ic=0",
             ".control", "tran 1p 25n 0 1p uic", "write o.raw v(dn) v(dp)", ".endc"]
        d = ng(f"cdac_{s}_{t}_{v}", L, s, t)
        p = raw.read((d / "o.raw").read_bytes())[0]
        g = lambda n: np.array(p.vector(n)).real
        tt, e, t0 = g("time"), v * 2 ** -9, 1.01e-9
        n = np.where((tt > t0) & (np.abs(g("v(dn)")) > e))[0]; q = np.where((tt > t0) & (np.abs(v - g("v(dp)")) > e))[0]
        assert tt[-1] > 24.9e-9 and n[-1] < len(tt) - 2 and q[-1] < len(tt) - 2, ("cdac not settled in window", s, t, v)
        assert abs(g("v(dn)")[0] - v) < 0.02 * v, ("initial condition not applied", s, t, v)
        out[f"{v:g}"] = {"t_n_s": float(tt[n[-1]] - t0), "t_p_s": float(tt[q[-1]] - t0)}
        (d / "o.raw").unlink()
    return s, t, out


def cap(a):
    """Terminal capacitance of one leg, W 0.42, every L: drain side with the other side at AC ground, both at V_cm, gate at VDD (on) or 0 (off). AC 1 MHz.
    Then the leg's own current settling: row step V_cm -> V_cm - V_rd (20 ps), column ideal: time to within 2^-9 of the final current."""
    s, t = a
    out = {}
    L = ["vg g 0 1.8", f"vr r 0 dc {VCM} pulse({VCM} {VCM - VRD} 1n 20p 20p 60n 120n)"]
    for i, l in enumerate(LS):
        L += [f"va{i} p{i} 0 dc {VCM} ac 1", mos(f"on{i}", f"p{i}", "g", "s", 0, N, W, l), f"vb{i} q{i} 0 dc {VCM} ac 1", mos(f"of{i}", f"q{i}", 0, "s", 0, N, W, l),
              f"vc{i} c{i} 0 {VCM}", mos(f"st{i}", f"c{i}", "g", "r", 0, N, W, l)]
    L += [f"vs s 0 {VCM}", ".control"]
    for v in VDDS:
        L += [f"alter vg {v}", "ac lin 1 1meg 1meg", f"write a{v}.raw " + " ".join(f"i(va{i}) i(vb{i})" for i in range(len(LS))),
              "tran 2p 40n 0 2p", f"write t{v}.raw " + " ".join(f"i(vc{i})" for i in range(len(LS)))]
    d = ng(f"cap_{s}_{t}", L + [".endc"], s, t)
    for v in VDDS:
        p = raw.read((d / f"a{v}.raw").read_bytes())[0]; q = raw.read((d / f"t{v}.raw").read_bytes())[0]
        tt = np.array(q.vector("time")).real
        o = {}
        for i, l in enumerate(LS):
            c = lambda n: float(-np.array(p.vector(n)).ravel()[0].imag / (2 * np.pi * 1e6))
            y = np.array(q.vector(f"i(vc{i})")).real; e = np.abs(y - y[-1]) > abs(y[-1]) * 2 ** -9
            k = np.where(e & (tt > 1.01e-9))[0]
            assert len(k) and k[-1] < len(tt) - 2, ("cell not settled", s, t, v, l)
            o[str(l)] = {"c_on_F": c(f"i(va{i})"), "c_off_F": c(f"i(vb{i})"), "t_settle_s": float(tt[k[-1]] - 1.01e-9)}
        out[f"{v:g}"] = o
        (d / f"t{v}.raw").unlink()
    return s, t, out


def string(a):
    """a07's premise: the delay of a 16-cell series string is affine in the number of R_H cells, wherever they are. Cell: always-on leg (W .42) in parallel with a
    switched leg 1.5 x as wide (R_H/R_L = 2.5), L 0.5. Every node precharged to 0.2 V, then the bottom switch (W 4) closes. Explicit sense capacitor added."""
    s, t, v = a
    pat = {"L16": [0] * 16, "H4top": [1] * 4 + [0] * 12, "H4bot": [0] * 12 + [1] * 4, "H4spread": [1, 0, 0, 0] * 4, "H8top": [1] * 8 + [0] * 8, "H8bot": [0] * 8 + [1] * 8,
           "H8alt": [1, 0] * 8, "H16": [1] * 16}
    out = {}
    for cs in (10e-15, 50e-15, 200e-15, 800e-15):
        L = [f"vg g 0 {v}", f"vb b 0 pulse(0 {v} 1n 20p 20p 900n 1800n)"]
        for n, h in pat.items():
            for k in range(16):
                top, bot = f"{n}_{k}", f"{n}_{k + 1}"
                L += [mos(f"h{n}{k}", top, "g", bot, 0, N, 0.42, 0.5), mos(f"l{n}{k}", top, "0" if h[k] else "g", bot, 0, N, 0.63, 0.5)]
            L += [mos(f"s{n}", f"{n}_16", "b", 0, 0, N, 4, 0.15), f"cs{n} {n}_0 0 {cs} ic=0.2"] + [f".ic v({n}_{k})=0.2" for k in range(17)]
        L += [".control", "tran 20p 400n 0 20p uic", "write o.raw " + " ".join(f"v({n}_0)" for n in pat), ".endc"]
        d = ng(f"string_{s}_{t}_{v}_{cs * 1e15:.0f}f", L, s, t)
        q = raw.read((d / "o.raw").read_bytes())[0]; tt = np.array(q.vector("time")).real
        r = {}
        for n in pat:
            y = np.array(q.vector(f"v({n.lower()}_0)")).real; i = np.where((tt > 1.01e-9) & (y < 0.1))[0]
            assert len(i), ("string did not cross", s, t, v, cs, n)
            i = i[0]; r[n] = float(np.interp(0.1, [y[i], y[i - 1]], [tt[i], tt[i - 1]]) - 1.01e-9)
        out[f"{cs * 1e15:.0f}"] = r
        (d / "o.raw").unlink()
    return s, t, out


if __name__ == "__main__":
    which = sys.argv[2:] or ["cell", "comp", "mc", "cdac", "cap", "string"]
    f = HERE / "sim_data.json"
    data = json.loads(f.read_text()) if f.exists() else {}
    jobs = {"cell": (cell, [(s, t) for s in SECT for t in TEMPS]), "comp": (comp, [(s, t) for s in SECT for t in TEMPS]),
            "mc": (mc, [(s, t) for s in ("tt_mm", "ss_mm", "ff_mm") for t in TEMPS]),
            "cdac": (cdac, [(s, t) for s in SECT for t in TEMPS]), "cap": (cap, [(s, t) for s in SECT for t in TEMPS]),
            "string": (string, [("tt", 27, 1.8), ("ss", -40, 1.62), ("fs", 125, 1.62)])}
    for w in which:
        w, _, only = w.partition(":")              # cell:tt:27 runs one point
        fn, pts = jobs[w]
        if only:
            s, t = only.split(":"); pts = [(s, int(t))]
        with ThreadPoolExecutor(3) as ex:          # at most three simulators
            res = list(ex.map(fn, pts))
        assert len(res) == len(pts)
        for s, t, o in res:
            data.setdefault(w, {}).setdefault(s, {})[str(t)] = o
        print(w, len(res), "points done", flush=True)
        if not only:
            f.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n")
        else:
            print(json.dumps(res[0][2])[:3000])
