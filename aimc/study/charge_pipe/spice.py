"""ngspice runner for this directory: single-section include (flow.section_text), one thread, work under $SCRATCH/p2_charge_pipe only."""
import hashlib, os, re, subprocess, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
AIMC = HERE.parents[1]
sys.path[:0] = [str(AIMC / "flow")]
import flow
SCR = Path("/tmp/claude-1000/-home-omare-Documents-Projects-Research-HT-AIMC/0a750a55-d20a-474a-8388-47784607e323/scratchpad/p2_charge_pipe")
LIB, _ = flow.models()
PDK = LIB.parents[2]
INI = (PDK / "libs.tech/ngspice/spinit").read_text().replace("num_threads=8", "num_threads=1")
N = "sky130_fd_pr__nfet_01v8"; NL = "sky130_fd_pr__nfet_01v8_lvt"; P = "sky130_fd_pr__pfet_01v8"; PL = "sky130_fd_pr__pfet_01v8_lvt"

def mos(name, d, g, s, b, dev, w, l=0.15):
    """kit subcircuit with drain/source area and perimeter of a two-contact device (card rules.sd_extension_end)."""
    n = int(np.ceil(w / 50))                                    # the kit models have no bin above 100 um: wide devices are explicit copies
    import geom
    e, w = geom.SD_EXT, w / n
    return "\n".join(f"x{name}{'' if n == 1 else f'_{k}'} {d} {g} {s} {b} {dev} w={w} l={l} nf=1 ad={w*e:.4f} as={w*e:.4f} pd={2*(w+e):.4f} ps={2*(w+e):.4f}" for k in range(n))

def run(name, corner, body):
    """Run one deck for one process section; returns the ngspice stdout. Deck text is kept."""
    d = SCR / name
    d.mkdir(parents=True, exist_ok=True)
    inc = SCR / "lib" / f"{corner}.spice"
    inc.parent.mkdir(exist_ok=True)
    txt = flow.section_text(LIB, corner)
    if not (inc.exists() and inc.read_text() == txt):
        inc.write_text(txt)
    deck = f"* {name} {corner}\n.option scale=1.0u\n.include {inc}\n.model swm sw vt=0.5 vh=0.1 ron=1 roff=1e12\n" + body
    (d / "deck.sp").write_text(deck)
    (d / ".spiceinit").write_text(INI)
    r = subprocess.run(["ngspice", "-b", "deck.sp"], cwd=d, capture_output=True, text=True, timeout=3600,
                       env={**os.environ, "HOME": str(d), "OMP_NUM_THREADS": "1"})
    (d / "log").write_text(r.stdout + r.stderr)
    bad = re.findall(r"(?i)singular matrix|stepping failed|too small|simulation\(s\) aborted|interrupted due to error|measure .*failed", r.stdout + r.stderr)
    assert not bad, (name, sorted(set(bad)))            # ngspice goes on from all-zero nodes, exit 0, after a failed operating point
    return r.stdout, d

def meas(out):
    """`meas` results: name = value (failed ones missing)."""
    return {k: float(v) for k, v in re.findall(r"^(\w+)\s*=\s*([-+0-9.eE]+)", out, re.M)}

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
