"""Amendment to the reported study (the reported files are not edited). Rules fixed before any of these runs:
  corners: tt/27/1.8, ss/-40/1.62, ss/125/1.62, ff/-40/1.95, ff/125/1.95 and sf/125/1.62 (largest sigma_cmp/LSB). 6 bit, 48 sequences, tile seeds 1 and 2.
  mapping: the fastest of `mappings` with D <= 0.04, clip <= 0.016, worst-layer SNR >= 26.1 dB. `best` is not used. Both A mappings are kept.
  LSB rule: 'real' = the floor's real-valued YLSB per tile instance and pass; 'pow2' = the rule I would build: that YLSB rounded UP to a power of two (shift instead of a multiplier,
  a capacitor-switched converter range). a05's converter LSB is one product unit (its YLSB is a digital divide), 'pow2' is run for it as well.
  4 draws (192 sequences) at sf/125/1.62 for every design and rule whose 48-sequence D there is <= 0.05.
  nix develop -c python3 amend.py            -> amend/amend.json, amend/params_extra.json (nr 128 designs)"""
import json, math, os, statistics as st, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
os.environ["OMP_NUM_THREADS"] = "1"
HERE = Path(__file__).resolve().parent
ST = HERE.parent
CORN = ("tt/27/1.8", "ss/-40/1.62", "ss/125/1.62", "ff/-40/1.95", "ff/125/1.95", "sf/125/1.62")


def designs():
    """name -> view, nr, per-corner parameters, areas. A and B come from params.json unchanged; the nr 128 points from derive.build (widths re-solved, n_il 8)."""
    sys.argv = sys.argv[:1]
    sys.path.insert(0, str(ST))
    import derive as D
    p = json.loads((ST / "params.json").read_text())
    ext = {"c01_nr128": ("c01_tall_seg", "huge"), "c01_nr128_big": ("c01_tall_seg", "big"), "c04_nr128": ("c04_lora_border", "huge"), "c04_nr128_big": ("c04_lora_border", "big")}
    P, out = {}, {}
    for n, v in (("a05", "a05_cap_sram"), ("n07", "n07_cap_bp_pipe"), ("c01_A", "c01_tall_seg"), ("c04_A", "c04_lora_border")):
        P[n] = (v, p["views"][v])
    for n, v in (("c01_B", "c01_tall_seg"), ("c04_B", "c04_lora_border")):
        P[n] = (v, p["views_B"][v])
    for n, (v, c) in ext.items():
        P[n] = (v, D.build(v, dict(cmp={**D.CHOICE["cmp"], v: c}, nr={**D.CHOICE["nr"], v: 128}), n_force=8))
    for n, (v, V) in P.items():
        nr, size = V["choices"]["nr"][v], V["choices"]["cmp"][v]
        prm = {c: {k: x for k, x in V["corners"][c]["params"].items() if k != "nbit"} for c in CORN}
        for q in prm.values():
            if "e_cmp" in q:                                                  # derive.py charged the 'big' capacitor to every view (error in the report)
                q["e_cmp"] = 2 * float(D.CMP["sizes"][size]["cint"][:-1]) * 1e-15 * q["vdd_nom"] ** 2
        inc, a = V["inclusive_area"], V["area_um2"]
        nadc = a["columns"] * V["n_il"]
        std = lambda t: t * D.A_T / D.STD_UTIL
        # the programmable range that the report left out: a second CDAC-sized capacitor bank per converter, with its select register (8 bits real-valued, 3 bits power of two)
        bank = a["adc_detail_um2"]["cdac"] / D.AN_UTIL
        mult = inc["items_um2"]["5 output range: digital 8x8 multiplier per column"]["um2"]
        add = dict(real=nadc * (bank + std(8 * D.T_FF)), pow2=nadc * (bank + std(3 * D.T_FF)) - mult + a["columns"] * std(16 * 3 * 6))
        if v == "a05_cap_sram":                                               # no analog range: the divide is digital
            add = dict(real=0.0, pow2=-mult + a["columns"] * std(16 * 3 * 6))
        out[n] = dict(view=v, nr=nr, n_il=V["n_il"], cmp=size, widths=V["widths"], params=prm, tiles=a["tiles_for_256x256"], bare_mm2=a["tile_um2"] * a["tiles_for_256x256"] / 1e6,
                      incl_mm2={k: (inc["total_um2"] + x) * a["tiles_for_256x256"] / 1e6 for k, x in add.items()}, incl_reported_mm2=inc["total_mm2_256x256"],
                      range_add_um2=add, ref_W=inc["ref_power_W_total"])
    return out


