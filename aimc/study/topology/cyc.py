"""Cycle bench with real gates on every control edge of the transfer (present topology h0), to replace the ASSUMED gate counts of the cycle (2 FO4 per gap, 2 FO4 row path).
One line at level 0.25 as in hop.py, but: the cell driver gate is driven by a NAND2 (the cell's own gate) behind one fanout-4 inverter; the reset device and the sampling switch by
two-stage fanout-4 inverter chains; the dummy by one more inverter from the switch gate (its real skew). Logic devices as card.logic.lvt (nfet_01v8_lvt 0.42 / pfet_01v8 0.84 per unit).
Source edges (30 ps) stand for what the tile's phase generator delivers; every delay after them is simulated.
 A  gap 1: evaluate edge d1 after the reset-off edge; error of the held value against d1 = 400 ps
 B  gap 2: return and reset-on edges d2 after the sample edge; error of the held value against d2 = 400 ps
 C  evaluate time: held value against the time from the evaluate edge to the sample edge
 D  reset time: line residual against time after the return / reset-on edges (launched together)
 E  the same with the reset-on edge DR later than the return edge (the return path is slower than the reset chain; reset-on first empties the line and then has to refill it)
NAND fanout h = 10 is the present cell (nand2_1-like gate on the 16 um driver of the largest group, geom.DES); h = 4 would need a larger gate in the cell.
usage: [HOP_CDAC=64] cyc.py -> results/cyc[_cs64].json"""
import json, sys
from concurrent.futures import ThreadPoolExecutor
import hop as H
from sim import *
G, D = H.G, H.D
X = G.X_FS
WU = (CARD["logic"]["lvt"]["wn_um"], CARD["logic"]["lvt"]["wp_um"])
D1 = (-150, -100, -50, 0, 50, 100, 200, 400)
D2 = (-50, 0, 25, 50, 75, 100, 200, 400)
TE = (0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.7, 0.8, 1.0, 1.3, 2.0)
TRR = (0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5, 0.6, 0.8, 1.0)
DR = (100, 200, 300)

def inv(n, a, y, wtot):
    f = max(1.0, wtot / sum(WU))                                           # never below the unit inverter (kit minimum width)
    return [mos(f"in{n}", y, a, "0", "0", NL, WU[0] * f), mos(f"ip{n}", y, a, "vdd", "vdd", P, WU[1] * f)]

def chain(n, a, y, cload_w):
    """Two inverters, fanout 4 each, ending on a gate of cload_w um."""
    return inv(n + "a", a, f"m{n}", cload_w / 16) + inv(n + "b", f"m{n}", y, cload_w / 4)

def inst(t, v, h, wsw, ev, rst, smp):
    """ev, rst, smp: pwl strings of the three source edges."""
    s = H.scale(X)
    wdrv = (D["wn"] + D["wp"]) * s
    w = wdrv / 2 / h                                                       # NAND2 device width: 2 series nfets and 2 parallel pfets of w each, input capacitance = driver gate / h
    b = [f"vev{t} ev{t} 0 pwl({ev})", f"vrs{t} rs{t} 0 pwl({rst})", f"vsm{t} sm{t} 0 pwl({smp})"]
    b += inv(f"e{t}", f"ev{t}", f"evb{t}", 2 * w / 4) + inv(f"f{t}", f"evb{t}", f"evd{t}", 2 * w)       # two inverters so the NAND sees a real edge; the second drives it at fanout 1 (the row line buffer)
    b += [mos(f"na{t}", f"ng{t}", f"evd{t}", f"nx{t}", "0", NL, w), mos(f"nb{t}", f"nx{t}", "vdd", "0", "0", NL, w), mos(f"pa{t}", f"ng{t}", f"evd{t}", "vdd", "vdd", P, w), mos(f"pb{t}", f"ng{t}", "vdd", "vdd", "vdd", P, w)]
    b += chain(f"r{t}", f"rs{t}", f"rg{t}", D["w_rst"]) + chain(f"s{t}", f"sm{t}", f"sg{t}", wsw) + inv(f"d{t}", f"sg{t}", f"sd{t}", wsw / 2 / 4)
    bb, ic = H.line(t, v, X, 0, wsw, 0.0, 0.0, edge=f"ng{t}", sw=f"sg{t}", dm=f"sd{t}", rst_gate=f"rg{t}")
    return b + bb, ic

