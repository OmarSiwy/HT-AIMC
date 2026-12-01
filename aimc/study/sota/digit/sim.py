"""ngspice runner and device helper copied from study/topology/sim.py (scratch path changed; adapted there from charge_pipe/spice.py: same single-section include, same junction areas; work under my own scratch only)."""
import hashlib, json, os, re, subprocess, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
AIMC = HERE.parents[2]
sys.path[:0] = [str(AIMC / "flow")]
import flow, prim
SCR = Path("/tmp/claude-1000/-home-omare-Documents-Projects-Research-HT-AIMC/0a750a55-d20a-474a-8388-47784607e323/scratchpad/p3_digit")
KIT = AIMC / "flow/kit/sky130A"
CARD = json.load(open(KIT / "card.json"))
LIB, _ = flow.models()
INI = (LIB.parents[2] / "libs.tech/ngspice/spinit").read_text().replace("num_threads=8", "num_threads=1")
N = "sky130_fd_pr__nfet_01v8"; NL = "sky130_fd_pr__nfet_01v8_lvt"; P = "sky130_fd_pr__pfet_01v8"; PL = "sky130_fd_pr__pfet_01v8_lvt"
SD_EXT = CARD["rules"]["sd_extension_end"]["value"] if isinstance(CARD["rules"]["sd_extension_end"], dict) else CARD["rules"]["sd_extension_end"]
CORNERS = [("tt", 27, 1.8), ("ss", -40, 1.62), ("ss", 125, 1.62), ("fs", 125, 1.62)]
CT = {-40: "m40", 27: "27", 125: "125"}
ckey = lambda c: "%s/%d/%g" % c

def mos(name, d, g, s, b, dev, w, l=0.15):
    """kit subcircuit, drain/source area and perimeter of a two-contact device (card rules.sd_extension_end); > 50 um as explicit copies (kit bins)."""
    n = int(np.ceil(w / 50)); w = w / n
    return "\n".join(f"x{name}{'' if n == 1 else f'_{k}'} {d} {g} {s} {b} {dev} w={w:.5f} l={l} nf=1 ad={w*SD_EXT:.4f} as={w*SD_EXT:.4f} pd={2*(w+SD_EXT):.4f} ps={2*(w+SD_EXT):.4f}" for k in range(n))

def run(name, corner, body, timeout=3600, klu=True):
    """One deck, one process section; returns (stdout, directory). Refuses a run with a failed operating point or an aborted analysis."""
    d = SCR / "runs" / name
    d.mkdir(parents=True, exist_ok=True)
    inc = SCR / "lib" / f"{corner}.spice"
    inc.parent.mkdir(exist_ok=True)
    txt = flow.section_text(LIB, corner)
    if not (inc.exists() and inc.read_text() == txt):
        inc.write_text(txt)
    (d / "deck.sp").write_text(f"* {name} {corner}\n.option scale=1.0u\n.include {inc}\n" + body)
    (d / ".spiceinit").write_text(INI if klu else re.sub(r"(?im)^\s*option\s+klu.*$", "", INI))        # ngspice 45: .noise is not supported with the KLU solver
    r = subprocess.run(["ngspice", "-b", "deck.sp"], cwd=d, capture_output=True, text=True, timeout=timeout, env={**os.environ, "HOME": str(d), "OMP_NUM_THREADS": "1"})
    (d / "log").write_text(r.stdout + r.stderr)
    bad = re.findall(r"(?i)singular matrix|stepping failed|too small|simulation\(s\) aborted|interrupted due to error|measure .*failed|no such vector|fatal|unknown subckt", r.stdout + r.stderr)
    assert not bad and r.returncode == 0, (name, r.returncode, sorted(set(bad)))
    return r.stdout, d

def meas(out):
    return {k.lower(): float(v) for k, v in re.findall(r"^(\w+)\s*=\s*([-+0-9.eE]+)", out, re.M)}

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
