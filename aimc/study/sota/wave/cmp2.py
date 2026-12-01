"""Two-pair comparator for P4x (four 64-row lines on one converter), with study/topology's comparator bench used read-only (cmp.py, c01_cmp.py, sim.py imported, nothing there is written:
sim.SCR is pointed at my scratch before any run). Two input pairs of 40 um on one tail carry, at small signal, the same currents and noise as one pair of 80 um; a signal on ONE of the two pairs
sees half of that pair's transconductance. So: noise referred to (V1 + V2) = 2 x sigma_n of the 80 um comparator, offset likewise, decision time = that comparator's at half the overdrive (not corrected).
Candidates fixed before the run: hn40 and huge with inp 80 and tail 16 (tail doubled), and with tail 8 (as it is). The pair-to-pair gain mismatch is NOT simulated (card estimate in the report).
usage: cmp2.py [corner ...] -> results/cmp2.json"""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "topology"))
import sim
import cmp as C
import c01_cmp as CC                                   # reads charge_static's copy in study/topology's scratch at import (read-only)
sim.SCR = Path("/tmp/claude-1000/-home-omare-Documents-Projects-Research-HT-AIMC/0a750a55-d20a-474a-8388-47784607e323/scratchpad/p3_wave/cmp2")     # every run() from here on writes under my scratch
sim.SCR.mkdir(parents=True, exist_ok=True)
for base in ("hn40", "huge"):
    for tail in (16, 8):
        C.CAND[f"{base}x2t{tail}"] = dict(C.CAND[base], inp=80, tail=tail)
REF = json.load(open(HERE / "c01_ref.json"))["corners"]
if __name__ == "__main__":
    cs = [c for c in CC.CORN if sim.ckey(c) in sys.argv[1:]] or CC.CORN
    jobs = [(k, c) for k in C.CAND if "x2t" in k for c in cs]
    with ThreadPoolExecutor(3) as ex:
        R = list(ex.map(C.one, jobs))
    out = []
    for r in R:
        base = r["cand"].split("x2")[0]
        one = REF[r["corner"]][base]["info"]["sigma_noise_sim"]
        out.append(dict(cand=r["cand"], corner=r["corner"], sigma_n_80um_V=r["sigma_n"], sigma_referred_to_sum_V=2 * r["sigma_n"], sigma_one_pair_V=one, kcmp=2 * r["sigma_n"] / one,
                        td_s=r["td"], sigma_os_80um_V=r["sigma_os"], e_dec_J=r["e_dec"], parts={k: v / r["sigma_n"] ** 2 for k, v in r["parts"].items()}))
        print(f"{r['cand']:12s} {r['corner']:12s} noise of the 80 um comparator {r['sigma_n'] * 1e6:.0f} uV -> referred to the sum {2 * r['sigma_n'] * 1e6:.0f} uV (one pair alone: {one * 1e6:.0f}), kcmp {2 * r['sigma_n'] / one:.2f}; t(4n, 0.4u, 2m) {[round(x * 1e12) for x in r['td']]} ps; E {r['e_dec'] * 1e15:.0f} fJ", flush=True)
    json.dump(out, open(HERE / "results/cmp2.json", "w"), indent=1)
