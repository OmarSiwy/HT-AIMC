"""Comparator decision time and large-step switch settling over every corner (cmp_deck.py, ngspice, one library section). Writes results/cmp.json.
Comparator: lvt NMOS-input StrongARM, inputs at 0.9 VDD (where the line's hvt PMOS switches conduct). Overdrives 2 mV to 4 nV are simulated, so the
metastability bound is an interpolation. Held out, not in the grid: 10 nV.
  SCRATCH_CMP=... OMP_NUM_THREADS=1 nix develop -c python3 cmp_sweep.py          3 single-threaded ngspice at a time"""
import json, math, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cmp_deck as D
VCM = 0.9
SIZES = {"small": dict(win=8, cint="40f", wt=2, wn=4, wp=4), "big": dict(win=20, cint="120f", wt=4, wn=6, wp=6), "huge": dict(win=40, cint="240f", wt=8, wn=8, wp=8)}
DVS = (2e-3, 4e-7, 4e-8, 4e-9)
CORN, TEMPS, VDDS = ("tt", "ss", "ff", "sf", "fs"), (-40, 27, 125), (1.62, 1.8, 1.95, 1.98)
SW = {"row": (2, "50f"), "cell": (0.42, "10f")}


def dec(s, c, T, v, dv, tag="", full=False):
    return D.decision(f"s3{tag}_{s}_{c}_{T}_{v}_{dv:g}", full=full, kind="nin", corner=c, temp=T, vdd=v, cl="5f", dv=dv, vcm_frac=VCM, **SIZES[s])


def one(a):
    r = {}
    q = dec(*a, 2e-3, full=True)
    r["2e-03"] = q["t"]
    for dv in DVS[1:]:
        r[f"{dv:g}"] = dec(*a, dv)
    return "_".join(map(str, a)), dict(t_s=r, dvdt=q["dvdt"], dv_int=q["dv_int"])


def held(a):
    return "_".join(map(str, a)), dec(*a, 1e-8, tag="held")


def sw(a):
    kind, c, T, v = a
    W, C = SW[kind]
    return "_".join(map(str, a)), D.settle("s3st_" + "_".join(map(str, a)), corner=c, temp=T, vdd=v, w=W, c=C, frac=0.4)


if __name__ == "__main__":
    pts = [(c, T, v) for c in CORN for T in TEMPS for v in VDDS]
    with ThreadPoolExecutor(3) as ex:
        data = dict(ex.map(one, [(s, *p) for s in SIZES for p in pts]))
        bad = {k for k, x in data.items() if None in x["t_s"].values() or None in (x["dvdt"], x["dv_int"])}
        print("incomplete", sorted(bad), flush=True)
        h = dict(ex.map(held, [(s, c, T, v) for s in SIZES for c, T, v in (("ss", -40, 1.62), ("sf", -40, 1.62), ("fs", 125, 1.8), ("tt", 27, 1.8))]))
        st = dict(ex.map(sw, [(k, *p) for k in SW for p in pts]))
    ho = {}
    for k, t in h.items():
        q = data[k]["t_s"]
        pred = q["4e-09"] + (q["4e-08"] - q["4e-09"]) * math.log(1e-8 / 4e-9) / math.log(10)
        ho[k] = dict(sim_s=t, pred_s=pred, err=pred / t - 1)
    print("held-out worst", max(abs(x["err"]) for x in ho.values()), "settle None", [k for k, t in st.items() if t is None], len(data), "points")
    (HERE / "results/cmp.json").write_text(json.dumps(dict(vcm_frac=VCM, dvs=DVS, sizes=SIZES, switch_ref=SW, held_out=ho, settle=st, data=data), indent=0))
