"""Row DAC + level bus of c01 at transistor level: 3-bit (c01 as derived: 8 lvt switches of 8 um on the row wire) against one-pass 5-bit variants, same deck.
One row (or n rows lumped) = DAC switches -> row wire (met2, 4 cells x 8 um, card R and C) -> 4 cells x 3 cell switches (lvt 1.68 um, gate VDD) -> 1, 2, 4 MIM units -> line (held at 0.9 VDD).
Variants: c01 (8 flat), f5/W (31 flat switches of W um), f5t/W (31 flat, level k has width max(3, W x Ron(level k)/Ron(top)) with the card's lvt Ron at ss/125/1.62: equal time constant per level), t5/W1/W2 (tree: 31 leaves of W1 in 4 groups, 4 group switches of W2).  Off switches enter as their junction (card c_drain_fixed_w).
Bus: 'stiff' (ideal source) or an lvt NMOS source follower of width wb with an ideal sink ib and a frozen gate (ideal slow servo sets the level at DC), bus wire 0.1 pF (ASSUMED) + off-leaf junctions of the other rows.
  rowdac.py r1   stiff bus, all variants, top level           -> results/r1.json
  rowdac.py r2 VARIANT   follower bus: levels x rows-on-level x buffer current -> results/r2.json
Measured on the plate of the 4-unit capacitor (slowest): error (level - v)/level at times after the select edge; settle = last time |error| > tol."""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from sim import *
CS = json.load(open(AIMC / "study/charge_static/params.json"))["views"]["c01_tall_seg"]
CJ = CARD["switch"]["nfet_01v8_lvt"]["caps"]["0"]["c_drain_fixed_w"]
CU = CARD["passives"]["mim"]["cap_mim_m3_1"]["1x1"]["C_F"]
PITCH = CS["area_um2"]["cell_geometry"]["col_pitch_um"]
CWIRE = 4 * PITCH * CARD["wires"]["met2"]["magic_dense"]["c_total_aF_per_um"] * 1e-18      # row wire over 4 cells
RWIRE = 4 * PITCH * CARD["wires"]["met2"]["r_per_um"] / 2                                   # lumped half of the distributed wire
WC = CS["widths"]["w_cell"]
CORN = [("tt", 27, 1.8), ("ss", -40, 1.62), ("ss", 125, 1.62), ("fs", 125, 1.62), ("sf", 125, 1.62)]
J_BUF = CS["inclusive_area"]["ref_buffer"]["detail"]["row level bus"]["i_A"] / CS["inclusive_area"]["ref_buffer"]["detail"]["row level bus"]["w_um"]   # A/um of charge_static's buffer (gm/Id 8)

_RS = CARD["switch"]["nfet_01v8_lvt"]
RON = lambda f: float(np.interp(f, _RS["vsig_frac"], _RS["ron_w"]["ss"]["125"]["1.62"]))
def taper(wtop):
    return [max(3.0, wtop * RON(0.4 * k / 31) / RON(0.4)) for k in range(1, 32)]

def inst(tag, var, lev, n, v, ib=0.0):
    """n rows lumped on one level. Returns (lines, plate node)."""
    k = var.split("/")
    L = [f"vl{tag} lv{tag} 0 {lev}"]
    bus = f"lv{tag}"
    w1 = 8.0 if k[0] == "c01" else float(k[1])
    wsum = None
    if k[0] == "f5t":
        ws = taper(w1); kk = min(31, max(1, round(lev / v / 0.4 * 31))); w1 = ws[kk - 1]; wsum = sum(ws) - w1
    if ib:
        bus = f"bus{tag}"
        L += [mos(f"f{tag}", "vdd", f"g{tag}", bus, "0", NL, ib / J_BUF), f"ib{tag} {bus} 0 {ib}", f"e{tag} h{tag} 0 lv{tag} {bus} 1e4", f"rg{tag} h{tag} g{tag} 1e6", f"cg{tag} g{tag} 0 1e-6",
              f"cb{tag} {bus} 0 {0.1e-12 + (64 - n) * w1 * CJ}"]
    if k[0] in ("c01", "f5", "f5t"):
        nsw = 8 if k[0] == "c01" else 31
        L += [mos(f"s{tag}", bus, "sel", f"w{tag}", "0", NL, w1 * n), f"cw{tag} w{tag} 0 {n * (CWIRE / 2 + ((nsw - 1) * w1 if wsum is None else wsum) * CJ + 8.0 * CJ)}"]
    else:
        w2 = float(k[2])
        L += [mos(f"s{tag}", bus, "sel", f"gn{tag}", "0", NL, w1 * n), f"cgn{tag} gn{tag} 0 {n * 7 * w1 * CJ}", mos(f"t{tag}", f"gn{tag}", "sel", f"w{tag}", "0", NL, w2 * n),
              f"cw{tag} w{tag} 0 {n * (CWIRE / 2 + 3 * w2 * CJ + 8.0 * CJ)}", f".ic v(gn{tag})=0"]
    L += [f"rw{tag} w{tag} x{tag} {RWIRE / n}", f"cx{tag} x{tag} 0 {n * CWIRE / 2}", f".ic v(w{tag})=0 v(x{tag})=0"]
    for b in (1, 2, 4):
        L += [mos(f"c{b}{tag}", f"x{tag}", "vdd", f"p{b}{tag}", "0", NL, 4 * WC * n), f"cu{b}{tag} p{b}{tag} line {4 * n * b * CU}", f".ic v(p{b}{tag})=0"]
    return L, f"p4{tag}"

