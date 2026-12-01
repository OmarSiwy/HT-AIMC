"""Cycle of the transfer from the real-gate bench (results/cyc*.json): no ASSUMED gate count.
 T_E  evaluate source edge -> sample source edge, held value within 1/2 unit
 T_R  return source edge -> line within charge_pipe's reset tolerance (X_FS VDD 2^-9), best of the reset-on delays tried (0, 100, 200, 300 ps)
 d1, d2  smallest source-edge gaps with the held value within 1/4 unit each;  L_rst  latency of the reset gate chain (the reset-off edge may be launched that much before the line has settled)
 period = T_E + d2 + (T_R - L_rst) + d1 at each corner's own gaps ('own'), and with the gaps of the worst corner used at every corner ('fixed': one phase generator setting)
-> results/cycsum.json, results/cycsum.md"""
import json, math
from pathlib import Path
H = Path(__file__).resolve().parent
P = json.load(open(H / "params.json"))
def cross(xs, ys, tol):
    """First x after which |y| stays <= tol, log interpolation."""
    r = [max(abs(y), 1e-9) for y in ys]
    for j in range(len(xs)):
        if all(v <= tol for v in r[j:]):
            if j == 0:
                return float(xs[0])
            f = (math.log(r[j - 1]) - math.log(tol)) / (math.log(r[j - 1]) - math.log(r[j]))
            return xs[j - 1] + f * (xs[j] - xs[j - 1])
    return float("nan")
out, L = {}, ["| CDAC units | NAND fanout | corner | T_E | T_R (reset-on delay) | L_rst | d1 | d2 | period own | period fixed gaps | charge_pipe formula, same blocks |", "|" + "---|" * 11]
for ncd, sfx, ref in ((128, "", "base_sim"), (64, "_cs64", "s64")):
    C = json.load(open(H / f"results/cyc{sfx}.json"))
    for h in (10, 4):
        rows = {}
        for r in C["runs"]:
            if r["h"] != h:
                continue
            m, v = r["m"], float(r["corner"].split("/")[2])
            unit = P["sets"][ref]["corners"][r["corner"]]["split"]["detail"]["unit"]
            tolr = 0.25 * v / 2 ** 9
            te = cross([x * 1e3 for x in C["te"]], [m[f"c{j}"] - m[f"c{len(C['te']) - 1}"] for j in range(len(C["te"]))], 0.5 * unit)
            d1 = cross(C["d1"], [m[f"a{j}"] - m[f"a{len(C['d1']) - 1}"] for j in range(len(C["d1"]))], 0.25 * unit)
            d2 = cross(C["d2"], [m[f"b{j}"] - m[f"b{len(C['d2']) - 1}"] for j in range(len(C["d2"]))], 0.25 * unit)
            trs = {0: cross([x * 1e3 for x in C["tr"]], [m[f"d{j}"] for j in range(len(C["tr"]))], tolr)}
            for k, dr in enumerate(C["dr"]):
                trs[dr] = cross([x * 1e3 for x in C["tr"]], [m[f"e{k}_{j}"] for j in range(len(C["tr"]))], tolr)
            dr = min(trs, key=lambda k: trs[k] if trs[k] == trs[k] else 1e9)
            rows[r["corner"]] = dict(T_E=te, T_R=trs[dr], dr=dr, T_R_all=trs, L_rst=m["trg"] * 1e12, d1=d1, d2=d2, paths={k: m[k] * 1e12 for k in ("tdrv", "trg", "tsg", "tsd")})
        g1, g2 = max(x["d1"] for x in rows.values()), max(x["d2"] for x in rows.values())
        for c, x in rows.items():
            x["period_own"] = x["T_E"] + x["d2"] + x["T_R"] - x["L_rst"] + x["d1"]
            x["period_fixed"] = x["T_E"] + g2 + x["T_R"] - x["L_rst"] + g1
            x["cp_formula"] = P["sets"][ref]["corners"][c]["split"]["detail"]["t_hop"] * 1e12
            L.append("| %d | %d | %s | %.0f | %.0f (%d) | %.0f | %.0f | %.0f | %.0f | %.0f | %.0f |" % (ncd, h, c, x["T_E"], x["T_R"], x["dr"], x["L_rst"], x["d1"], x["d2"], x["period_own"], x["period_fixed"], x["cp_formula"]))
        out[f"cs{ncd}_h{h}"] = rows
json.dump(out, open(H / "results/cycsum.json", "w"), indent=1)
(H / "results/cycsum.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
