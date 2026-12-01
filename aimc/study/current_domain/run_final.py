"""Runs finalcheck_p2.py on the views near the bars (48-sequence D within 0.03 of 0.04/0.05), 3 at a time. python3 run_final.py SCRATCHDIR"""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
jobs = [(v, c) for v in ("a01_xbar_tia", "n02_pingpong", "n05_os_accum", "n06_abft") for c in ("tt/27/1.8", "ss/-40/1.62", "ff/125/1.98")]
jobs += [("n05_os_accum", "ss/125/1.62"), ("a03_xbar_cco", "tt/27/1.8"), ("a03_xbar_cco", "ss/-40/1.62")]
(HERE / "results" / "final").mkdir(exist_ok=True)
env = dict(__import__("os").environ, OMP_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")


def run(j):
    v, c = j
    out = HERE / "results" / "final" / f"{v}.{c.replace('/', '_')}.json"
    s, tt, vd = c.split("/")
    best = json.loads((HERE / "results" / f"{v}.{s}_{tt}_{vd}.json").read_text())["bits"]["6"]["best"]
    a = ["python3", str(HERE / "finalcheck_p2.py"), sys.argv[1], v, c, str(best["enc"]), str(out)]
    r = subprocess.run(a, capture_output=True, text=True, env=env)
    print(v, c, "OK" if r.returncode == 0 else "FAIL " + r.stderr[-400:], r.stdout.strip(), flush=True)
    (HERE / "results" / "final" / "commands.txt").open("a").write(f"{' '.join(a)}\n")


with ThreadPoolExecutor(3) as ex:
    list(ex.map(run, jobs))
