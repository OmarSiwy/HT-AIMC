"""c01 A row-level bus: does a buffer with charge_static's current (15 mA per tile, derive.py ref_buffer: gm = 9 ln2 C / t at gm/Id 8, W 332 um) settle the row wires to 1/2 LSB (2^-9 of the level)
within t_dac, or within t_dac + t_sh? One short deck per corner. The buffer here is the simplest circuit with that gm: an lvt NMOS source follower of that width with an ideal 15 mA sink and an ideal gate
bias (a slow ideal servo sets the level at DC and is frozen during the step) - derive.py names no topology beyond "OTA pair, tail, load", and an NMOS-input pair cannot work at these levels (0.08 to 0.65 V).
Load: every row of the tile takes the SAME level (the worst case the 15 mA were sized for): 64 row DAC switches (lvt, 8 um each, gate VDD) to 64 x c_rw = 7.69 pF discharged row wires; top level 0.4 VDD.
Second case: a quarter of the rows. ASSUMED: bus wiring 0.1 pF + the junctions of all 64 switches. -> results/c01/ref.json"""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from sim import *
CS = json.load(open(SCR / "cs_copy/params.json"))["views"]["c01_tall_seg"]
RB = CS["inclusive_area"]["ref_buffer"]["detail"]["row level bus"]
W_BUF, I_BUF, C_LOAD = RB["w_um"], RB["i_A"], RB["load_F"]
W_SW = 64 * CS["widths"]["w_dac"]
CJ = CARD["switch"]["nfet_01v8_lvt"]["caps"]["0"]["c_drain_fixed_w"]
TS = [0.05 * k for k in range(1, 81)]                                  # ns after the switch edge
CORN = [("tt", 27, 1.8), ("ss", -40, 1.62), ("ss", 125, 1.62)]

def one(c):
    p, T, v = c
    lev = 0.4 * v
    q = CS["corners"][ckey(c)]["params"]
    b = [f"vdd vdd 0 {v}", f".temp {T}", f"vlev lev 0 {lev}", f"vsw sw 0 pulse(0 {v} 1n 20p 20p 20n 40n)"]
    m = []
    for tag, frac in (("a", 1.0), ("q", 0.25)):
        b += [mos(f"f{tag}", "vdd", f"g{tag}", f"bus{tag}", "0", NL, W_BUF), f"ib{tag} bus{tag} 0 {I_BUF}", f"e{tag} h{tag} 0 lev bus{tag} 1e4", f"rg{tag} h{tag} g{tag} 1e6", f"cg{tag} g{tag} 0 1e-6",
              f"cb{tag} bus{tag} 0 {0.1e-12 + (1 - frac) * W_SW * CJ}", mos(f"s{tag}", f"bus{tag}", "sw", f"ld{tag}", "0", NL, W_SW * frac), f"cl{tag} ld{tag} 0 {C_LOAD * frac}", f".ic v(ld{tag})=0"]
        m += [f"meas tran {tag}_{k} find v(ld{tag}) at={1.01 + t}n" for k, t in enumerate(TS)] + [f"meas tran {tag}_bus0 find v(bus{tag}) at=0.9n", f"meas tran {tag}_dip min v(bus{tag}) from=1n to=3n"]
    out, d = run(f"c01ref_{p}_{T}_{v}", p, "\n".join(b + [".control", "option reltol=1e-6", "tran 2p 5.2n 0 5p", *m, ".endc", ".end"]))
    r = meas(out)
    res = dict(corner=ckey(c), level_V=lev, t_dac=q["t_dac"], t_sh=q["t_sh"], w_buf_um=W_BUF, i_buf_A=I_BUF, load_F=C_LOAD)
    for tag in ("a", "q"):
        err = [abs(r[f"{tag}_{k}"] - r[f"{tag}_{len(TS) - 1}"]) for k in range(len(TS))]
        tol = lev / 2 ** 9
        ts = next((TS[k] for k in range(len(TS)) if all(e <= tol for e in err[k:])), None)
        res[tag] = dict(settle_ns=ts, bus_before_V=r[f"{tag}_bus0"], bus_dip_V=r[f"{tag}_dip"], final_V=r[f"{tag}_{len(TS) - 1}"], err_at_t_dac_V=err[min(len(TS) - 1, max(0, round(q["t_dac"] * 1e9 / 0.05) - 1))],
                        err_at_t_dac_t_sh_V=err[min(len(TS) - 1, max(0, round((q["t_dac"] + q["t_sh"]) * 1e9 / 0.05) - 1))], tol_V=tol)
    return res

if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(one, CORN))
    json.dump(res, open(HERE / "results/c01/ref.json", "w"), indent=1)
    for r in res:
        print(r["corner"], f"level {r['level_V']:.3f} V, t_dac {r['t_dac'] * 1e12:.0f} ps, t_dac + t_sh {(r['t_dac'] + r['t_sh']) * 1e12:.0f} ps, 1/2 LSB {r['a']['tol_V'] * 1e3:.2f} mV |",
              " | ".join(f"{n}: settles in {x['settle_ns']} ns, bus dips to {x['bus_dip_V']:.3f} V, error at t_dac {x['err_at_t_dac_V'] * 1e3:.2f} mV, at t_dac + t_sh {x['err_at_t_dac_t_sh_V'] * 1e3:.3f} mV" for n, x in (("all rows", r["a"]), ("quarter", r["q"]))))
