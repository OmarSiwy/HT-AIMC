"""Hold error of the column line and of the sampled CDAC node, with the real hvt PMOS reset and sampler switches (kit models, junction areas, gmin 1e-15).
One deck per design and corner holds identical copies of: line (linear C) + reset switch + one active sampler + the other n_il - 1 samplers in one device + CDAC node (c_s + comparator gate).
The copies differ in the line step only (7 levels), plus at zero step: a copy with +1 sigma(dVT) on the reset switch, one on the sampler. The zero-step copy is the dummy.
Sequence: reset on, off, line steps by dV, sampler opens t_sh later, then the line is reset and (background 'busy') takes a full-scale step of the other sign every period.
Hold = the fixed clock of the slowest corner: n_il x 2.15 ns for c01/c04 (the longest hold); the own-corner hold is read from the same waveform.
sigma(dVT): card mismatch pfet_01v8_hvt, nearest size, single device (line against dummy: x sqrt 2).    nix develop -c python3 droop.py  -> droop.json; raw files are deleted."""
import json, math, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
H = Path(__file__).resolve().parent
sys.argv = sys.argv[:1]; sys.path.insert(0, str(H.parent)); sys.path.insert(0, str(H.parents[2] / "flow"))
import derive as D, flow, prim
LIB = Path(os.environ["PDK_ROOT"]) / "sky130A/libs.tech/ngspice/sky130.lib.spice"
SCR = Path(os.environ["SCRATCH_CMP"])
X = json.loads((H / "params_extra.json").read_text())
A = json.loads((H / "amend.json").read_text())
CORN = [(c, T, v) for T in (125,) for v in (1.62, 1.98) for c in ("tt", "ss", "ff", "sf", "fs")] + [("tt", 27, 1.8), ("ss", -40, 1.62), ("fs", 27, 1.62), ("ff", 125, 1.95)]
NAMES = ("c01_A", "c01_B", "c01_nr128", "c04_A", "c04_B", "n07", "a05")


def setup(n, c, T, v):
    x = X[n]; view, w = x["view"], x["widths"]
    key = min(x["params"], key=lambda k: (k.split("/")[0] != c, abs(float(k.split("/")[2]) - v), abs(int(k.split("/")[1]) - T)))
    p = x["params"][key]                                                    # geometry-type values (c_u, c_tp, c_par) are the same at every corner
    cu, s = p["c_u"], D.CMP["sizes"][x["cmp"]]
    cl = x["nr"] * (7 * cu + p["c_tp"]) if "c_tp" in p else x["nr"] * 7 * cu + p["c_par"]
    ws, wr, n_il = w["w_s"], w.get("w_rst", 10.0), x["n_il"]
    cs = D.CHOICE["c_s"][view] + s["win"] * D.CG
    lin = cl - cs - (n_il * ws + wr) * D.CJP
    vu = v * cu / cl if view.startswith("a05") else v * cu / (15 * cl) if view.startswith("n07") else 0.4 * v * 8 / 7 * cu / (8 * cl)
    # largest line excursion inside the converter range: 128 LSB at the largest YLSB in use; a05, n07: the positive line alone, 16 rows x 7 units x full input / 2
    fs = 128 * A[n]["ylsb_range"][1] * vu if "c_tp" in p else 0.5 * v * x["nr"] * 7 * cu / cl
    tsh = max(q["t_sh"] for q in x["params"].values())
    tdac = max(q.get("t_dac", q.get("t_cmp")) for q in x["params"].values())
    per = max(2.15e-9, tsh + tdac) if n_il > 1 else max(8 * max(q["t_bit"] for q in x["params"].values()), tsh + tdac)
    own = 8 * p["t_bit"]
    avt = lambda W: prim.avt_at(D.card["mismatch"]["pfet_01v8_hvt"], W, 0.15)["avt_single_Vum"] / math.sqrt(W * 0.15)
    return dict(cl=cl, lin=lin, cs=cs, ws=ws, wr=wr, n_il=n_il, vu=vu, fs=fs, tsh=tsh, tdac=tdac, per=per, hold=8 * 2.147e-9 if n_il > 1 else per, own=own, sr=avt(wr), ss=avt(ws))


