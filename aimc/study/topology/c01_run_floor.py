"""All c01 A floor runs of this directory (c01_floor.py), 3 at a time. Commands -> results/c01/commands.txt. Arguments: variant names to restrict."""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
C = ["tt/27/1.8", "ss/-40/1.62", "ss/125/1.62", "fs/125/1.62", "sf/125/1.62"]
jobs = [(v, c) for v in ("p1", "p0", "p3", "p2", "p4") for c in C] + [(v, c) for v in ("n12", "n15") for c in ("sf/125/1.62", "fs/125/1.62")] + [(v, c) for v in ("c_hn24p16", "c_hn40") for c in C]
jobs = [j for j in jobs if not sys.argv[1:] or j[0] in sys.argv[1:]]
(HERE / "results/c01/commands.txt").open("a").write("".join(f"cd {HERE} && python3 c01_floor.py {' '.join(j)}\n" for j in jobs))
def go(j):
    r = subprocess.run(["python3", "c01_floor.py", *j], cwd=HERE, capture_output=True, text=True)
    return j, r
with ThreadPoolExecutor(3) as ex:
    for j, r in ex.map(go, jobs):
        print(r.stdout.strip() if r.returncode == 0 else f"FAILED {j} rc {r.returncode} {r.stderr[-400:]}", flush=True)
