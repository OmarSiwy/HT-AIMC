"""Runs floor.py (a hash-checked copy in SCRATCH, see record.md) on every view at tt and the binding/extreme corners, parameters from params.json.
 python3 run_floor.py SCRATCHDIR  -> results/<view>.<corner>.json, results/commands.txt"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
M = Path(sys.argv[1]) / "aimc" / "study" / "phase1"
R = json.loads((HERE / "params.json").read_text())
only = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None
sys.path.insert(0, str(HERE))
from table import t_iss
CORN = [("tt", 27, 1.8, "4,6,8"), ("ss", -40, 1.62, "6"), ("ff", 125, 1.98, "6")]
jobs = []
for v in [k for k in R if not k.startswith("_")]:
    if v == "a07_mram_rsum" or (only and v not in only):        # a07 is out (params.json _out)
        continue
    worst = max((c for c in R[v]), key=lambda c: t_iss(v, R[v][c]["params"]))
    ws, wt, wv = worst.split("/")
    corn = [("tt", 27, 1.8, "6") if v == "a03_xbar_cco" else x for x in CORN[:1]] + CORN[1:]       # a03: 15 slices per vector, 4 and 8 bit skipped (time)
    for s, t, vd, bits in corn + ([] if worst in ("ss/-40/1.62", "ff/125/1.98", "tt/27/1.8") else [(ws, int(wt), float(wv), "6")]):
        c = f"{s}/{t}/{vd:g}"
        p = R[v][c]["params"]
        out = HERE / "results" / f"{v}.{s}_{t}_{vd:g}.json"
        args = ["python3", "floor.py", "eval", v, "--bits", bits, "--params", ",".join(f"{k}={x!r}" for k, x in p.items()),
                "--temp", f"{t + 273.15}", "--seeds", "1,2", "--nseq", "48", "--json", str(out)]
        jobs.append((v, c, args))
env = dict(os.environ, OMP_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
log = open(HERE / "results" / "commands.txt", "a")


def run(j):
    v, c, a = j
    r = subprocess.run(a, cwd=M, env=env, capture_output=True, text=True)
    ok = r.returncode == 0
    log.write(f"# {v} {c} rc={r.returncode}\n(cd {M} && {' '.join(a)})\n"); log.flush()
    if not ok:
        log.write(r.stderr[-800:] + "\n"); log.flush()
    print(v, c, "OK" if ok else "FAIL " + r.stderr[-300:], r.stdout[:300].strip(), flush=True)
    return ok


with ThreadPoolExecutor(3) as ex:
    list(ex.map(run, jobs))
