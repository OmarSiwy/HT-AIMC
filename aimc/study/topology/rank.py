"""Weak spots of n01 ranked by what A (TOPS at 256 x 256) and B (TOPS in 100 mm2, inclusive area) would gain if each were halved. Arithmetic only, on base_sim of params.json
(the present topology measured by this directory's benches; 'split', 4 passes) and on charge_pipe's inclusive area items. -> results/rank.md, results/rank.json
t_iss = max(t_hop, t_ch / n_il), t_hop = t_rst + nov + row + t_sh + nov; a faster converter is spent on fewer interleaved converters (smallest n_il with t_ch / n_il <= t_hop)."""
import json, math
from pathlib import Path
H = Path(__file__).resolve().parent
P = json.load(open(H / "params.json"))
S = P["sets"]["base_sim"]
IT, M0 = S["area"]["split"]["items"], S["area"]["split"]["M"]
key = lambda p: next(k for k in IT if k.startswith(p))
A_ADC, A_REG, A_SW, A_CELL, A_REC, A_ROW = IT[key("4a")], IT[key("4b")], IT[key("4c")], IT[key("2 ")], IT[key("6 ")], IT[key("3 ")]

def area(n_il=8, f=None):
    """Inclusive area with some items scaled (f: item prefix -> factor) and the converter items following n_il."""
    it = dict(IT); f = f or {}
    for p in ("4a", "4b"):
        it[key(p)] *= n_il / 8
    for p, x in f.items():
        it[key(p)] *= x
    sub = sum(v for k, v in it.items() if not k.startswith(("7", "8", "1 ")))
    return sub * 1.035

def point(c, passes=4, tf=None, af=None, tch=1.0, n_fixed=None):
    d = dict(S["corners"][c]["split"]["detail"]); tf = tf or {}
    comp = {k: d[k] * tf.get(k, 1.0) for k in ("t_rst", "nov", "row", "t_sh")}
    t_hop = comp["t_rst"] + 2 * comp["nov"] + comp["row"] + comp["t_sh"]
    t_ch = (d["t_ch"] - (d["t_sh"] - comp["t_sh"]) - 3 * (d["nov"] - comp["nov"]) - (d["row"] - comp["row"])) * tch
    return t_hop, t_ch

def design(passes=4, tf=None, af=None, tch=1.0):
    """One tile for the four corners: n_il by the rule, then A and B at each corner."""
    R = {c: point(c, tf=tf, tch=tch) for c in S["corners"]}
    n = min(8, max(math.ceil(tc / th - 1e-9) for th, tc in R.values()))
    ar = area(n, af)
    out = {}
    for c, (th, tc) in R.items():
        t = max(th, tc / n)
        a = 131.072 / (passes * t * 1e9)
        out[c] = (a, a / (ar * 1024e-6) * 100, t)
    return out, n, ar

base, n0, a0 = design()
rows = [("passes (4 -> 2)", dict(passes=2)), ("non-overlap gaps (2 x 2 FO4, ASSUMED)", dict(tf=dict(nov=0.5))), ("settling of line and sampling capacitor", dict(tf=dict(t_sh=0.5))),
        ("reset with driver return", dict(tf=dict(t_rst=0.5))), ("row path (2 FO4, ASSUMED)", dict(tf=dict(row=0.5))), ("whole transfer cycle", dict(tf=dict(nov=0.5, t_sh=0.5, t_rst=0.5, row=0.5))),
        ("conversion time (-> fewer converters)", dict(tch=0.5)), ("converter area (CDAC or logic, per converter)", dict(af={"4a": 0.5})), ("converter registers and clocks", dict(af={"4b": 0.5})),
        ("cell area", dict(af={"2 ": 0.5})), ("recombination and block adders", dict(af={"6 ": 0.5})), ("row registers and drivers", dict(af={"3 ": 0.5})), ("reset and sampling switches", dict(af={"4c": 0.5})),
        ("converter noise and offset (no direct gain: margin only; they block 4 -> 2)", dict())]
res, L = [], ["| weak spot, halved | n_il | A tt | A ss/125 | B tt | B ss/125 | B ss/-40 |", "|---|---|---|---|---|---|---|"]
for name, kw in rows:
    d, n, ar = design(**kw)
    g = {c: (d[c][0] / base[c][0], d[c][1] / base[c][1]) for c in d}
    res.append(dict(spot=name, n_il=n, area_um2=ar, gain={c: dict(A=g[c][0], B=g[c][1]) for c in g}))
    L.append("| %s | %d | x%.2f | x%.2f | x%.2f | x%.2f | x%.2f |" % (name, n, g["tt/27/1.8"][0], g["ss/125/1.62"][0], g["tt/27/1.8"][1], g["ss/125/1.62"][1], g["ss/-40/1.62"][1]))
res.sort(key=lambda r: -(r["gain"]["ss/125/1.62"]["B"]))
tot = a0
shares = {k[:48]: round(100 * v / tot, 1) for k, v in IT.items() if v}
cyc = {c: {k: round(S["corners"][c]["split"]["detail"][k] * 1e12) for k in ("t_rst", "nov", "row", "t_sh", "t_hop", "t_ch")} for c in S["corners"]}
txt = "\n".join(L) + f"\n\nbase: n_il {n0}, inclusive area {a0:.0f} um2 per tile (M {M0}); A / B at tt, ss/-40, ss/125, fs/125: " + ", ".join("%.1f / %.1f" % base[c][:2] for c in base) + \
      "\narea shares, %: " + json.dumps(shares) + "\ncycle, ps: " + json.dumps(cyc) + "\n"
(H / "results/rank.md").write_text(txt)
json.dump(dict(rows=res, base={c: dict(A=base[c][0], B=base[c][1], t_iss=base[c][2]) for c in base}, area_um2=a0, n_il=n0, shares=shares, cycle_ps=cyc), open(H / "results/rank.json", "w"), indent=1)
print(txt)
