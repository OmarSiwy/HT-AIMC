"""c01 A (64 rows, 'huge' comparator, power-of-two range) through floor.py with this directory's simulated numbers. Procedure of study/phase1/finalcheck.py (192 sequences, 4 draws,
token seeds 11..14, tile seeds 1..4); the power-of-two range wraps Layer.calibrate as charge_static/amend/amend.py does (floor.py is not edited).
Parameter variants (corner parameters from the scratch copy of charge_static/params.json, e_cmp as amended there = 2 x 240 fF x VDD^2):
 p0  as derived by charge_static
 p1  sigma_cmp = simulated comparator noise (results/c01/cmp_huge.json) + rms differential droop over the longest hold (results/c01/droop.json: the worst tile range's rms in LSB, typical line activity,
     times the typical 2-unit LSB; 125 C corners only); offset as derived (41 uV: trim quantisation alone)
 p2  p1 + offset after ONE trim at 27 C and nominal supply: trim quantisation + simulated drift to this corner's temperature and a 10 % supply change (cmp_huge*.json sensitivities x card mismatch)
 p3  p1 + offset re-trimmed in the background: trim quantisation + the drift of 20 K (ASSUMED interval) 
 p4  p1 + the pedestal mismatch of the two samplers and two reset switches left outside the trim (line against dummy: sqrt 2 x per-sigma values of droop.json)
 n<k> p3 with the simulated noise multiplied by k/10 (n15 = 1.5x): margin of the noise number
 c_<cand> p3 with another comparator of results/c01/cmp_<cand>.json: its noise, its untrimmed offset, its energy per decision, and t_bit moved by the change of the simulated
     decision time at the overdrive charge_static resolves (log interpolation between 4 nV and 0.4 uV, as its t_decision does)
usage: c01_floor.py VARIANT CORNER [NSEQ DRAWS] -> results/c01/final_<variant>_<corner>[_<nseq>x<draws>].json"""
import json, math, statistics as st, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "phase1"))
import floor as F
SCR = Path("/tmp/claude-1000/-home-omare-Documents-Projects-Research-HT-AIMC/0a750a55-d20a-474a-8388-47784607e323/scratchpad/p2_topology")
VIEW = "c01_tall_seg"

def params(variant, corner):
    q = json.load(open(SCR / "cs_copy/params.json"))["views"][VIEW]["corners"][corner]
    p = {k: x for k, x in q["params"].items() if k != "nbit"}
    v, T = p["vdd_nom"], float(corner.split("/")[1])
    p["e_cmp"] = 2 * 240e-15 * v * v
    info = dict(sigma_cmp_derived=p["sigma_cmp"], sigma_osv_derived=p["sigma_osv"])
    if variant == "p0":
        return p, info
    C = {r["corner"]: r for f in ("cmp_huge.json", "cmp_huge_extra.json") for r in json.load(open(HERE / "results/c01" / f))}
    cand = None
    if variant.startswith("c_"):
        cand = {r["corner"]: r for r in json.load(open(HERE / f"results/c01/cmp_{variant[2:]}.json"))}[corner]
        tdv = lambda r: r["td"][0] + (r["td"][1] - r["td"][0]) * math.log(q["info"]["dv_resolve_V"] / 4e-9) / math.log(100)
        p["t_bit"] += tdv(cand) - tdv(C[corner]); p["e_cmp"] *= cand["e_dec"] / C[corner]["e_dec"]
        info.update(t_decision_change=tdv(cand) - tdv(C[corner]), t_decision_huge=tdv(C[corner]), t_decision_charge_static=q["info"]["t_decision_s"])
    D = {r["corner"]: r for r in json.load(open(HERE / "results/c01/droop_hold_only.json")) if "failed" not in r}       # the hold table that is complete at 125 C; the line part (droop.json) is at most 2.3 uV rms
    noise = cand["sigma_n"] if cand else C[corner]["sigma_n"] * (int(variant[1:]) / 10 if variant[0] == "n" else 1.0)
    droop = max(o["long_typical"]["rms_lsb"] for o in D[corner]["by_range"].values()) * 2 * q["info"]["v_unit_V"] if corner in D else 0.0
    p["sigma_cmp"] = math.hypot(noise, droop)
    info.update(sigma_noise_sim=noise, droop_rms_V=droop)
    raw = cand["sigma_os"] if cand else C[corner]["sigma_os"]
    quant = raw * 6 / 2 ** 7 / math.sqrt(12)                              # charge_static's trim: 7 bits over +-3 sigma
    M = C["tt/27/1.8"]["mismatch_card"]
    dr = lambda a, b: math.sqrt(sum(((C[a]["sens_vt"][x] - C[b]["sens_vt"][x]) * M[x][0]) ** 2 + ((C[a]["sens_beta"][x] - C[b]["sens_beta"][x]) * M[x][1]) ** 2 for x in M))
    d_sup = dr("tt/27/1.8", "tt/27/1.62")
    d_T = dr("tt/27/1.8", "tt/125/1.8") if T > 100 else dr("tt/27/1.8", "tt/-40/1.8") if T < 0 else 0.0
    info.update(offset_raw=raw, trim_quant=quant, drift_supply_10pct=d_sup, drift_temp=d_T)
    if variant == "p2":
        p["sigma_osv"] = math.sqrt(quant ** 2 + d_sup ** 2 + d_T ** 2)
    elif variant == "p3" or variant[0] in "nc":
        p["sigma_osv"] = math.hypot(quant, dr("tt/27/1.8", "tt/125/1.8") * 20 / 98)
    elif variant == "p4":
        d = D.get(corner) or D["tt/27/1.8"]
        ped = math.sqrt(2) * math.hypot(d["opening_step_mismatch_sampler_V"], d["opening_step_mismatch_reset_V"])
        p["sigma_osv"] = math.hypot(quant, ped); info["pedestal_mismatch_V"] = ped
    return p, info