LEV = (-1.0, -0.5, -0.25, 0.25, 0.5, 1.0)


def deck(n, c, T, v, busy, g):
    def P(nm, d, gt, s, W):                                                 # explicit parallel fingers of at most 5 um: the kit's bins stop below 160 um, and m= on a kit subcircuit is not safe (card)
        nf = max(1, math.ceil(W / 5 - 1e-9)); w = W / nf
        return "\n".join(f"{nm}_{i} {d} {gt} {s} vdd sky130_fd_pr__pfet_01v8_hvt w={w:g} l=0.15 nf=1 ad={0.265*w:.4g} pd={2*w+0.53:.4g} as={0.265*w:.4g} ps={2*w+0.53:.4g}" for i in range(nf))
    t0 = 0.5e-9; t1 = t0 + g["tdac"]; t2 = t1 + 30e-12; t3 = t2 + g["tsh"]; tend = t3 + g["hold"] + 0.3e-9
    e = 20e-12
    def pwl(ev, start):
        o, t, y = [f"0 {start:.6g}"], 0, start
        for tt, yy in ev:
            o += [f"{tt:.6g} {y:.6g}", f"{tt + e:.6g} {yy:.6g}"]; y = yy
        return "pwl(" + " ".join(o) + ")"
    rst, stp = [(t1, v)], {}
    tt = t3 + 60e-12
    rst.append((tt, 0.0)); bg = []
    if busy and g["n_il"] > 1:
        while tt + g["per"] < tend:
            a = tt + g["tdac"]; rst.append((a, v)); bg.append((a + 40e-12, 1)); tt = a + g["tsh"] + 60e-12; rst.append((tt, 0.0)); bg.append((tt + 40e-12, 0))
    L = ["* hold", ".option scale=1.0u reltol=1e-5 vntol=1e-9 abstol=1e-14 gmin=1e-15 chgtol=1e-18", flow.section_text(LIB, c), f".temp {T}", f"vdd vdd 0 {v}", f"vr vr 0 {0.9 * v}",
         f"vg g 0 {pwl(rst, 0.0)}", f"vs s 0 {pwl([(t3, v)], 0.0)}", f"voff off 0 {v}"]
    cs_drive = 0.5 * g["lin"]
    names = []
    for k, (lev, dr, ds) in enumerate([(0.0, 0, 0)] + [(l, 0, 0) for l in LEV] + [(0.0, 1, 0), (0.0, 0, 1)]):
        dv = lev * g["fs"] * g["cl"] / cs_drive
        ev = [(t2, dv)] + [(tb, (dv if False else (-math.copysign(1, lev) if lev else 1.0) * g["fs"] * g["cl"] / cs_drive) if on else 0.0) for tb, on in bg]
        ev = [(t2, dv), (t3 + 40e-12, 0.0)] + ev[1:]
        L += [f"vb{k} b{k} 0 {pwl(ev, 0.0)}", f"cb{k} b{k} l{k} {cs_drive:.6g}", f"cl{k} l{k} 0 {g['lin'] - cs_drive:.6g}",
              f"vgr{k} g gr{k} {dr * g['sr']:.6g}", f"vgs{k} s gs{k} {ds * g['ss']:.6g}",
              P(f"xr{k}", f"l{k}", f"gr{k}", "vr", g["wr"]), P(f"xs{k}", f"d{k}", f"gs{k}", f"l{k}", g["ws"]), f"cd{k} d{k} 0 {g['cs']:.6g}"]
        if g["n_il"] > 1:
            L += [P(f"xo{k}", f"o{k}", "off", f"l{k}", (g["n_il"] - 1) * g["ws"]), f"co{k} o{k} 0 {(g['n_il'] - 1) * g['cs']:.6g}", f".ic v(o{k})={0.9 * v}"]
        names += [f"v(l{k})", f"v(d{k})"]
    return "\n".join(L) + f"\n.control\nset noaskquit\nset num_threads=1\ntran 10p {tend:.6g} 0 20p\nwrdata out.txt {' '.join(names)}\nquit\n.endc\n.end\n", (t2, t3, tend)


