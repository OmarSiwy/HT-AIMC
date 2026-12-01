"""Architecture-level answer (scope change 2026-12-01 14:00: no circuit topology; the kit will be ASAP7, 0.7 V). -> results/arch.json, results/arch.md
An architecture here is (seg, H): H lines of seg rows each, summed at the input of ONE converter; block B = seg x H rows per conversion (c01: seg = B = 64, H = 1 against a dummy line).

1. Kit-free requirement, from floor.py (wfloor.py n=..., line kT/C off): n_max(B) = the largest white noise of one conversion, in product units, that keeps both accuracy rows
   (worst layer >= 26.1 dB, mean D <= 0.04). Screens of 96 sequences x 2 draws (sweep.sh), interpolated: dB against log n, D against n. Product units do not know the kit.
   Same screens: sensitivity to a gain error per line, an offset per conversion, the capacitor voltage coefficient, the unit mismatch.
2. Kit-dependent supply of noise, as expressions (every input is a named key of the kit dict):
     C_line(seg) = seg (7 C_u + C_w) + C_fix(seg)            C_w: wire and plate parasitic per row; C_fix: sampled node C_h + switch junctions on the line
     v_unit      = V_top C_u / (7 C_line)                    V_top: highest row level (|x| = 7); volts on a line per product unit
     s_line      = sqrt(k T / C_line)                        reset noise of one line
     s_smp       = sqrt(k T (C_line - C_h) / (C_h C_line))   what the opening sampler leaves on one converter node of C_h
     n           = sqrt((k_c sigma_cmp)^2 + N_node s_smp^2 + N_line s_line^2) / v_unit        k_c: sqrt 2 for two comparator cores, N_node: sampled nodes, N_line: lines in the difference
     S_line      = 128 y_max(B) v_unit / sqrt(H)             line excursion at the largest range; y_max(B) = y_max(64) sqrt(B / 64)   (ASSUMED square-root scaling; y_max(64) = 8, largest power-of-two range in use)
     converters  = (K / B) N n_il,   n_il = ceil(nbit t_bit / (t_dac + t_sh)),   t_iss = max(t_dac + t_sh, nbit t_bit / n_il),   A = 2 K N / (passes t_iss),   B_value = A / area
     accept if n <= n_max(B) and S_line fits the headroom.
3. The same expressions turned round for a kit whose capacitors must stay in a flat window W (MOS capacitors, ASK items 29 and 30): V_top + 2 S_line <= W gives
     V_top = W / (1 + 2 x 128 y_max(B) eta / (49 seg sqrt(H))),   v_unit = V_top eta / (49 seg),   eta = 7 C_u seg / C_line
     sigma_allowed = n_max(B) v_unit;  capacitors from kT/C: C_h >= k T (N_node (1 - r) + N_line r) / (phi sigma_allowed^2),  C_line = C_h / r;  comparator left with sqrt(1 - phi) sigma_allowed / k_c
   Inputs that are cited: W (ASK 30), density 45 fF/um2 (ASK 29), V_DD 0.7 V (brief). ASSUMED and named: eta 0.9, r = C_h / C_line 0.1, phi 0.5 (share of the noise power given to kT/C), n_il 8, T 398 K.
   The output is a REQUIREMENT on a 0.7 V kit, not a number of that kit."""
import json, math, glob, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import derive as D
K = 1.380649e-23
CARD = D.CARD
CJP = CARD["switch"]["pfet_01v8_hvt"]["caps"]["0"]["c_drain_fixed_w"]
SMP = {r["corner"]: r for r in json.load(open(HERE / "results/smpn.json"))}


def curve(arch):
    pts = []
    for f in glob.glob(str(HERE / f"results/floor_sw_{arch}_n*_sf_125_1.62_96x2.json")):
        tag = Path(f).name.split("floor_sw_")[1].split("_sf_")[0]
        if tag.count("_") == 1:                                               # the pure noise points: <arch>_n<x>
            r = json.load(open(f)); pts.append((float(tag.split("_n")[1]), r["snr_min"], r["mean"]))
    return sorted(pts)


