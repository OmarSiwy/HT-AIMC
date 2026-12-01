"""Assembles the table (record.md) from params.json and results/*.json. python3 table.py -> prints, writes results/table.json.
 t_iss is computed from each view's header formula at all 60 corners (params.json) and compared with the floor's at the corners it ran."""
import json, math, re
from pathlib import Path
import derive as D
HERE = Path(__file__).resolve().parent
D.KIT = HERE.parents[1] / "flow/kit/sky130A"
R = json.loads((HERE / "params.json").read_text())
NINST = 256 // 16 * 64                              # 256/NR row blocks x 64 column groups (floor.md)


def t_iss(v, p):
    nb = p.get("nbit", 8); nr = 16
    if v == "a01_xbar_tia":
        return p["t_dac"] + p["n_tau"] * p["tau_bl"] + nb * p["t_bit"]
    if v == "a02_xbar_isaac":
        rd = p["t_dac"] + p["n_tau"] * p["tau_bl"]
        return rd + 3 * max(rd, 4 * p["t_conv"]) + 4 * p["t_conv"]
    if v == "a03_xbar_cco":
        return 2 ** nb * p["t_cco"] + p["t_rst"]
    if v in ("a04_flash_subvt", "a09_gain_cell"):
        return 4 * (p["t_dac"] + p["n_tau"] * p["tau_bl"] + nb * p["t_bit"])
    if v == "a06_vmode_rram":
        tau = p["c_bl"] / (2 * nr * p["g_c"])
        return 4 * (p["t_dac"] + p["n_tau"] * tau + nb * p["t_bit"])
    if v == "a07_mram_rsum":
        return 4 * (p["t_pre"] + nr * p["r_l"] * (1 + p["tmr"]) * p["c_s"] * math.log(2) + p["t_tdc"])
    if v == "n02_pingpong":
        return max(p["t_dac"] + p["n_tau"] * p["tau_bl"], 4 * p["t_conv"])
    if v == "n05_os_accum":
        return p["n_grp"] * (p["t_dac"] + p["n_tau"] * p["tau_g"]) + nb * p["t_bit"]
    if v == "n06_abft":
        return p["t_dac"] + p["n_tau"] * p["tau_bl"] + p["nbit_c"] * p["t_bit_fast"] + p["t_chk"]
    raise KeyError(v)


def main():
    rows, bind = [], {}
    for v in D.VIEWS:
        ti = {c: t_iss(v, R[v][c]["params"]) for c in R[v] if not c.startswith("_")}
        worst = max(ti, key=ti.get)
        bind[v] = {"worst_t_iss_corner": worst, "t_iss_worst_s": ti[worst], "t_iss_tt_s": ti["tt/27/1.8"]}
        for f in sorted((HERE / "results").glob(f"{v}.*.json")):
            c = f.stem[len(v) + 1:]
            s, t, vd = c.split("_")
            ck = f"{s}/{int(t)}/{float(vd):g}"
            d = json.loads(f.read_text())
            for b, x in d["bits"].items():
                q = x["best"]
                area = R[v][ck]["area_um2"]["total"] * NINST / 1e6
                tops = q["tops"]
                tv = q["t_iss"]; calc = ti[ck]
                rows.append(dict(view=v, corner=ck, b=int(b), D=q["d_loss"], snr_min=q["snr_min"], snr_pool=q["snr_pool"], clip=q["clip"], enc=q["enc"], passes=q["passes"],
                                 t_iss=tv, t_iss_calc=calc, ratio=tv / calc, pass_=q["pass"], tops=tops, area_mm2=area, tops_mm2=tops / area, tops_w=q["tops_w"], guard=d.get("guard"), seeds=q["d_loss_seeds"]))
    return rows, bind


if __name__ == "__main__":
    rows, bind = main()
    for r in rows:
        if abs(r["ratio"] - 1) > 0.02 and r["view"] != "n06_abft":
            print("T_ISS MISMATCH", r["view"], r["corner"], r["t_iss"], r["t_iss_calc"])
    (HERE / "results" / "table.json").write_text(json.dumps(dict(rows=rows, binding=bind), indent=1) + "\n")
    print(f"{'view':16s} {'corner':14s} b  {'D':>7} {'SNRmin':>6} {'clip%':>5} enc  ps  {'t_iss ns':>8} {'TOPS':>6} {'mm2':>6} {'T/mm2':>6} {'T/W':>6} pass")
    for r in rows:
        print(f"{r['view']:16s} {r['corner']:14s} {r['b']}  {r['D']:+.3f} {r['snr_min']:6.1f} {100*r['clip']:5.2f} {str(r['enc']):4s} {r['passes']:2d}  {r['t_iss']*1e9:8.2f} {r['tops']:6.2f} {r['area_mm2']:6.2f} {r['tops_mm2']:6.2f} {r['tops_w']:6.2f} {'P' if r['pass_'] else 'f'}")
    for v, b in bind.items():
        print(v, "worst t_iss corner", b["worst_t_iss_corner"], f"{b['t_iss_worst_s']*1e9:.1f} ns, tt {b['t_iss_tt_s']*1e9:.1f} ns")
