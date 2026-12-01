"""What fixes the accuracy rows and at what cost: one design change at a time, widths and n_il re-solved, 6 bit, tile seeds 1 and 2.
Writes results/variants.json and one raw floor.py JSON per point (unique tag = variant name). nix develop -c python3 variants.py [NAME ...]"""
import copy, json, os, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
NAMES = sys.argv[1:]
sys.argv = sys.argv[:1]
sys.path.insert(0, str(HERE))
import derive as D
import eval_run as E
F = 1e-15
D.EXTRAP_OK = True                      # one variant needs an overdrive below the simulated 4 nV
c01 = lambda nr=64, cu="mim", cap="mim", cmp="huge", **x: dict(view="c01_tall_seg", nr=nr, c_u=cu, cap=cap, cmp=cmp, extra=x)
n07 = lambda cu=1 * F, cmp="big", **x: dict(view="n07_cap_bp_pipe", nr=16, c_u=cu, cap="fringe", cmp=cmp, extra=x)
a05 = lambda cu=0.5 * F, cmp="small", **x: dict(view="a05_cap_sram", nr=16, c_u=cu, cap="fringe", cmp=cmp, extra=x)
VAR = {"c01_final": c01(), "c01_nr16": c01(16), "c01_nr32": c01(32), "c01_nr128": c01(128), "c01_cmpbig": c01(cmp="big"), "c01_fringe1f": c01(cu=1 * F, cap="fringe"),
       "c01_fringe1f_cu3pct": c01(cu=1 * F, cap="fringe", sigma_cu=0.03), "c01_fringe1f_cmpbig": c01(cu=1 * F, cap="fringe", cmp="big"),
       "c01_fringe015f_shipped_cu": c01(cu=0.15 * F, cap="fringe"), "c01_navg2": c01(n_avg=2),
       "n07_final": n07(), "n07_small_05f": n07(0.5 * F, "small"), "n07_cp0p5pct": n07(sigma_cp=0.005), "n07_cu3pct": n07(sigma_cu=0.03),
       "a05_final": a05(), "a05_cp0p5pct": a05(sigma_cp=0.005), "a05_cu3pct": a05(sigma_cu=0.03)}
CORNERS = ("tt/27/1.8", "sf/125/1.62")
START = copy.deepcopy(D.CHOICE)


def prepare(name):
    """Everything that touches D.CHOICE, serially; returns the runs."""
    v = VAR[name]; view = v["view"]
    D.CHOICE.clear(); D.CHOICE.update(copy.deepcopy(START))
    for k in ("nr", "c_u", "cap", "cmp"):
        D.CHOICE[k][view] = v[k]
    D.noise.cache_clear()
    D.CHOICE.update(D.optimize(view)[1])
    n, _ = D.choose_n_il(view)
    cr, r = D.worst_corner(view, n)
    a = D.area(view, n)
    t = r[cr] * v["extra"].get("n_avg", 1)
    rec = dict(v, n_il=n, t_iss_worst_ns=t * 1e9, t_iss_corner="/".join(map(str, cr)), tile_um2=a["tile_um2"], area_mm2=a["tile_um2"] * a["tiles_for_256x256"] / 1e6, floor={})
    runs = [(name, view, c, {**D.derive(view, c.split("/")[0], int(c.split("/")[1]), float(c.split("/")[2]), n)[0], **v["extra"]}, v["nr"]) for c in CORNERS]
    return rec, runs


def go(a):
    name, view, c, prm, nr = a
    tag = f"var_{name}_{c.replace('/', '_')}"
    r = E.job(view, c, bits="6", extra=prm, tag=tag, nr=nr)
    if r[2]:
        return name, c, dict(error=r[3])
    b = json.loads((HERE / "results" / f"{view}.{tag}.json").read_text())["bits"]["6"]
    return name, c, {str(m["enc"]): {k: m[k] for k in ("d_loss", "snr_min", "clip", "passes", "t_iss", "tops")} for m in b["mappings"]}


if __name__ == "__main__":
    out, runs = {}, []
    for name in NAMES or VAR:
        out[name], r = prepare(name)
        runs += r
    with ThreadPoolExecutor(3) as ex:
        for name, c, res in ex.map(go, runs):
            out[name]["floor"][c] = res
            print(name, c, f"t_iss_worst {out[name]['t_iss_worst_ns']:.2f} ns area {out[name]['area_mm2']:.1f}", {k: (round(x["d_loss"], 4), round(x["snr_min"], 1), x["passes"]) if "d_loss" in x else x for k, x in res.items()} if "error" not in res else res, flush=True)
    (HERE / "results" / "variants.json").write_text(json.dumps(out, indent=1))
