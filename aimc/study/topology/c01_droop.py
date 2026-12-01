"""c01 A: droop of the held sample (CDAC node behind the open hvt PMOS sampler) while the line goes on working, line against dummy line. Own deck; the layout of the test follows
charge_static/amend/droop.py (read, not run): identical copies of line + reset switch (160 um hvt to 0.9 VDD) + active sampler (5 um hvt) + the other seven samplers as one off device
with their held nodes + hold capacitor (CDAC 50 fF + comparator gate 40 um). Kit devices in 5 um fingers with junctions; gmin 1e-15.
Copies: dummy (no signal, no activity); signal lines holding -1, -0.5, -0.25, 0.25, 0.5, 1 of full scale while the line takes a full-scale step of the OTHER sign every period (worst case);
level 0 with +FS and with -FS activity; +-1 with a quiet line; dummy with +1 sigma(VT) on the sampler, on the reset switch; level +1 busy with +1 sigma on the sampler.
Full scale: 128 LSB at the largest power-of-two range in use (8 product units).
Second set, per tile range y = 2, 4, 8 units per LSB (full scale FS_y = 128 y units): held level -1 .. 1 of FS_y while the line alternates +-FS_y/2 every period ('typical', 2 sigma of a
+-4 sigma range) and while it sits at +FS_y every period ('worst'). From these: the rms error over a Gaussian held level (sigma FS_y / 4), in volts and in that tile's LSB. Hold: 8 t_bit at the corner (own) and 8 x 2.15 ns (the clock of the slowest corner, 'longest').
droop = V(held, end) - V(held, 120 ps after opening).
Third set, the LINE between reset and sampling (added after the team lead's note that both holds count): the same line with every sampler off, stepped to the level, read 100 ps after the
step and at the sampling instant against a dummy line treated the same; scaled to the whole floating time (t_sh + 30 ps). Same levels per range as the second set.
Rail check: highest line voltage and highest held voltage of each range against VDD. At most 2 ngspice at a time. -> results/c01/droop.json
DROOP_LINE=0 leaves the third set out (the deck as first run, 12 x smaller): -> results/c01/droop_hold_only.json. With the third set two corners stop with "timestep too small"
(ss/125/1.62, ff/125/1.98) and are not results; without it they run."""
import json, math, sys
from concurrent.futures import ThreadPoolExecutor
import os
from sim import *
LINE = os.environ.get("DROOP_LINE", "1") == "1"
PH = "sky130_fd_pr__pfet_01v8_hvt"
CSP = json.load(open(SCR / "cs_copy/params.json"))["views"]["c01_tall_seg"]
W = CSP["widths"]; NIL = CSP["n_il"]
CG = CARD["switch"]["nfet_01v8_lvt"]["caps"]["0"]["cgg_on_w"]
CJP = CARD["switch"]["pfet_01v8_hvt"]["caps"]["0"]["c_drain_fixed_w"]
C_HOLD = 50e-15 + 40 * CG                                             # CDAC (charge_static CHOICE c_s) + comparator gate ('huge' pair 40 um)
T_LONG = 8 * 2.15e-9
LEV = (-1.0, -0.5, -0.25, 0.25, 0.5, 1.0)
YR, HL = (2, 4, 8), (-1.0, -0.75, -0.5, -0.25, 0.0, 0.25, 0.5, 0.75, 1.0)
PH_W = [math.erf((min(h + 0.125, 9) if h < 1 else 9) / 0.25 / math.sqrt(2)) / 2 - math.erf((max(h - 0.125, -9) if h > -1 else -9) / 0.25 / math.sqrt(2)) / 2 for h in HL]     # probability of each held-level bin, Gaussian sigma 0.25 FS
CORN = [(c, 125, v) for v in (1.62, 1.98) for c in ("tt", "ss", "ff", "sf", "fs")] + [("tt", 27, 1.8), ("ss", -40, 1.62)]
avt = lambda w: prim.avt_at(CARD["mismatch"]["pfet_01v8_hvt"], w, 0.15)["avt_single_Vum"] / math.sqrt(w * 0.15)

