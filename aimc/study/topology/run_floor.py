"""The floor runs of this directory, at most 3 at a time. Deciding runs: 192 sequences x 4 draws. Screens (48 x 1) only where the result is far from the gate. Commands -> results/commands.txt"""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
C = ["tt/27/1.8", "ss/-40/1.62", "ss/125/1.62", "fs/125/1.62"]
jobs = [("cp", "tt/27/1.8", "split")]                                                    # the copy of finalcheck must reproduce charge_pipe's reported row
jobs += [(s, c, "split") for s in ("base_sim", "s64c1", "s64", "d2s64c1") for c in C]
jobs += [(s, c, "off") for s in ("best_off", "best_off4", "best_off4c") for c in C]
jobs += [(s, c, "off", "48", "1") for s in ("base_sim", "s64c1", "d2s64c1") for c in C]
jobs = [j for j in jobs if not sys.argv[1:] or j[0] in sys.argv[1:]]
(HERE / "results/commands.txt").open("a").write("".join(f"cd {HERE} && python3 finalcheck.py {' '.join(j)}\n" for j in jobs))
def go(j):
    r = subprocess.run(["python3", "finalcheck.py", *j], cwd=HERE, capture_output=True, text=True)
    return j, r
with ThreadPoolExecutor(3) as ex:
    for j, r in ex.map(go, jobs):
        print(r.stdout.strip() if r.returncode == 0 else f"FAILED {j} rc {r.returncode} {r.stderr[-400:]}", flush=True)
