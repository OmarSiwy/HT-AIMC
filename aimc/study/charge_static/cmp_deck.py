"""StrongARM comparator decks on the kit (ngspice, one library section), my own measurement for t_cmp. Writes results/cmp.json.
  nix develop -c python3 cmp_deck.py            (about 10 runs at a time is kept to 2 processes)
Device sizes are CHOICE (see record.md). Section include: flow.section_text, as the brief asks.
"""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "flow"))
import flow
LIB = Path(os.environ["PDK_ROOT"]) / "sky130A/libs.tech/ngspice/sky130.lib.spice"
SCR = Path(os.environ.get("SCRATCH_CMP", tempfile.gettempdir()))
def deck_pin(corner, temp, vdd, win, cint, wt, wn, wp, cl, dv, vcm_frac=0.3):
    """PMOS-input StrongARM (mirror image: PMOS tail, input and cross-coupled pair on top, NMOS reset), because the column line sits at
    vcm_frac x VDD = 0.3 VDD where its lvt NMOS switches conduct. Cross-coupled NMOS lvt, every PMOS svt. Node x, y = drains of the input pair."""
    def n(nm, d, g, s, w): return f"{nm} {d} {g} {s} 0 sky130_fd_pr__nfet_01v8_lvt w={w} l=0.15 nf=1 ad={0.265*w:.4g} pd={2*w+0.53:.4g} as={0.265*w:.4g} ps={2*w+0.53:.4g}"
    def p(nm, d, g, s, w): return f"{nm} {d} {g} {s} vdd sky130_fd_pr__pfet_01v8 w={w} l=0.15 nf=1 ad={0.265*w:.4g} pd={2*w+0.53:.4g} as={0.265*w:.4g} ps={2*w+0.53:.4g}"
    L = ["* strongarm, pmos input", ".option scale=1.0u reltol=1e-5 vntol=1e-9 abstol=1e-14", flow.section_text(LIB, corner), f".temp {temp}",
         f"vdd vdd 0 {vdd}", f"vclk clk 0 pulse({vdd} 0 0.5n 20p 20p 25n 60n)",
         f"vcm cmn 0 {vdd * vcm_frac}", f"vd cmn inp {dv}", "vn inn cmn 0",
         p("xt", "t", "clk", "vdd", wt), p("xi1", "x", "inp", "t", win), p("xi2", "y", "inn", "t", win),
         p("xp1", "op", "on", "x", wp), p("xp2", "on", "op", "y", wp), n("xn1", "op", "on", "0", wn), n("xn2", "on", "op", "0", wn),
         n("xr1", "op", "clk", "0", wn), n("xr2", "on", "clk", "0", wn), n("xr3", "x", "clk", "0", wn), n("xr4", "y", "clk", "0", wn),
         f"cix x 0 {cint}", f"ciy y 0 {cint}", f"clo1 op 0 {cl}", f"clo2 on 0 {cl}"]
    return "\n".join(L) + """
.control
set noaskquit
set num_threads=1
tran 2p 20n
wrdata out.txt v(op) v(on) v(clk) v(x) v(y)
quit
.endc
.end
"""
def deck_nin(corner, temp, vdd, win, cint, wt, wn, wp, cl, dv, vcm_frac=0.9):
    """NMOS-input (lvt) StrongARM with the column line at vcm_frac x VDD = 0.9 VDD, where PMOS (hvt) line switches conduct."""
    def n(nm, d, g, s, w): return f"{nm} {d} {g} {s} 0 sky130_fd_pr__nfet_01v8_lvt w={w} l=0.15 nf=1 ad={0.265*w:.4g} pd={2*w+0.53:.4g} as={0.265*w:.4g} ps={2*w+0.53:.4g}"
    def p(nm, d, g, s, w): return f"{nm} {d} {g} {s} vdd sky130_fd_pr__pfet_01v8 w={w} l=0.15 nf=1 ad={0.265*w:.4g} pd={2*w+0.53:.4g} as={0.265*w:.4g} ps={2*w+0.53:.4g}"
    L = ["* strongarm, nmos input", ".option scale=1.0u reltol=1e-5 vntol=1e-9 abstol=1e-14", flow.section_text(LIB, corner), f".temp {temp}",
         f"vdd vdd 0 {vdd}", f"vclk clk 0 pulse(0 {vdd} 0.5n 20p 20p 25n 60n)",
         f"vcm cmn 0 {vdd * vcm_frac}", f"vd inp cmn {dv}", "vn inn cmn 0",
         n("xt", "t", "clk", "0", wt), n("xi1", "x", "inp", "t", win), n("xi2", "y", "inn", "t", win),
         n("xn1", "op", "on", "x", wn), n("xn2", "on", "op", "y", wn), p("xp1", "op", "on", "vdd", wp), p("xp2", "on", "op", "vdd", wp),
         p("xr1", "op", "clk", "vdd", wp), p("xr2", "on", "clk", "vdd", wp), p("xr3", "x", "clk", "vdd", wp), p("xr4", "y", "clk", "vdd", wp),
         f"cix x 0 {cint}", f"ciy y 0 {cint}", f"clo1 op 0 {cl}", f"clo2 on 0 {cl}"]
    return "\n".join(L) + """
.control
set noaskquit
set num_threads=1
tran 2p 20n
wrdata out.txt v(op) v(on) v(clk) v(x) v(y)
quit
.endc
.end
"""