def fingers(name, d, g, s, w):
    n = max(1, math.ceil(w / 5 - 1e-9)); wf = w / n
    return "\n".join(f"x{name}_{i} {d} {g} {s} vdd {PH} w={wf:g} l=0.15 nf=1 ad={wf * SD_EXT:.4g} as={wf * SD_EXT:.4g} pd={2 * (wf + SD_EXT):.4g} ps={2 * (wf + SD_EXT):.4g}" for i in range(n))

def deck(c):
    p, T, v = c
    q = CSP["corners"][ckey(c)]
    cl, vu, tdac, tsh, tbit = q["info"]["c_line_F"], q["info"]["v_unit_V"], q["params"]["t_dac"], q["params"]["t_sh"], q["params"]["t_bit"]
    fs = 128 * 8 * vu
    lin = cl - C_HOLD - (NIL * W["w_s"] + W["w_rst"]) * CJP
    cb = 0.5 * lin
    per = max(tdac + tsh, 8 * tbit / NIL)
    t0 = 0.5e-9; t1 = t0 + tdac; t2 = t1 + 30e-12; t3 = t2 + tsh; tend = t3 + T_LONG + 0.2e-9
    e = 20e-12
    def pwl(ev, start):
        o, y = [f"0 {start:.6g}"], start
        for tt, yy in ev:
            o += [f"{tt:.6g} {y:.6g}", f"{tt + e:.6g} {yy:.6g}"]; y = yy
        return "pwl(" + " ".join(o) + ")"
    rst, bg, tt = [(t1, v)], [], t3 + 60e-12
    rst.append((tt, 0.0))
    n = 0
    while tt + per < tend:
        a = tt + tdac; rst.append((a, v)); bg.append((a + 40e-12, 1 if n % 2 == 0 else -1)); tt = a + tsh + 60e-12; rst.append((tt, 0.0)); bg.append((tt + 40e-12, 0)); n += 1
    b = [f"vdd vdd 0 {v}", f".temp {T}", f"vr vr 0 {0.9 * v}", f"vg g 0 {pwl(rst, 0.0)}", f"vs s 0 {pwl([(t3, v)], 0.0)}", f"voff off 0 {v}"]
    copies = [("dum", 0.0, 0.0, 0, 0)] + [(f"l{i}", l, -math.copysign(1, l), 0, 0) for i, l in enumerate(LEV)] + [("zp", 0.0, 1.0, 0, 0), ("zn", 0.0, -1.0, 0, 0), ("qp", 1.0, 0.0, 0, 0), ("qn", -1.0, 0.0, 0, 0),
              ("ms", 0.0, 0.0, 1, 0), ("mr", 0.0, 0.0, 0, 1), ("mlp", 1.0, -1.0, 1, 0)]
    for y in YR:                                                    # per tile range: (name, held level, activity amplitude, 0, 0, alternate)
        for i, h in enumerate(HL):
            copies += [(f"t{y}h{i}", h * y / 8, 0.5 * y / 8, 0, 0, True), (f"w{y}h{i}", h * y / 8, y / 8, 0, 0, False)]
    m = []
    for k, lev in ([("ndum", 0.0)] + [(f"n{y}h{i}", h * y / 8) for y in YR for i, h in enumerate(HL)]) if LINE else []:        # line only: all eight samplers off, their held nodes at the rest level
        b += [f"vb{k} b{k} 0 {pwl([(t2, lev * fs * cl / cb), (t3 + 40e-12, 0.0)], 0.0)}", f"cb{k} b{k} l{k} {cb:.6g}", f"cl{k} l{k} 0 {lin - cb + C_HOLD:.6g}",
              fingers(f"r{k}", f"l{k}", "g", "vr", W["w_rst"]), fingers(f"o{k}", f"o{k}", "off", f"l{k}", NIL * W["w_s"]), f"co{k} o{k} 0 {NIL * C_HOLD:.6g}", f".ic v(o{k})={0.9 * v}"]
        m += [f"let q{k}=v(l{k})-" + (f"{0.9 * v}" if k == "ndum" else "v(lndum)"), f"meas tran {k}_a find q{k} at={t2 + 0.1e-9}", f"meas tran {k}_b find q{k} at={t3}"]
    for k, lev, act, ds, dr, *alt in copies:
        ev = [(t2, lev * fs * cl / cb), (t3 + 40e-12, 0.0)] + [(tb, (on if alt and alt[0] else abs(on)) * act * fs * cl / cb) for tb, on in bg]
        b += [f"vb{k} b{k} 0 {pwl(ev, 0.0)}", f"cb{k} b{k} l{k} {cb:.6g}", f"cl{k} l{k} 0 {lin - cb:.6g}", f"vgr{k} g gr{k} {dr * avt(W['w_rst']):.6g}", f"vgs{k} s gs{k} {ds * avt(W['w_s']):.6g}",
              fingers(f"r{k}", f"l{k}", f"gr{k}", "vr", W["w_rst"]), fingers(f"s{k}", f"d{k}", f"gs{k}", f"l{k}", W["w_s"]), f"cd{k} d{k} 0 {C_HOLD:.6g}",
              fingers(f"o{k}", f"o{k}", "off", f"l{k}", (NIL - 1) * W["w_s"]), f"co{k} o{k} 0 {(NIL - 1) * C_HOLD:.6g}", f".ic v(o{k})={0.9 * v}"]
        # every held node is read against the dummy's (full precision on the small difference); the dummy against the fixed rest level
        m += [f"let q{k}=v(d{k})-" + (f"{0.9 * v}" if k == "dum" else "v(ddum)"), f"meas tran {k}_a find q{k} at={t3 + 0.12e-9}", f"meas tran {k}_o find q{k} at={t3 + 8 * tbit}", f"meas tran {k}_e find q{k} at={t3 + T_LONG}",
              f"let w{k}=v(l{k})-{0.9 * v}", f"meas tran {k}_l find w{k} at={t3 - 5e-12}"]
    # vntol 1e-9 / abstol 1e-14 / chgtol 1e-18 (charge_static's droop.py options) stop at the first transient point here; these run, and gmin 1e-15 against the default changes no printed digit
    txt = "\n".join(b + [".control", "option reltol=1e-5 vntol=1e-8 abstol=1e-13 gmin=1e-15", f"tran 10p {tend:.6g} 0 20p", *m, ".endc", ".end"])
    return txt, dict(fs=fs, vu=vu, vdd=v, t_sh=tsh, hold_own=8 * tbit, hold_long=T_LONG, per=per, c_hold=C_HOLD, c_lin=lin, sigma_vt_sampler=avt(W["w_s"]), sigma_vt_reset=avt(W["w_rst"]), copies=[x[0] for x in copies])

