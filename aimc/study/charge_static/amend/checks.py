"""Two corrections to the report, computed: t_bit at the smallest YLSB in use, and the MIM cell with room for the met3 island of each top plate. nix develop -c python3 checks.py"""
import json, math, sys
from pathlib import Path
H = Path(__file__).resolve().parent
sys.argv = sys.argv[:1]; sys.path.insert(0, str(H.parent))
import derive as D
d = json.loads((H / "amend.json").read_text())
D.EXTRAP_OK = True
for n, x in d.items():
    for c in ("ss/-40/1.62", "tt/27/1.8"):
        cc, T, v = c.split("/")
        P = json.loads((H.parent / "params.json").read_text())
        V = P["views_B" if n.endswith("_B") else "views"].get(x["view"])
        if "nr128" in n:
            continue
        i = V["corners"][c]["info"]
        lo = max(x["ylsb_range"][0], 1e-9)
        dv = i["dv_resolve_V"] * (1.0 if n == "a05" else lo / D.YLSB_TYP[x["view"]])
        q = sorted((float(k), t) for k, t in D.CMP["data"][f"{x['cmp']}_{cc}_{T}_{v}"]["t_s"].items())
        (d0, t0), (d1, t1) = q[:2]
        s = (t1 - t0) / math.log(d1 / d0)                                     # late slope, s per e-fold
        td = t0 + s * math.log(dv / d0) if dv < d0 else D.t_decision(x["cmp"], cc, int(T), float(v), dv)
        tb = i["t_bit_s"] + td - i["t_decision_s"]
        dacsh = i["t_iss_s"] if n == "a05" else None
        p = V["corners"][c]["params"]
        t = 4 * (p["t_cmp"] + p["t_sh"] + 8 * tb) if n == "a05" else max(p["t_cmp"] + p["t_sh"], 8 * tb) if n == "n07" else max(p["t_dac"] + p["t_sh"], 8 * tb / V["n_il"])
        print(f"{n} {c}: YLSB min {lo:.2f}, dv {dv*1e9:.2f} nV{' (EXTRAPOLATED below 4 nV)' if dv < 4e-9 else ''}, t_bit {i['t_bit_s']*1e12:.0f} -> {tb*1e12:.0f} ps, t_iss {i['t_iss_s']*1e9:.2f} -> {t*1e9:.2f} ns ({100*(t/i['t_iss_s']-1):+.0f} %)")
u = D.R["mim"]["cap_mim_m3_1"]
w, s, e, m3 = u["min_width"]["value"], u["min_space"]["value"], u["bottom_plate_surround"]["value"], D.card["wires"]["met3"]["wmin_um"]["value"]
for a, b in ((1, 7), (2, 4), (3, 3), (4, 2)):
    p0 = a * w + (a - 1) * s + 2 * e
    print(f"MIM {a}x{b}: cell without islands {(p0 + D.MIM_GAP_UM) * b * (w + s):.1f} um2, with one met3 island column between plates {(p0 + 2 * D.MIM_GAP_UM + m3) * b * (w + s):.1f} um2 (column pitch {p0 + 2 * D.MIM_GAP_UM + m3:.2f} um)")
P = json.loads((H.parent / "params.json").read_text())
for k in ("views", "views_B"):
    for v, V in P[k].items():
        if v.startswith("c0"): print(k, v, "cell used", round(V["area_um2"]["cell_geometry"]["cell_um2"], 1), "dummy column um2/row", round(V["area_um2"]["cell_geometry"]["fringe_um2"], 1))