def run(job):
    name, d, corner, rule, mode = job
    sys.path.insert(0, str(ST.parent / "phase1"))
    import numpy as np
    import floor as F
    rng = []
    if not hasattr(F.Layer, "_orig"):
        F.Layer._orig = F.Layer.calibrate
    def cal(self, xc):
        F.Layer._orig(self, xc)
        rng.extend((float(min(y.min() for y in self.tiles)), float(max(y.max() for y in self.tiles))))
        if rule == "pow2":
            self.tiles = [2.0 ** np.ceil(np.log2(y)) for y in self.tiles]
    F.Layer.calibrate = cal
    T = float(corner.split("/")[1]) + 273.15
    n, view, prm, nr = F.Net(1), d["view"], d["params"][corner], d["nr"]
    res = {}
    for enc in ([None] if F.family(view) == "Q" else ["off", "split"]):
        if mode == "draw4":
            if enc == "off":
                continue
            draws, nseq = [(11 + k, 1 + k) for k in range(4)], 192
        else:
            draws, nseq = [(5, 1), (5, 2)], 48
        D_, snr, clip, t, e, np_ = [], [], [], [], [], 0
        for tok, seed in draws:
            n.tokens = lambda m, rng_seed=5, _t=tok: F.M.batch(n.va, m, np.random.default_rng(_t))
            ex = F.evaluate(n, view, None, 6, enc or "off", nr, nseq, 1, backend="exact")["loss"]
            r = F.evaluate(n, view, prm, 6, enc, nr, nseq, seed, temp=T)
            D_.append(r["loss"] - ex); snr.append(r["snr_min"]); clip.append(r["clip"]); t.append(r["t_iss_max"]); e.append(r["e_op_tile"]); np_ = r["passes"]
        c = F.cost(max(t), st.mean(e), np_, nr)
        q = dict(D=st.mean(D_), draws=D_, snr_min=min(snr), clip=st.mean(clip), passes=np_, t_iss=max(t), TOPS=c["tops"], P_floor_W=c["e_vec"] / c["t_vec"])
        if mode == "draw4":
            se = st.stdev(D_) / 2
            q.update(se=se, gate_mean=q["D"] <= 0.04, gate_t=("PASS" if q["D"] + 2.353 * se <= 0.04 else "FAIL" if q["D"] - 2.353 * se > 0.04 else "UNRESOLVED"))
        q["ok"] = q["D"] <= 0.04 and q["clip"] <= 0.016 and q["snr_min"] >= 26.1
        res[str(enc)] = q
    return name, corner, rule, mode, res, (min(rng), max(rng))


if __name__ == "__main__":
    d = designs()
    (HERE / "params_extra.json").write_text(json.dumps(d, indent=1))
    jobs = [(n, d[n], c, r, "t48") for n in d for c in CORN for r in ("real", "pow2")]
    out = {n: {k: v for k, v in x.items() if k != "params"} | dict(runs={}) for n, x in d.items()}
    with ProcessPoolExecutor(3) as ex:
        for n, c, r, m, res, rg in ex.map(run, jobs):
            out[n]["runs"][f"{r} {c} {m}"] = res; out[n].setdefault("ylsb_range", rg)
            print(n, r, c, {k: (round(q["D"], 4), round(q["snr_min"], 1), q["passes"], q["ok"]) for k, q in res.items()}, flush=True)
        (HERE / "amend.json").write_text(json.dumps(out, indent=1))
        near = [(n, d[n], "sf/125/1.62", r, "draw4") for n in d for r in ("real", "pow2") if min(q["D"] for q in out[n]["runs"][f"{r} sf/125/1.62 t48"].values()) <= 0.05]
        for n, c, r, m, res, rg in ex.map(run, near):
            out[n]["runs"][f"{r} {c} {m}"] = res
            print("4DRAW", n, r, {k: (round(q["D"], 4), round(q["se"], 4), q["gate_t"], q["gate_mean"], round(q["snr_min"], 1)) for k, q in res.items()}, flush=True)
    (HERE / "amend.json").write_text(json.dumps(out, indent=1))
    print("DONE")