def one(c):
    txt, g = deck(c)
    try:
        out, d = run(f"c01droop{'' if LINE else 'h'}_{c[0]}_{c[1]}_{c[2]}", c[0], txt)
    except AssertionError as e:                                       # a run whose operating point needed a fallback is not a result
        return dict(corner=ckey(c), failed=str(e))
    m = meas(out)
    r = dict(corner=ckey(c), **g, m=m, deck_sha=sha(d / "deck.sp"))
    for tag, key in (("own", "o"), ("long", "e")):
        dr = {k: m[f"{k}_{key}"] - m[f"{k}_a"] for k in g["copies"]}                     # for every copy but the dummy this is already (copy - dummy)
        dum = dr.pop("dum"); dr["dum"] = 0.0
        xs, ys = [l * g["fs"] for l in LEV], [dr[f"l{i}"] for i in range(len(LEV))]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        gain = sum((a - mx) * (y - my) for a, y in zip(xs, ys)) / sum((a - mx) ** 2 for a in xs)
        res = [y - (my + gain * (a - mx)) for a, y in zip(xs, ys)]
        r[tag] = dict(common_dummy_V=dum, by_level_minus_dummy_V=dict(zip(map(str, LEV), ys)), level_offset_V=my, level_gain=gain, level_nonlin_max_V=max(map(abs, res)), level_nonlin_rms_V=math.sqrt(sum(z * z for z in res) / len(res)),
                      zero_level_busy_plus_V=dr["zp"] - dr["dum"], zero_level_busy_minus_V=dr["zn"] - dr["dum"], quiet_plus_V=dr["qp"] - dr["dum"], quiet_minus_V=dr["qn"] - dr["dum"],
                      mismatch_sampler_1sigma_V=dr["ms"] - dr["dum"], mismatch_reset_1sigma_V=dr["mr"] - dr["dum"], mismatch_sampler_at_plus_fs_V=dr["mlp"] - dr["l5"])
    r["by_range"] = {}
    kline = (g["t_sh"] + 30e-12) / (g["t_sh"] - 0.1e-9)                      # read over t_sh - 100 ps, the line floats for t_sh + 30 ps
    r["line_common_dummy_V"] = (m["ndum_b"] - m["ndum_a"]) * kline if LINE else None
    for y in YR:
        o = {}
        if not LINE:
            top = len(HL) - 1
            o["rail"] = dict(vdd=g["vdd"], held_max_V=0.9 * g["vdd"] + m["dum_a"] + m[f"t{y}h{top}_a"], held_rest_V=0.9 * g["vdd"] + m["dum_a"])
        ln = [(m[f"n{y}h{i}_b"] - m[f"n{y}h{i}_a"]) * kline for i in range(len(HL))] if LINE else None
        hold = [m[f"t{y}h{i}_e"] - m[f"t{y}h{i}_a"] for i in range(len(HL))]
        tot = [a + b for a, b in zip(ln or [0.0] * len(HL), hold)]
        rms = lambda d: math.sqrt(sum(w * x * x for w, x in zip(PH_W, d)))
        if LINE:
          o["line_reset_to_sample"] = dict(by_level_V=ln, rms_V=rms(ln), rms_lsb=rms(ln) / (y * g["vu"]), max_lsb=max(map(abs, ln)) / (y * g["vu"]))
          o["line_plus_hold_typical"] = dict(by_level_V=tot, rms_V=rms(tot), rms_lsb=rms(tot) / (y * g["vu"]), max_lsb=max(map(abs, tot)) / (y * g["vu"]))
          top = len(HL) - 1
          o["rail"] = dict(vdd=g["vdd"], line_max_V=0.9 * g["vdd"] + m["ndum_a"] + m[f"n{y}h{top}_a"], held_max_V=0.9 * g["vdd"] + m["dum_a"] + m[f"t{y}h{top}_a"], held_rest_V=0.9 * g["vdd"] + m["dum_a"])
        for tag, key in (("own", "o"), ("long", "e")):
            for mode in ("t", "w"):
                d = [m[f"{mode}{y}h{i}_{key}"] - m[f"{mode}{y}h{i}_a"] for i in range(len(HL))]
                mean = sum(w * x for w, x in zip(PH_W, d)); rms = math.sqrt(sum(w * x * x for w, x in zip(PH_W, d)))
                o[f"{tag}_{'typical' if mode == 't' else 'worst'}"] = dict(by_level_V=d, mean_V=mean, rms_V=rms, rms_lsb=rms / (y * g["vu"]), max_lsb=max(map(abs, d)) / (y * g["vu"]))
        r["by_range"][str(y)] = o
    r["opening_pedestal_dummy_V"] = m["dum_a"]
    r["opening_step_mismatch_sampler_V"] = m["ms_a"]; r["opening_step_mismatch_reset_V"] = m["mr_a"]
    r["opening_step_by_level_minus_dummy_V"] = {str(l): m[f"l{i}_a"] - l * g["fs"] for i, l in enumerate(LEV)}
    r["line_gain_check"] = (m["l5_l"] - m["dum_l"]) / g["fs"]
    return r