def cross(pts, col, target, logx):
    """n at which column col crosses target (dB falling, D rising); None if the sweep does not bracket it."""
    for (n0, *a), (n1, *b) in zip(pts, pts[1:]):
        y0, y1 = a[col], b[col]
        if (y0 - target) * (y1 - target) <= 0 and y0 != y1:
            t = (target - y0) / (y1 - y0)
            return n0 * (n1 / n0) ** t if logx else n0 + t * (n1 - n0)
    return None


def at(pts, n):
    """(dB, D) read off a curve at n (dB linear in log n, D linear in n; ends extrapolated)."""
    for (n0, d0, e0), (n1, d1, e1) in zip(pts, pts[1:]):
        if n <= n1 or (n1, d1, e1) == pts[-1]:
            t = math.log(n / n0) / math.log(n1 / n0); u = (n - n0) / (n1 - n0)
            return d0 + t * (d1 - d0), e0 + u * (e1 - e0)


def supply(kit, seg, H, kc=1.0, nodes=2, lines=None, smp=True):
    cl = seg * (7 * kit["C_u"] + kit["C_w"]) + kit["C_fix"](seg)
    vu = kit["V_top"] * kit["C_u"] / (7 * cl)
    kT = K * kit["T"]
    s_line = math.sqrt(kT / cl)
    s_smp = kit.get("smp_ratio", 1.0) * math.sqrt(kT * (cl - kit["C_h"]) / (kit["C_h"] * cl))
    n = math.sqrt((kc * kit["sigma_cmp"]) ** 2 + (nodes * s_smp ** 2 if smp else 0.0) + (lines or max(H, 2)) * s_line ** 2) / vu
    B = seg * H
    return dict(C_line=cl, v_unit=vu, s_line=s_line, s_smp=s_smp, n=n, S_line=128 * 8 * math.sqrt(B / 64) * vu / math.sqrt(H), eta=7 * kit["C_u"] * seg / cl)


def require(W, seg, H, n_max, kc=1.0, nodes=2, lines=None, eta=0.9, r=0.1, phi=0.5, T=398.15, rho=45e-15, n_il=8):
    B, L = seg * H, lines or max(H, 2)
    v_top = W / (1 + 2 * 128 * 8 * math.sqrt(B / 64) * eta / (49 * seg * math.sqrt(H)))
    vu = v_top * eta / (49 * seg)
    sa = n_max * vu
    ch = K * T * (nodes * (1 - r) + L * r) / (phi * sa * sa)
    cline = ch / r
    return dict(W=W, seg=seg, H=H, V_top=v_top, v_unit=vu, lsb_y2=2 * vu, sigma_allowed=sa, sigma_cmp_allowed=math.sqrt(1 - phi) * sa / kc, C_h=ch, C_line=cline, C_u=eta * cline / (7 * seg),
                cap_mm2_lines=(256 / seg) * 256 * cline / rho / 1e6 * (1.25 if H == 1 else 1), cap_mm2_holds=(256 / B) * 256 * n_il * nodes * ch / rho / 1e6)    # F / (F/um2) = um2; c01's dummy line: one per four columns


def measured(tag):
    o = {}
    for c in ("sf/125/1.62", "fs/125/1.62"):
        f = HERE / f"results/floor_{tag}_{c.replace('/', '_')}.json"
        if f.exists():
            r = json.load(open(f)); o[c] = dict(D=r["mean"], dB=r["snr_min"], rows=r["rows"])
    return o


