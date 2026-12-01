"""Design points beside the main one, 6 bit, 48 sequences, 2 tile seeds. python3 run_variants.py SCRATCH -> results/variants/
 a01 at L 0.5 um (best value A by area.py) at tt, ss/-40/1.62, ff/125/1.98; a09 with other read-device sizes and gm/Id (so that its result is not one design point)."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import derive as D
HERE = Path(__file__).resolve().parent; M = Path(sys.argv[1]) / "aimc/study/phase1"; OUT = HERE / "results/variants"; OUT.mkdir(exist_ok=True)
KITD = str(HERE.parents[1] / "flow/kit/sky130A")
jobs = []
R = D.main(KITD, 0.5)
for c in ("tt/27/1.8", "ss/-40/1.62", "ff/125/1.98"):
    jobs.append(("a01_xbar_tia", "L0.5", c, R["a01_xbar_tia"][c]))
for g in (4.0, 7.0, 10.0):
    for w, l in ((1.0, 0.5), (3.0, 1.0), (5.0, 2.0)):
        D.CHOICE.update(gmid_rd=g, w_rd=w, l_rd=l)
        jobs.append(("a09_gain_cell", f"g{g:g}_w{w:g}_l{l:g}", "tt/27/1.8", D.main(KITD)["a09_gain_cell"]["tt/27/1.8"]))


def run(j):
    v, tag, c, r = j
    o = OUT / f"{v}.{tag}.{c.replace('/', '_')}.json"
    a = ["python3", "floor.py", "eval", v, "--bits", "6", "--params", ",".join(f"{k}={float(x)!r}" for k, x in r["params"].items()), "--temp", str(float(c.split("/")[1]) + 273.15),
         "--seeds", "1,2", "--nseq", "48", "--json", str(o)]
    p = subprocess.run(a, cwd=M, env=dict(os.environ, OMP_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1"), capture_output=True, text=True)
    (OUT / "commands.txt").open("a").write(f"# {v} {tag} {c} rc={p.returncode}\n(cd {M} && {' '.join(a)})\n")
    (OUT / f"{v}.{tag}.params.json").write_text(json.dumps(r, indent=1) + "\n") if c.startswith("tt") else None
    print(v, tag, c, "OK" if p.returncode == 0 else "FAIL " + p.stderr[-300:], p.stdout.strip()[:200], flush=True)


with ThreadPoolExecutor(3) as ex:
    list(ex.map(run, jobs))