if __name__ == "__main__":
    cs = [c for c in CORN if ckey(c) in sys.argv[1:]] or CORN
    with ThreadPoolExecutor(2) as ex:
        res = list(ex.map(one, cs))
    if len(cs) == len(CORN):
        json.dump(res, open(HERE / f"results/c01/droop{'' if LINE else '_hold_only'}.json", "w"), indent=1)
    for r in res:
        if "failed" in r:
            print(r["corner"], "NOT A RESULT:", r["failed"][:120]); continue
        if not LINE:
            print(r["corner"], "hold only, typical activity, rms uV / LSB by range:", {y: (round(o["long_typical"]["rms_V"] * 1e6, 2), round(o["long_typical"]["rms_lsb"], 4)) for y, o in r["by_range"].items()},
                  "worst activity:", {y: (round(o["long_worst"]["rms_V"] * 1e6, 1), round(o["long_worst"]["rms_lsb"], 3)) for y, o in r["by_range"].items()}, flush=True); continue
        L = r["long"]
        print(f"{r['corner']:12s} fs {r['fs'] * 1e3:.0f} mV LSB(typ 2 units) {2 * r['vu'] * 1e6:.0f} uV | longest hold: common {L['common_dummy_V'] * 1e6:+.2f} uV; level part (signal - dummy) uV {[round(x * 1e6, 2) for x in L['by_level_minus_dummy_V'].values()]}"
              f" gain {L['level_gain']:+.2e} nonlin max {L['level_nonlin_max_V'] * 1e6:.2f} uV; mismatch 1 sigma: sampler {L['mismatch_sampler_1sigma_V'] * 1e6:+.3f} reset {L['mismatch_reset_1sigma_V'] * 1e6:+.3f} uV (at +FS {L['mismatch_sampler_at_plus_fs_V'] * 1e6:+.3f});"
              f" | line + hold rms uV / LSB by range: { {y: (round(o['line_plus_hold_typical']['rms_V'] * 1e6, 2), round(o['line_plus_hold_typical']['rms_lsb'], 4)) for y, o in r['by_range'].items()} }; line part alone { {y: round(o['line_reset_to_sample']['rms_V'] * 1e6, 2) for y, o in r['by_range'].items()} }"
              f" | held node max V by range { {y: round(o['rail']['held_max_V'], 3) for y, o in r['by_range'].items()} } line max { {y: round(o['rail']['line_max_V'], 3) for y, o in r['by_range'].items()} } VDD {r['vdd']}"
              f" | hold alone, per range y (typical activity, longest hold) rms uV / LSB: { {y: (round(o['long_typical']['rms_V'] * 1e6, 2), round(o['long_typical']['rms_lsb'], 4)) for y, o in r['by_range'].items()} } worst activity: { {y: (round(o['long_worst']['rms_V'] * 1e6, 1), round(o['long_worst']['rms_lsb'], 3)) for y, o in r['by_range'].items()} }"
              f" | at opening: pedestal {r['opening_pedestal_dummy_V'] * 1e3:+.1f} mV, its mismatch per sigma(VT) sampler {r['opening_step_mismatch_sampler_V'] * 1e6:+.1f} reset {r['opening_step_mismatch_reset_V'] * 1e6:+.1f} uV (sigma VT {r['sigma_vt_sampler'] * 1e3:.1f} / {r['sigma_vt_reset'] * 1e3:.2f} mV); line gain {r['line_gain_check']:.3f}", flush=True)