if __name__ == "__main__":
    C = {a: curve(a) for a in ("b64", "b128", "b128rep", "b256", "b256rep")}
    TH = {a: dict(points=p, n_dB=cross(p, 0, 26.1, True), n_D=cross(p, 1, 0.04, False)) for a, p in C.items()}
    for a, t in TH.items():
        t["n_max"] = min(x for x in (t["n_dB"], t["n_D"]) if x)
    sens = {}
    for f in sorted(glob.glob(str(HERE / "results/floor_sw_*_96x2.json"))):
        tag = Path(f).name.split("floor_sw_")[1].split("_sf_")[0]
        if tag.count("_") == 2:
            r = json.load(open(f)); sens[tag] = (r["snr_min"], r["mean"])
    # sky130, c01's numbers at sf/125/1.62 (the noise corner), hn40 comparator
    q = D.REF["sf/125/1.62"]["hn40"]["params"]
    ch = SMP["sf/125/1.62"]["c_hold_F"]
    fix = lambda g: ch + 8 * 5 * CJP + 160 * g / 64 * CJP
    sky = dict(V_top=q["v_ref"] * 7 / 8, C_u=q["c_u"], C_w=q["c_tp"] - fix(64) / 64, C_fix=fix, C_h=ch, sigma_cmp=q["sigma_cmp"], T=398.15, smp_ratio=SMP["sf/125/1.62"]["sigma_noise_V"] / SMP["sf/125/1.62"]["analytic_V"])
    assert abs(supply(sky, 64, 1)["v_unit"] - D.CS["corners"]["sf/125/1.62"]["info"]["v_unit_V"]) < 1e-7
    DES = [  # name, seg, H, kc, nodes, threshold curve, floor tag with the sampler counted, floor tag on today's model, derive design for the area
        ("c01: 64-row line against a dummy", 64, 1, 1.0, 2, "b64", "c01_hn40_s", "c01_hn40_a", dict(H=1, cmp="hn40", cs=50e-15)),
        ("two 32-row lines, one converter (block 64)", 32, 2, 1.0, 2, "b64", "q32x2_hn40_s", "q32x2_hn40_a", dict(H=1, cmp="hn40", cs=50e-15, dummy=False)),
        ("four 16-row lines, two cores (block 64)", 16, 4, 2 ** 0.5, 4, "b64", "q16x4_hn40_s", None, dict(H=1, cmp="hn40", cs=50e-15, dummy=False, two_pair=True)),
        ("P2: two 64-row lines (block 128)", 64, 2, 1.0, 2, "b128", "p2_hn40_s", "p2_hn40_a", dict(H=2, cmp="hn40", cs=50e-15, dummy=False)),
        ("four 32-row lines, two cores (block 128)", 32, 4, 2 ** 0.5, 4, "b128", "q32x4_hn40_s", None, dict(H=2, cmp="hn40", cs=50e-15, dummy=False, two_pair=True)),
        ("P4x: four 64-row lines, two cores (block 256)", 64, 4, 2 ** 0.5, 4, "b256", "p4x_hn40_s", None, dict(H=4, cmp="hn40", cs=50e-15, dummy=False, two_pair=True)),
    ]
    rows, L = [], ["| lines per converter (sky130, sf/125/1.62, hn40) | v_unit uV | line swing at the largest range V | n today | n with sampler kT/C | n_max(B) | predicted dB, D | floor 192x4 sf; fs (sampler counted) | mm2 | A / B at tt | A / B at ss/-40 |", "|---|" + "---|" * 10]
    for name, seg, H, kc, nodes, cv, tag_s, tag_a, dd in DES:
        s0, s1 = supply(sky, seg, H, kc, nodes, smp=False), supply(sky, seg, H, kc, nodes)
        pr = at(C[cv], s1["n"])
        m = measured(tag_s)
        ar = {c: D.row(dd, c) for c in ("tt/27/1.8", "ss/-40/1.62")}
        rows.append(dict(name=name, seg=seg, H=H, B=seg * H, supply_today=s0, supply_sampler=s1, n_max=TH[cv]["n_max"], predicted=pr, floor_sampler=m, floor_today=measured(tag_a) if tag_a else {}, area=ar))
        fm = "; ".join("%.3f, %.1f %s" % (m[c]["D"], m[c]["dB"], "pass" if m[c]["rows"] else "FAIL") for c in m) or "not run"
        L.append(f"| {name} | {s1['v_unit'] * 1e6:.0f} | {s1['S_line']:.2f} | {s0['n']:.2f} | {s1['n']:.2f} | {TH[cv]['n_max']:.2f} | {pr[0]:.1f}, {pr[1]:.3f} | {fm} | {ar['tt/27/1.8']['mm2']:.1f} | "
                 f"{ar['tt/27/1.8']['A']:.1f} / {ar['tt/27/1.8']['B']:.0f} | {ar['ss/-40/1.62']['A']:.1f} / {ar['ss/-40/1.62']['B']:.0f} |")
    # requirement on a 0.7 V kit whose capacitors live in a flat window W
    REQ, L2 = [], ["| window W (V) | lines per converter | V_top mV | v_unit uV | allowed noise per conversion uV | of which comparator uV | C_h pF | C_line pF | C_u fF | line capacitors mm2 | hold capacitors mm2 (n_il 8) |", "|---|" + "---|" * 10]
    for W in (0.15, 0.20, 0.25, 0.35):
        for name, seg, H, kc, nodes, cv in (("64 against a dummy", 64, 1, 1.0, 2, "b64"), ("2 x 32", 32, 2, 1.0, 2, "b64"), ("4 x 16, two cores", 16, 4, 2 ** 0.5, 4, "b64"), ("2 x 64", 64, 2, 1.0, 2, "b128"), ("4 x 32, two cores", 32, 4, 2 ** 0.5, 4, "b128")):
            r = require(W, seg, H, TH[cv]["n_max"], kc, nodes); r["name"] = name; REQ.append(r)
            L2.append(f"| {W:.2f} | {name} | {r['V_top'] * 1e3:.0f} | {r['v_unit'] * 1e6:.0f} | {r['sigma_allowed'] * 1e6:.0f} | {r['sigma_cmp_allowed'] * 1e6:.0f} | {r['C_h'] * 1e12:.2f} | {r['C_line'] * 1e12:.1f} | {r['C_u'] * 1e15:.0f} | {r['cap_mm2_lines']:.2f} | {r['cap_mm2_holds']:.2f} |")
    L3 = ["| rows per conversion | mapping | n at 26.1 dB | n at D 0.04 | n_max | points (n: dB, D) |", "|---|---|---|---|---|---|"]
    for a, t in TH.items():
        L3.append(f"| {a[1:].replace('rep', '')} | {'narrow layers replicated' if 'rep' in a else 'as they are'} | {t['n_dB']:.2f} | {t['n_D']:.2f} | {t['n_max']:.2f} | " + "; ".join(f"{n:g}: {d:.1f}, {e:.3f}" for n, d, e in t["points"]) + " |")
    L4 = ["| swept (block, noise n) | values: worst dB, D |", "|---|---|"]
    for key, lab in (("sg", "gain error per line, sigma"), ("os", "offset per conversion, product units"), ("nl", "capacitor voltage coefficient on the line, 1/V at v_unit 160 uV (x 0.164 V = bend at the largest range)"), ("cu", "unit capacitor mismatch, sigma")):
        for blk in ("b64", "b128", "b256"):
            v = sorted((float(t.split(key)[1]), x) for t, x in sens.items() if t.startswith(blk + "_") and t.split("_")[2].startswith(key))
            if v:
                base = [t for t in sens if t.startswith(blk + "_")][0].split("_")[1]
                L4.append(f"| {lab} ({blk[1:]} rows, {base}) | " + "; ".join(f"{a:g}: {x[0]:.1f}, {x[1]:.3f}" for a, x in v) + " |")
    json.dump(dict(thresholds=TH, sensitivity=sens, sky130=rows, requirement_0p7V=REQ, sky130_kit={k: v for k, v in sky.items() if k != "C_fix"}), open(HERE / "results/arch.json", "w"), indent=1, default=float)
    (HERE / "results/arch.md").write_text("\n".join(["Kit-free noise allowance per conversion (product units), floor screens 96 x 2 at sf/125/1.62", *L3, "", "Sensitivities (same screens)", *L4, "",
                                                     "sky130 with c01's numbers", *L, "", "Requirement on a 0.7 V kit with capacitors in a flat window (expressions of arch.py, section 3; not a number of that kit)", *L2]) + "\n")
    print((HERE / "results/arch.md").read_text())