def deck(c, wsw, h):
    p, T, v = c
    b, ic, m = [f"vdd vdd 0 {v}", f".temp {T}"], {}, []
    e = 0.03
    def add(t, d1, te, d2, dr=0.0):
        """times in ns: reset-off source edge at 1.0; evaluate at 1.0 + d1; sample at 1.0 + d1 + te; return at sample + d2; reset-on dr after the return."""
        t1 = 1.0; t_e = t1 + d1; t_s = t_e + te; t_r = t_s + d2
        ev = f"0 0 {t_e}n 0 {t_e + e}n {v} {t_r}n {v} {t_r + e}n 0"
        rst = f"0 {v} {t1}n {v} {t1 + e}n 0 {t_r + dr}n 0 {t_r + dr + e}n {v}"
        smp = f"0 {v} {t_s}n {v} {t_s + e}n 0"
        bb, i = inst(t, v, h, wsw, ev, rst, smp); b.extend(bb); ic.update(i)
        return t_e, t_s, t_r
    for j, d in enumerate(D1):
        _, ts, tr = add(f"a{j}", d / 1000, 2.0, 0.4); m.append(f"meas tran a{j} find v(hsa{j}) at={tr + 1.5}n")
    for j, d in enumerate(D2):
        _, ts, tr = add(f"b{j}", 0.4, 2.0, d / 1000); m.append(f"meas tran b{j} find v(hsb{j}) at={tr + 1.5}n")
    for j, te in enumerate(TE):
        _, ts, tr = add(f"c{j}", 0.4, te, 0.4); m.append(f"meas tran c{j} find v(hsc{j}) at={tr + 1.5}n")
    te0, ts, tr = add("d", 0.4, 2.0, 0.4)
    m += [f"meas tran d{j} find v(hld) at={tr + 0.015 + x}n" for j, x in enumerate(TRR)] + [f"meas tran dpre find v(hld) at={ts - 0.01}n", f"meas tran dev find v(hld) at={te0 + 0.015}n"]
    for k, dr in enumerate(DR):
        _, _, tr = add(f"g{k}", 0.4, 2.0, 0.4, dr / 1000)
        m += [f"meas tran e{k}_{j} find v(hlg{k}) at={tr + 0.015 + x}n" for j, x in enumerate(TRR)]
    # delays of the three paths, for the record: source edge -> driver output 50 %, reset gate 50 %, switch gate 50 %
    m += [f"meas tran tdrv trig v(evd) val={v / 2} rise=1 targ v(bud) val={v / 2} rise=1", f"meas tran trg trig v(rsd) val={v / 2} fall=1 targ v(rgd) val={v / 2} fall=1",
          f"meas tran tsg trig v(smd) val={v / 2} fall=1 targ v(sgd) val={v / 2} fall=1", f"meas tran tsd trig v(smd) val={v / 2} fall=1 targ v(sdd) val={v / 2} rise=1"]
    ics = [f".ic v({k})={x}" for k, x in ic.items()]
    return "\n".join(b + ics + [".control", "option reltol=1e-5", "tran 2p 6.5n 0 4p", *m, ".endc", ".end"])

def one(job):
    c, wsw, h = job
    out, d = run(f"cyc{H.SFX}_{c[0]}_{c[1]}_{c[2]}_w{wsw}_h{h}", c[0], deck(c, wsw, h))
    return dict(corner=ckey(c), wsw=wsw, h=h, m=meas(out), deck_sha=sha(d / "deck.sp"))

if __name__ == "__main__":
    jobs = [(c, w, h) for c in CORNERS for w in (12,) for h in (10, 4)]
    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(one, jobs))
    json.dump(dict(d1=D1, d2=D2, te=TE, tr=TRR, dr=DR, ncd=H.NCD, runs=res), open(HERE / f"results/cyc{H.SFX}.json", "w"), indent=0)
    for r in res:
        m = r["m"]
        print(r["corner"], "h", r["h"], "A mV", [round((m[f"a{j}"] - m["a7"]) * 1e3, 2) for j in range(8)], "B mV", [round((m[f"b{j}"] - m["b7"]) * 1e3, 2) for j in range(8)],
              "C mV", [round((m[f"c{j}"] - m["c12"]) * 1e3, 2) for j in range(13)], "D mV", [round(m[f"d{j}"] * 1e3, 2) for j in range(11)], "E mV", [[round(m[f"e{k}_{j}"] * 1e3, 2) for j in range(11)] for k in range(3)], "paths ps", {k: round(m[k] * 1e12) for k in ("tdrv", "trg", "tsg", "tsd") if k in m}, flush=True)
