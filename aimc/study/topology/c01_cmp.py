"""c01 A's comparator as built in charge_static/cmp_deck.py deck_nin ('huge': lvt tail 8, lvt pair 40, lvt latch 8, pfet latch and four resets 8 um, 240 fF on each integration node,
5 fF on each output, inputs at 0.9 VDD, 20 ps clock edges), through this directory's bench (cmp.py): decision times and the linear-time-varying noise. -> results/c01/cmp_huge.json
Compared with charge_static's derived sigma_cmp (params.json, scratch copy)."""
import json, math, sys
from concurrent.futures import ThreadPoolExecutor
import cmp as C
from sim import *
C.VCM, C.CW, C.CO, C.EDGE = 0.9, 0.0, 5e-15, 20e-12
C.VID = (4e-9, 4e-7, 2e-3)                                            # charge_static's overdrives (cmp_sweep.py DVS), so decision times compare with its results/cmp.json
C.CAND["huge"] = dict(kind="sa", tail=8, inp=40, nlat=8, plat=8, rst_x=8, rst_o=8, cx=240e-15)
C.CAND["big"] = dict(kind="sa", tail=4, inp=20, nlat=6, plat=6, rst_x=6, rst_o=6, cx=120e-15)
# candidates for the latch side of the same comparator (the simulated noise of 'huge' is 37 to 46 % latch nfets and 18 to 22 % kT/C of the 5 fF output nodes)
C.CAND["hn16"] = dict(C.CAND["huge"], nlat=16)
C.CAND["hn24"] = dict(C.CAND["huge"], nlat=24)
C.CAND["hn24p16"] = dict(C.CAND["huge"], nlat=24, plat=16, rst_o=16)
C.CAND["hn24o20"] = dict(C.CAND["huge"], nlat=24, co=20e-15)
C.CAND["hn40"] = dict(C.CAND["huge"], nlat=40, plat=16, rst_o=16)
C.CAND["dt"] = dict(kind="dt", tail=8, inp=40, rst_x=8, cx=240e-15, tail2=24, s2=16, nlat=8, plat=16)      # double tail on the same input stage
CSC = json.load(open(SCR / "cs_copy/results/cmp.json"))["data"]
CORN = [("tt", 27, 1.8), ("ss", -40, 1.62), ("ss", 125, 1.62), ("fs", 125, 1.62), ("sf", 125, 1.62)]
CS = json.load(open(SCR / "cs_copy/params.json"))["views"]["c01_tall_seg"]["corners"]
if __name__ == "__main__":
    cands = [a for a in sys.argv[1:] if a in C.CAND] or ["huge"]
    extra = [(a.split("/")[0], int(a.split("/")[1]), float(a.split("/")[2])) for a in sys.argv[1:] if a.count("/") == 2]      # other corners (offset drift): -> cmp_<cand>_extra.json
    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(C.one, [(k, c) for k in cands for c in (extra or CORN)]))
    for k in cands:
        rows = [r for r in res if r["cand"] == k]
        for r in rows:
            r["sigma_derived_charge_static"] = CS[r["corner"]]["params"]["sigma_cmp"] if k == "huge" and r["corner"] in CS else None
            d = r["sigma_derived_charge_static"]
            r["tau_late"] = (r["td"][0] - r["td"][1]) / math.log(100)
            key = "huge_%s_%s_%s" % tuple(r["corner"].split("/"))
            r["t_dec_charge_static"] = [CSC[key]["t_s"][q] for q in ("4e-09", "4e-07", "2e-03")] if k == "huge" and key in CSC else None
            print(f"{k} {r['corner']:12s} noise {r['sigma_n'] * 1e6:.0f} uV (derived {d * 1e6 if d else float('nan'):.0f}, ratio {r['sigma_n'] / d if d else float('nan'):.2f}) parts % { {a: round(100 * b / r['sigma_n'] ** 2) for a, b in r['parts'].items()} }"
                  f" t(4n, 0.4u, 2m) {[round(x * 1e12) for x in r['td']]} ps (theirs {[round(x * 1e12) for x in r['t_dec_charge_static']] if r['t_dec_charge_static'] else '-'}) late tau {r['tau_late'] * 1e12:.0f} ps os {r['sigma_os'] * 1e3:.2f} mV E {r['e_dec'] * 1e15:.0f} fJ gm peak {r['gm_peak']['inp'] * 1e3:.1f} mS lin {max(r['lin'].values()) * 1e3:.1f} mV", flush=True)
        json.dump(rows, open(HERE / f"results/c01/cmp_{k}{'_extra' if extra else ''}.json", "w"), indent=1)