if __name__ == "__main__":
    variant, corner = sys.argv[1:3]
    nseq, draws = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (192, 4)
    prm, info = params(variant, corner)
    orig = F.Layer.calibrate
    def cal(self, xc):
        orig(self, xc)
        self.tiles = [2.0 ** np.ceil(np.log2(y)) for y in self.tiles]
    F.Layer.calibrate = cal
    n, d, clip, mins, ti, eo = F.Net(1), [], [], [], [], []
    for k in range(draws):
        n.tokens = lambda m, rng_seed=5, _t=11 + k: F.M.batch(n.va, m, np.random.default_rng(_t))
        ex = F.evaluate(n, VIEW, None, 6, None, 64, nseq, 1, backend="exact")["loss"]
        r = F.evaluate(n, VIEW, prm, 6, None, 64, nseq, 1 + k, temp=273.15 + float(corner.split("/")[1]))
        d.append(r["loss"] - ex); clip.append(r["clip"]); mins.append(r["snr_min"]); ti.append(r["t_iss_max"]); eo.append(r["e_op_tile"])
    se = st.stdev(d) / draws ** 0.5 if draws > 1 else None
    v = lambda bar: None if se is None else "PASS" if st.mean(d) + 2.353 * se <= bar else "FAIL" if st.mean(d) - 2.353 * se > bar else "UNRESOLVED"
    res = dict(variant=variant, corner=corner, rule="pow2", params=prm, info=info, nseq=nseq, draws=draws, d=d, mean=st.mean(d), se=se, snr_min_layers=mins, clip=st.mean(clip), t_iss=max(ti), e_op=st.mean(eo),
               verdict_004=v(0.04), **F.cost(max(ti), st.mean(eo), r["passes"], 64), passes=r["passes"])
    res["all_rows"] = bool(res["verdict_004"] == "PASS" and res["clip"] <= 0.016 and min(mins) >= 26.1) if (nseq, draws) == (192, 4) else None
    sfx = "" if (nseq, draws) == (192, 4) else f"_{nseq}x{draws}"
    json.dump(res, open(HERE / f"results/c01/final_{variant}_{corner.replace('/', '_')}{sfx}.json", "w"), indent=1)
    print(f"{variant:4s} {corner:12s} {nseq}x{draws} sigma_cmp {prm['sigma_cmp'] * 1e6:.0f} uV sigma_osv {prm['sigma_osv'] * 1e6:.0f} uV: D {res['mean']:+.4f} ({'-' if se is None else round(se, 4)}) worst layer {min(mins):.2f} dB ({' '.join('%.1f' % x for x in mins)})"
          f" clip {res['clip']:.5f} t_iss {res['t_iss'] * 1e12:.0f} ps TOPS {res['tops']:.1f} TOPS/W {res['tops_w']:.2f} rows {res['all_rows']}", flush=True)
