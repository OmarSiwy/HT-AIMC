"""floor.py eval (4, 6, 8 bit, two tile seeds) and finalcheck.py (6 bit, 192 sequences, 4 draws) at tt and the binding corners. At most 3 processes."""
import json, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
P = json.load(open(HERE / "params.json"))["views"]
jobs = []
for view, V in P.items():
    cs = ["tt/27/1.8", V["binding_t_iss"], "ss/-40/1.62", V["binding"]["sigma_adc"], max(V["corners"], key=lambda q: abs(V["corners"][q]["detail"]["drift"]))]
    for q in dict.fromkeys(cs):
        prm = ",".join(f"{k}={v:.9g}" for k, v in V["corners"][q]["params"].items())
        jobs.append((view, q, ["python3", "floor.py", "eval", view, "--bits", "4,6,8", "--params", prm, "--temp", str(273.15 + float(q.split("/")[1])), "--seeds", "1,2", "--json",
                               str(HERE / f"results/floor_{view}_{q.replace('/', '_')}.json")], HERE.parent / "phase1"))
        jobs += [(view, q, ["python3", "finalcheck.py", view, q, e], HERE) for e in ("off", "split")]
B = P["n01_ascpa"]["alternative_bbd_n_st4"]
for q in ("tt/27/1.8", max(B, key=lambda q: B[q]["t_hop"])):
    jobs.append(("n01_ascpa bbd", q, ["python3", "finalcheck.py", "n01_ascpa", q, "split", "bbd"], HERE))
(HERE / "results/commands.txt").write_text("\n".join(f"cd {c} && {' '.join(a)}" for _, _, a, c in jobs) + "\n")
def go(j):
    r = subprocess.run(j[2], cwd=j[3], capture_output=True, text=True)
    return j, r
with ThreadPoolExecutor(3) as ex:
    for j, r in ex.map(go, jobs):
        print(j[0], j[1], j[2][1], j[2][4] if j[2][1] == "finalcheck.py" else "", "rc", r.returncode, r.stderr[-300:] if r.returncode else "", flush=True)