def one(job):
    n, c, T, v, busy = job
    g = setup(n, c, T, v)
    txt, (t2, t3, tend) = deck(n, c, T, v, busy, g)
    d = SCR / f"{n}_{c}_{T}_{v}_{int(busy)}"; d.mkdir(parents=True, exist_ok=True)
    (d / "deck.sp").write_text(txt)
    r = subprocess.run(["ngspice", "-b", "deck.sp"], cwd=d, capture_output=True, text=True, timeout=900, env={**os.environ, "OMP_NUM_THREADS": "1"})
    (d / "log").write_text(r.stdout[-4000:] + r.stderr[-4000:])
    if not (d / "out.txt").exists():
        return job, dict(error=(r.stdout + r.stderr)[-300:])
    R = [[float(y) for y in ln.split()] for ln in (d / "out.txt").read_text().splitlines()]
    (d / "out.txt").unlink()
    t = [q[0] for q in R]
    at = lambda col, tt: next(q[1 + 2 * col] for q in R if q[0] >= tt)
    if t[-1] < tend * 0.999:
        return job, dict(error=f"stopped at {t[-1]}")
    K = 9; ln = lambda k, tt: at(2 * k, tt); cd = lambda k, tt: at(2 * k + 1, tt)
    t_op, t_own, t_end = t3 + 0.12e-9, t3 + g["own"], t3 + g["hold"]
    diff = lambda k, tt: cd(k, tt) - cd(0, tt)
    lv = [0.0] + list(LEV)
    def fit(tt, ref):                                                     # held difference against the ideal step: least-squares gain through the origin-free line, worst residual
        xs, ys = [l * g["fs"] for l in lv], [diff(k, tt) - (diff(k, ref) if ref else 0.0) for k in range(7)]
        mx, my = sum(xs) / 7, sum(ys) / 7
        b = sum((a - mx) * (q - my) for a, q in zip(xs, ys)) / sum((a - mx) ** 2 for a in xs)
        res = [q - (my + b * (a - mx)) for a, q in zip(xs, ys)]
        return b, math.sqrt(sum(z * z for z in res) / 7), max(abs(z) for z in res)
    g_open, rms_open, max_open = fit(t_op, None)
    out = dict(fs_V=g["fs"], vu_V=g["vu"], hold_s=g["hold"], own_hold_s=g["own"], c_hold_F=g["cs"], sigma_dvt_reset_V=g["sr"], sigma_dvt_sampler_V=g["ss"],
               line_common_tsh_V=ln(0, t3) - ln(0, t2 + 0.05e-9), line_gain_tsh=sum((ln(k, t3 - 5e-12) - ln(0, t3 - 5e-12)) / (l * g["fs"]) for k, l in enumerate(lv) if l) / 6,
               transfer_gain_open=g_open, transfer_rms_open_V=rms_open, transfer_max_open_V=max_open)
    for nm, tt in (("own", min(t_own, t_end)), ("longest", t_end)):
        b, rms, mx = fit(tt, t_op)
        out[nm] = dict(common_V=cd(0, tt) - cd(0, t_op), gain=b, nonlin_rms_V=rms, nonlin_max_V=mx, mm_reset_V=diff(7, tt) - diff(7, t_op), mm_sampler_V=diff(8, tt) - diff(8, t_op))
    out["mm_open_reset_V"], out["mm_open_sampler_V"] = diff(7, t_op), diff(8, t_op)
    out["diff_by_level_V"] = {f"{l:g}": diff(k, t_end) - diff(k, t_op) for k, l in enumerate(lv)}
    return job, out


if __name__ == "__main__":
    jobs = [(n, c, T, v, b) for n in NAMES for c, T, v in CORN for b in (False, True) if not (b and X[n]["n_il"] == 1)]
    res = {}
    with ThreadPoolExecutor(3) as ex:
        for j, o in ex.map(one, jobs):
            res["/".join(map(str, j))] = o
            if "error" in o: print("ERROR", j, o["error"], flush=True)
    (H / "droop.json").write_text(json.dumps(res, indent=1)); print(len(res), "runs")
