"""Run study/phase1/floor.py eval on the derived parameters, 3 processes at most. Outputs results/<view>.<tag>.json (raw floor.py JSON), logs in results/logs/.
  nix develop -c python3 eval_run.py CORNER [CORNER ...]     corner = tt/27/1.8 etc. (a params.json corner key)"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
P = json.loads((HERE / "params.json").read_text())
os.environ["OMP_NUM_THREADS"] = "1"
def job(view, corner, bits="4,6,8", seeds="1,2", extra=None, tag=None, nseq=48, nr=None, key="views"):
    c, T, v = corner.split("/")
    prm = dict(P[key][view]["corners"][corner]["params"])
    prm = {k: x for k, x in prm.items() if k != "nbit"}        # nbit 8 is the view default
    prm.update(extra or {})
    kv = ",".join(f"{k}={x!r}" for k, x in prm.items())
    tag = tag or corner.replace("/", "_")
    out = HERE / "results" / f"{view}.{tag}.json"
    cmd = ["python3", str(HERE.parent / "phase1" / "floor.py"), "eval", view, "--bits", bits, "--params", kv, "--temp", str(float(T) + 273.15), "--seeds", seeds, "--nseq", str(nseq), "--json", str(out)] + (["--nr", str(nr)] if nr and nr != P["choices"]["nr"][view] else [])
    r = subprocess.run(cmd, cwd=HERE.parent / "phase1", capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    (HERE / "results" / "logs").mkdir(exist_ok=True)
    (HERE / "results" / "logs" / f"{view}.{tag}.log").write_text("CMD " + " ".join(cmd) + "\n" + r.stdout + r.stderr)
    return view, tag, r.returncode, r.stdout[-300:] if r.returncode == 0 else r.stderr[-500:]
if __name__ == "__main__":
    import itertools
    corners = [a for a in sys.argv[1:] if a != "B"]
    B = "B" in sys.argv[1:]
    jobs = [(v, c) for c in corners for v in ("c01_tall_seg", "c04_lora_border", "a05_cap_sram", "n07_cap_bp_pipe")] if not B else [(v, c) for c in corners for v in ("c01_tall_seg", "c04_lora_border")]
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(lambda a: job(*a, **({"key": "views_B", "tag": "B_" + a[1].replace("/", "_")} if B else {})), jobs):
            print(*r, sep=" | ", flush=True)