def deck(kind="pin", **kw):
    return dict(pin=deck_pin, nin=deck_nin)[kind](**kw)


def run(name, text):
    d = SCR / name
    d.mkdir(parents=True, exist_ok=True)
    (d / "deck.sp").write_text(text)
    r = subprocess.run(["ngspice", "-b", "deck.sp"], cwd=d, capture_output=True, text=True, timeout=1500, env={**os.environ, "OMP_NUM_THREADS": "1"})
    (d / "log").write_text(r.stdout + r.stderr)
    return r.stdout
def decision(name, full=False, **kw):
    """Decision time: clk 50 % to |op-on| = VDD/2 (None if not reached in the 20 ns run)."""
    out = run(name, deck(**kw))
    d = SCR / name
    if not (d / "out.txt").exists():
        raise RuntimeError(f"{name}: no output; {out[-300:]}")
    t, op, on, clk = [], [], [], []
    for ln in (d / "out.txt").read_text().splitlines():
        f = [float(v) for v in ln.split()]
        t.append(f[0]); op.append(f[1]); on.append(f[3]); clk.append(f[5])
    v = kw["vdd"]
    def cross(y, lev):
        for a in range(1, len(y)):
            if (y[a - 1] - lev) * (y[a] - lev) <= 0 and y[a] != y[a - 1]:
                return t[a - 1] + (t[a] - t[a - 1]) * (lev - y[a - 1]) / (y[a] - y[a - 1])
    t0 = cross(clk, v / 2)
    t1 = cross([abs(a - b) for a, b in zip(op, on)], v / 2)
    if full:                                # integration phase of the 2 mV trace: slope of the input-pair drain leaving its reset rail, and the drop before the latch takes over
        hi = kw.get("kind", "pin") == "nin"
        x = [float(l.split()[7]) for l in (d / "out.txt").read_text().splitlines()]
        x = [v - q for q in x] if hi else x
        cm = [v - (a + b) / 2 if hi else (a + b) / 2 for a, b in zip(op, on)]
        on_ = [k for k in range(len(t)) if t[k] > t0]
        ta, tb = (next((t[k] for k in on_ if x[k] > f * v), None) for f in (0.1, 0.3))
        xe = next((x[k] for k in on_ if t[k] > t0 + 20e-12 and cm[k] > 0.05 * v), None)
        return dict(t=None if t1 is None or t1 < t0 else t1 - t0, dvdt=0.2 * v / (tb - ta) if ta and tb and tb > ta else None, dv_int=xe)
    return None if t1 is None or t1 < t0 else t1 - t0


def settle_deck(corner, temp, vdd, w, c, frac):
    """lvt NMOS pass switch (gate VDD) charging c from 0 to frac*VDD: the large step settle_time may not be used for."""
    lv = frac * vdd
    return "\n".join(["* settle", ".option scale=1.0u reltol=1e-5 vntol=1e-9 abstol=1e-15", flow.section_text(LIB, corner), f".temp {temp}",
        f"vd d 0 {lv}", f"vg g 0 pulse(0 {vdd} 1n 20p 20p 60n 120n)",
        f"xn d g o 0 sky130_fd_pr__nfet_01v8_lvt w={w} l=0.15 nf=1 ad={0.265*w:.4g} pd={2*w+0.53:.4g} as={0.265*w:.4g} ps={2*w+0.53:.4g}",
        f"cl o 0 {c}", ".ic v(o)=0",
        ".control\nset noaskquit\nset num_threads=1\ntran 2p 40n uic\nwrdata out.txt v(o) v(g)\nquit\n.endc\n.end\n"])

def settle(name, nbit=8, **kw):
    """Time from gate at VDD/2 until v(o) stays within frac*VDD*2^-(nbit+1) of its level."""
    run(name, settle_deck(**kw))
    t, o, g = [], [], []
    for ln in (SCR / name / "out.txt").read_text().splitlines():
        f = [float(x) for x in ln.split()]
        t.append(f[0]); o.append(f[1]); g.append(f[3])
    lv = kw["frac"] * kw["vdd"]
    t0 = next(a for a, b in zip(t, g) if b > kw["vdd"] / 2)
    bad = [a for a, b in zip(t, o) if a > t0 and abs(b - lv) > lv * 2 ** -(nbit + 1)]
    return None if not bad or bad[-1] >= t[-1] - 1e-11 else bad[-1] - t0