def one(job):
    name, c, insts = job
    p, T, v = c
    b = [f"vdd vdd 0 {v}", f".temp {T}", f"vline line 0 {0.9 * v}", f"vsel sel 0 pulse(0 {v} 1n 20p 20p 20n 40n)"]
    nodes, meta = [], []
    for i, (var, frac, n, ib) in enumerate(insts):
        l, node = inst(f"q{i}", var, frac * v, n, v, ib)
        b += l; nodes.append(node); meta.append(dict(var=var, level_V=frac * v, frac=frac, n=n, ib=ib))
    out, d = run(name, p, "\n".join(b + [".control", "option reltol=1e-5 vntol=1e-8", "tran 1p 4.2n 0 2p", "wrdata out.txt " + " ".join(f"v({x})" for x in nodes), ".endc", ".end"]))
    a = np.loadtxt(d / "out.txt")
    t = a[:, 0] - 1.01e-9
    res = []
    for i, m in enumerate(meta):
        y = a[:, 2 * i + 1]; lev = m["level_V"]; e = (lev - y) / lev
        def settle(tol):
            bad = np.where((t > 0) & (np.abs(lev - y) > tol))[0]
            return None if len(bad) == 0 or bad[-1] >= len(t) - 2 else float(t[bad[-1]])
        tq = CS["corners"][ckey(c)]["params"]
        at = lambda x: float(np.interp(x, t, e))
        res.append(dict(corner=ckey(c), **m, settle_2m9_s=settle(lev * 2 ** -9), settle_abs_s=settle(0.4 * v * 2 ** -9), settle_qlsb5_s=settle(0.4 * v / 31 / 4), err_at_ps={str(x): at(x * 1e-12) for x in (100, 150, 200, 250, 300, 400, 500, 600, 800, 1000, 1500, 2000, 3000)},
                        err_at_t_dac=at(tq["t_dac"]), err_at_t_sh=at(tq["t_sh"]), final_err=float(e[-1])))
    (d / "out.txt").unlink()
    return res

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "r1":
        V = ["c01", "f5/8", "f5/16", "t5/8/8", "t5/8/16", "t5/16/16", "t5/4/8", "f5t/8", "f5t/10", "f5t/12", "f5t/16"]
        jobs = [(f"r1_{ckey(c).replace('/', '_')}", c, [(x, 0.4, 1, 0.0) for x in V] + [("c01", 0.2, 1, 0.0), ("t5/8/8", 0.2, 1, 0.0), ("t5/8/8", 0.4 / 31, 1, 0.0)]
                 + [(x, f, 1, 0.0) for x in ("f5t/10", "f5t/12") for f in (0.4 * 24 / 31, 0.4 * 16 / 31, 0.4 * 8 / 31, 0.4 * 2 / 31)] + [("c01", 0.4 * 1 / 7, 1, 0.0), ("c01", 0.4 * 4 / 7, 1, 0.0)]) for c in CORN]
    else:
        var = sys.argv[2]; ibs = [float(x) for x in sys.argv[3].split(",")]; tagx = sys.argv[4] if len(sys.argv) > 4 else ""
        jobs = [(f"r2{tagx}_{ckey(c).replace('/', '_')}", c, [(var, fr, n, ib) for fr in (0.4, 0.2, 0.4 * 4 / 31) for n in (1, 4, 16, 64) for ib in ibs]) for c in CORN]
    with ThreadPoolExecutor(3) as ex:
        res = [r for rr in ex.map(one, jobs) for r in rr]
    f = HERE / "results" / (f"{mode}.json" if mode == "r1" else f"r2_{sys.argv[2].replace('/', '_')}{sys.argv[4] if len(sys.argv) > 4 else ''}.json")
    f.parent.mkdir(exist_ok=True)
    json.dump(res, open(f, "w"), indent=1)
    for r in res:
        ps = lambda x: "none" if x is None else f"{x * 1e12:.0f}"
        print(f"{r['corner']:12s} {r['var']:9s} lev {r['frac']:.3f} n {r['n']:2d} ib {r['ib'] * 1e3:5.2f} mA: settle 2^-9 {ps(r['settle_2m9_s'])} ps, abs {ps(r['settle_abs_s'])} ps, 1/4 LSB5 {ps(r['settle_qlsb5_s'])} ps, err at t_dac {r['err_at_t_dac'] * 100:.3f} %, at t_sh {r['err_at_t_sh'] * 100:.3f} %, final {r['final_err'] * 100:.4f} %")
