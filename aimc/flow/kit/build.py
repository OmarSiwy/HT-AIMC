"""Build the sky130 kit card from empty: python3 aimc/flow/kit/build.py   (inside `nix develop`)

Writes flow/kit/sky130A/{*.glut, card.json, decks/*.sp}. Raw simulator output stays in $TMPDIR.
Every number is a simulation (deck saved under decks/) or a kit file and line; nothing is typed but
the choices marked CHOICE (sizes swept, inverter ratio).
Steps can be run alone for development (they merge into card.json): build.py gluts|fet|logic|mc|passive|wire|rules|check
"""
import json, math, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
os.environ.setdefault("XDG_CACHE_HOME", str(Path(tempfile.gettempdir()) / "htaimc-cache"))
import gmidw, sprack
from gmidw import Lut, raw

HERE = Path(__file__).resolve().parent
KIT = Path(os.environ.get("KIT_OUT") or HERE / "sky130A")
DECKS = KIT / "decks"
PDK = Path(os.environ["PDK_ROOT"]) / "sky130A"
LIB = PDK / "libs.tech/ngspice/sky130.lib.spice"
TECH = PDK / "libs.tech/magic/sky130A.tech"
TMP = Path(os.environ.get("KIT_TMP") or tempfile.mkdtemp(prefix="kit_"))
JOBS = int(os.environ.get("KIT_JOBS", 2))
K = 1.380649e-23

DEV = {"nfet_01v8": "n", "pfet_01v8": "p", "nfet_01v8_lvt": "n", "pfet_01v8_lvt": "p", "pfet_01v8_hvt": "p"}
CORNERS = ["tt", "ff", "ss", "sf", "fs"]
TEMPS = [-40, 27, 125]
TN = {-40: "m40", 27: "27", 125: "125"}
VDDS = [1.62, 1.8, 1.98]
KITL = "lib sky130.lib.spice section {}"
VDSW = 1e-3                                         # V_DS of the switch measurement; 10 mV read 7 % high at ss/-40 C/1.62 V, node at 0.65 V (measured both ways)
NSIG = 72                                          # CHOICE: switch signal-level steps (18 was too coarse near mid-rail)
INSTANCE = "sky130_fd_pr__"


# ---------- kit helpers ----------
_tech = TECH.read_text().splitlines()


def rule(pat, n=1):
    """First magic-tech line (comment-free) matching regex `pat`; returns (match, 'file:line')."""
    for i, line in enumerate(_tech, 1):
        if not line.lstrip().startswith("#"):
            m = re.search(pat, line)
            if m:
                n -= 1
                if n == 0:
                    return m, f"libs.tech/magic/sky130A.tech:{i}"
    raise SystemExit(f"magic tech rule not found: {pat}")


def um(pat):
    """First captured number of a tech rule, nm -> um."""
    return int(rule(pat)[0][1]) / 1000


LM_STD, LM_PLVT = um(r"width allpoly,polyfill (\d+)"), um(r"width pfetlvt (\d+)")
LM = lambda d: LM_PLVT if d == "pfet_01v8_lvt" else LM_STD
WMIN = um(r"edge4way \*poly allfetsstd (\d+)")


def V(value, unit, source, **kw):
    return {"value": value, "unit": unit, "source": source, **kw}


def deckpath(name):
    return f"flow/kit/sky130A/decks/{name}.sp"


COUNTS = {}


def expect(stage, what, got, want):
    """Counted items of a stage, stored in card.counts. A short sweep stops the build and can never become a card value."""
    COUNTS.setdefault(stage, {})[what] = {"got": got, "want": want}
    if got != want:
        raise RuntimeError(f"stage {stage}: {what}: got {got}, expected {want}")


def ngspice(name, deck, seed=None, klu=True):
    """Write the deck (kept in decks/), run `ngspice -b`, return its working directory."""
    DECKS.mkdir(parents=True, exist_ok=True)
    if seed is not None:                               # the only form ngspice-45 honours; see caveats()
        first, rest = deck.split("\n", 1)
        deck = f"{first}\n.option seed={seed}\n{rest}"
    (DECKS / f"{name}.sp").write_text(deck.replace(str(PDK), "$PDK_ROOT/sky130A"))   # kit path stays symbolic in the kept copy
    d = TMP / name
    if (d / "ok").exists() and (d / "deck.sp").read_text() == deck and (d / "ok").read_text() == str(seed):   # only with KIT_TMP set: same deck, same result
        return d
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    (d / "deck.sp").write_text(deck)
    ini = (PDK / "libs.tech/ngspice/spinit").read_text().replace("num_threads=8", "num_threads=1")
    if not klu:                                        # ngspice-45 has no .noise with KLU
        ini = ini.replace("option klu", "* option klu")
    (d / ".spiceinit").write_text(ini)
    r = subprocess.run(["ngspice", "-b", "deck.sp"], cwd=d, capture_output=True, text=True, timeout=3600)
    (d / "log").write_text(r.stdout + r.stderr)
    if r.returncode < 0:
        raise RuntimeError(f"{name}: ngspice killed by signal {-r.returncode}")
    text = r.stdout + r.stderr
    bad = [l for l in text.splitlines() if re.search(r"^Error|too many args|Timestep too small|aborted|unknown subckt|singular matrix", l)
           and "incomplete or empty netlist" not in l]        # printed by -b after a .control-only deck
    if bad:
        raise RuntimeError(f"{name}: {bad[:3]} (log {d/'log'})")
    (d / "ok").write_text(str(seed))
    return d


def rd(d, f):
    return raw.read((d / f).read_bytes())[0]


def vec(p, name):
    return np.array(p.vector(name))


def head(title, section):
    return [f"* {title}", ".option scale=1.0u", f'.lib "{LIB}" {section}']


def inst(d):
    return INSTANCE + d


def tn(t):
    return TN[t]


# ---------- 1. gm/ID tables ----------
def lengths(d):
    grid = [0.18, 0.25, 0.35, 0.5, 0.7, 1.0, 1.5, 2.0]
    return [LM(d)] + [x for x in grid if x > LM(d) + 1e-9]


def check_gluts():
    """Every device x corner x temperature table is on disk, with the full grid, the right provenance and no zero or non-finite rows."""
    ok = 0
    for d in DEV:
        for c in CORNERS:
            for t in TEMPS:
                f = KIT / f"{d}.{c}.{TN[t]}.glut"
                if not f.exists():
                    raise RuntimeError(f"stage gluts: {f.name} missing")
                u = Lut.load(f)
                dims = (len(u.l), len(u.vds), len(u.vgs))
                if dims != (len(lengths(d)), 12, 73):
                    raise RuntimeError(f"stage gluts: {f.name} grid {dims}")
                if not (u.provenance.startswith(f"sky130A {c}, {t} C, ") and u.provenance.endswith(INSTANCE + d)):
                    raise RuntimeError(f"stage gluts: {f.name} provenance {u.provenance}")
                ok += 1
    expect("gluts", "tables", ok, len(DEV) * len(CORNERS) * len(TEMPS))
    expect("gluts", "table files in directory", len(list(KIT.glob("*.glut"))), len(DEV) * len(CORNERS) * len(TEMPS))


def gluts():
    KIT.mkdir(parents=True, exist_ok=True)

    def one(a):
        c, t, d = a
        pdk = sprack.PDK("sky130A", corner=c)
        lut = gmidw.characterize(pdk, [pdk.devices[INSTANCE + d]], temp=float(t),
                                 lengths=[l * 1e-6 for l in lengths(d)], cache_dir=False, jobs=1)[d]
        lut.save(KIT / f"{d}.{c}.{TN[t]}.glut")
    jobs = [(c, t, d) for c in CORNERS for t in TEMPS for d in DEV]
    with ThreadPoolExecutor(JOBS) as ex:
        list(ex.map(one, jobs))
    check_gluts()
    files = {d: {c: {TN[t]: f"{d}.{c}.{TN[t]}.glut" for t in TEMPS} for c in CORNERS} for d in DEV}
    return {"tables": V(files, "file", "gmidw.characterize (ngspice BSIM4 OP values), W=1 um, body at source, "
            f"L per device {sorted(set(x for d in DEV for x in lengths(d)))} um, 73 VGS x 12 VDS points",
            lengths_um={d: lengths(d) for d in DEV},
            note="cgg_w in the tables is the INTRINSIC gate cap: it leaves out gate-drain/source overlap. "
                 "Use switch.*.caps and fT = gm/(2 pi (Cgg_w + Cov_w)). See card.caps_note.")}


# ---------- 2. switch, caps, gamma (per corner) ----------
def grp(l):
    return " ".join(l)


def fet(corner):
    name = f"fet_{corner}"
    L = head(f"switch R and device capacitances, {corner}", corner)
    L += ["* shared nodes: s signal node, g gate, b bulk; each device has its own 1 mV drain source (small against kT/q, so weak inversion is not distorted)",
          "vs s 0 0", "vgn gn 0 1.8", "vgp gp 0 0", "vbp bp 0 1.8"]
    sw, gid = [], []
    for d, pol in DEV.items():
        for w in (1.0, WMIN, 5.0):
            k = f"{d}_{w:g}".replace(".", "p")
            if pol == "n":
                L.append(f"vd_{k} d_{k} s {VDSW:g}")
                L.append(f"x_{k} d_{k} gn s 0 {inst(d)} w={w:g} l={LM(d):g} nf=1")
            else:
                L.append(f"vd_{k} d_{k} s {VDSW:g}")
                L.append(f"x_{k} d_{k} gp s bp {inst(d)} w={w:g} l={LM(d):g} nf=1")
            sw.append(f"i(vd_{k})")
        L.append(f"vl_{d} dl_{d} {'0' if pol=='n' else 'bp'} {'1.8' if pol=='n' else '-1.8'}")
        # leak device: gate off, full VDS
        if pol == "n":
            L.append(f"xl_{d} dl_{d} 0 0 0 {inst(d)} w=1 l={LM(d):g} nf=1")
        else:
            L.append(f"xl_{d} dl_{d} bp bp bp {inst(d)} w=1 l={LM(d):g} nf=1")
        gid.append(f"i(vl_{d})")
    # AC capacitance: f = 1 MHz, gate drive ac=1 (all gates of one test) or drain drive ac=1
    L += ["vgxn gxn 0 1.8", "vgxp gxp 0 -1.8", "vxn xn 0 0", "vxp xp 0 0"]
    acv = []
    for d, pol in DEV.items():
        lm, sg = LM(d), 1 if pol == "n" else -1
        gx, xx = ("gxn", "xn") if pol == "n" else ("gxp", "xp")
        L.append(f"vgon_{d} gon_{d} {gx} 0 ac 1")                      # gate on, S=D=B=0
        L.append(f"xgon_{d} 0 gon_{d} 0 0 {inst(d)} w=1 l={lm:g} nf=1")
        L.append(f"vgoff_{d} goff_{d} 0 0 ac 1")
        L.append(f"xgoff_{d} 0 goff_{d} 0 0 {inst(d)} w=1 l={lm:g} nf=1")
        acv += [f"i(vgon_{d})", f"i(vgoff_{d})"]
        for j, (ad, pd) in enumerate(((0.3, 2.6), (0.6, 2.6), (0.3, 3.2))):
            L.append(f"vdd{j}_{d} dd{j}_{d} {xx} 0 ac 1")
            L.append(f"xd{j}_{d} dd{j}_{d} gd{j}_{d} 0 0 {inst(d)} w=1 l={lm:g} nf=1 ad={ad} pd={pd} as={ad} ps={pd}")
            L.append(f"vgd{j}_{d} gd{j}_{d} 0 0")
            acv += [f"i(vdd{j}_{d})", f"i(vgd{j}_{d})"]
    saves = sw + gid + acv
    L += [".control", "save all " + " ".join(f"@m.xgon_{d}.m{inst(d)}[cgg]" for d in DEV)]
    for t in TEMPS:
        for v in VDDS:
            L += [f"option temp={t}", f"alter vgn dc={v}", f"alter vbp dc={v}", f"dc vs 0 {v} {v/NSIG:.10g}",
                  f"write sw_{tn(t)}_{v}.raw " + " ".join(sw)]
            # leakage: node bp = VDD; leak nets vl track VDD
            for d, pol in DEV.items():
                L.append(f"alter vl_{d} dc={v if pol=='n' else -v}")
            L += ["op", f"write leak_{tn(t)}_{v}.raw " + " ".join(gid)]
    L += ["option temp=27", "alter vbp dc=1.8", "op"]
    L += [f"print @m.xgon_{d}.m{inst(d)}[cgg]" for d in DEV]
    for db in (0.0, 0.9, 1.8):
        L += [f"alter vxn dc={db}", f"alter vxp dc={-db}", "ac lin 1 1meg 1meg",
              f"write ac_{db:g}.raw " + " ".join(acv)]
    L += [".endc", ".end"]
    d = ngspice(name, "\n".join(L) + "\n")
    out = {"switch": {}, "caps": {}, "leak": {}}
    for dev, pol in DEV.items():
        rw = {}
        for t in TEMPS:
            rw[TN[t]] = {}
            for v in VDDS:
                p = rd(d, f"sw_{tn(t)}_{v}.raw")
                vs = vec(p, "v(v-sweep)")
                r = {}
                for w in (1.0, WMIN, 5.0):
                    k = f"{dev}_{w:g}".replace(".", "p")
                    r[f"{w:g}"] = [float(f"{VDSW / abs(i) * w:.5g}") for i in vec(p, f"i(vd_{k})")]
                rw[TN[t]][str(v)] = r
        out["switch"][dev] = rw
        lk = {}
        for t in TEMPS:
            lk[TN[t]] = {str(v): float(abs(rd(d, f"leak_{tn(t)}_{v}.raw").vector(f"i(vl_{dev})")[0])) for v in VDDS}
        out["leak"][dev] = lk
        # caps from the 3 ac runs (bias 0,0.9,1.8)
        cb = {}
        for db in (0.0, 0.9, 1.8):
            p = rd(d, f"ac_{db:g}.raw")
            C = lambda n: abs(vec(p, f"i({n})")[0].imag) / (2 * math.pi * 1e6)
            con, coff = C(f"vgon_{dev}"), C(f"vgoff_{dev}")
            dd = [C(f"vdd{j}_{dev}") for j in range(3)]
            gd = [C(f"vgd{j}_{dev}") for j in range(3)]
            cj = (dd[1] - dd[0]) / 0.3          # fF per um^2 of drain area (ad +0.3)
            cjsw = (dd[2] - dd[0]) / 0.6        # per um of drain perimeter (pd +0.6)
            fixed = dd[0] - cj * 0.3 - cjsw * 2.6
            cb[f"{db:g}"] = {"cgg_on_w": con, "cgg_off_w": coff, "cgd_off_w": gd[0], "cj_area": cj,
                             "cj_perim": cjsw, "c_drain_fixed_w": fixed}
        ci = abs(float(re.search(rf"^@m\.xgon_{dev}\.m{inst(dev)}\[cgg\] = (\S+)", (d / "log").read_text(), re.M)[1]))
        cb["cgg_on_intrinsic_w"] = ci                      # what a .glut cgg holds
        cb["cov_w"] = cb["0"]["cgg_on_w"] - ci             # what it leaves out: both overlaps + fringe, F per um
        out["caps"][dev] = cb
    return out


def gamma():
    """Thermal-noise coefficient gamma = S_id/(4 k T gm) at 10 GHz, vds 0.9, gm/Id 10, tt 27C."""
    name = "gamma_tt"
    L = head("gamma from .noise at 10 GHz", "tt") + []
    runs = []
    for d, pol in DEV.items():
        for l in (LM(d), 0.5):
            lut = Lut.load(KIT / f"{d}.tt.27.glut")
            try:
                vg = lut.point(gm_id=10, l=l * 1e-6).vgs
            except gmidw.Miss as e:
                raise RuntimeError(f"gamma: {d} L={l} has no gm/Id 10 ({e.kind})") from None
            runs.append((d, l, pol, vg))
    for i, (d, l, pol, vg) in enumerate(runs):
        s = 1 if pol == "n" else -1
        L += [f"vg{i} g{i} 0 dc {s*vg:.6g} ac 1", f"vd{i} d{i} 0 dc {s*0.9}", f"hh{i} o{i} 0 vd{i} 1",
              f"rl{i} o{i} 0 1meg", f"x{i} d{i} g{i} 0 0 {inst(d)} w=1 l={l:g} nf=1"]
    L += [".control", "op"]
    for i, (d, l, pol, vg) in enumerate(runs):
        m = f"@m.x{i}.m{inst(d)}"
        L += [f"print {m}[gm] {m}[id]"]
    for i, (d, l, pol, vg) in enumerate(runs):
        L += [f"noise v(o{i}) vg{i} lin 1 {f} {f}" for f in ("1g", "10g", "100g")]
        L += [f"print noise{3*i+j}.onoise_spectrum" for j in (1, 2, 3)]
    L += [".endc", ".end"]
    d = ngspice(name, "\n".join(L) + "\n", klu=False)
    log = (d / "log").read_text()
    gms = re.findall(r"\[gm\] = (\S+)", log)
    ids = re.findall(r"\[id\] = (\S+)", log)
    sn = re.findall(r"onoise_spectrum = (\S+)", log)
    expect("gamma", "device x length points", len(runs), 2 * len(DEV))
    expect("gamma", "noise values (3 frequencies each)", len(sn), 3 * len(runs))
    expect("gamma", "gm values", len(gms), len(runs))
    res = {}
    for i, (dev, l, pol, vg) in enumerate(runs):
        gm, idc = abs(float(gms[i])), abs(float(ids[i]))
        g = [float(x) ** 2 / (4 * K * 300.15 * gm) for x in sn[3 * i:3 * i + 3]]
        lo = min(g)                                    # thermal floor: the smallest of the three; a 1/f excess only shows at 1 GHz
        res.setdefault(dev, {})[f"{l:g}"] = {"gamma": lo, "gamma_at_1G_10G_100G": g,
                                             "flicker_corner_Hz": (g[0] / lo - 1) * 1e9 if g[0] > 1.02 * lo else None, "gm_S": gm, "id_A": idc,
                                             "vgs": vg}
    return res


# ---------- 3. logic: inverters and latches ----------
TLATCH = 40e-9                                     # CHOICE: long enough for the slowest corner to pass 30 mV; checked below
FLAV = {"svt": ("nfet_01v8", "pfet_01v8"), "hd": ("nfet_01v8", "pfet_01v8_hvt"),
        "lvt": ("nfet_01v8_lvt", "pfet_01v8")}
WN, WP = WMIN, 2 * WMIN                             # CHOICE: minimum nfet, P:N = 2
SDX = None


def sd_ext():
    """Contacted source/drain extension past the gate, um: contact-gate space + licon + diffusion overhang."""
    a = float(rule(r"spacing ndc,pdc nfet,nfetlvt,pfet,pfethvt,pfetlvt,pfetmvt (\d+)")[0][1]) / 1000
    b = float(rule(r"width ndc/li (\d+)")[0][1]) / 1000
    c = float(rule(r"surround ndc/a \*ndiff,nfet,scnfet,scnfetlvt,npd,npass,nfetlvt,rnd (\d+) absence")[0][1]) / 1000
    return a + b + c


def inv_sub(f, wn=WN, wp=WP, name=None):
    nd, pd = FLAV[f]
    e = sd_ext()
    n = name or f"inv_{f}"
    return [f".subckt {n} in out vdd vss",
            f"xn out in vss vss {inst(nd)} w={wn:g} l={LM(nd):g} nf=1 ad={wn*e:.6g} pd={2*(e+wn):.6g} as={wn*e:.6g} ps={2*(e+wn):.6g}",
            f"xp out in vdd vdd {inst(pd)} w={wp:g} l={LM(pd):g} nf=1 ad={wp*e:.6g} pd={2*(e+wp):.6g} as={wp*e:.6g} ps={2*(e+wp):.6g}",
            ".ends"]


def latch_netlist(tag, f, cl, w=(None, None), sub=None, vdd="vddl"):
    """Cross-coupled inverter pair with a switch that shorts the nodes until 2 ns; kick 0.2 mV."""
    inv = sub or f"inv_{f}"
    return [f"xla_{tag} a_{tag} b_{tag} {vdd} 0 {inv}", f"xlb_{tag} b_{tag} a_{tag} {vdd} 0 {inv}",
            f"sl_{tag} a_{tag} n_{tag} ctl 0 swm", f"vk_{tag} n_{tag} b_{tag} 0.2m"] + \
        ([f"cla_{tag} a_{tag} 0 {cl}", f"clb_{tag} b_{tag} 0 {cl}"] if cl else [])


def xing(t, y, lev, t0=0, rise=None):
    """Time after t0 where y crosses lev (rise True/False/any), linear interpolation."""
    for i in range(1, len(t)):
        if t[i] <= t0:
            continue
        a, b = y[i - 1] - lev, y[i] - lev
        if a * b <= 0 and a != b and (rise is None or (b > a) == rise):
            return t[i - 1] + (t[i] - t[i - 1]) * a / (a - b)
    return float("nan")


def logic(corner):
    L = head(f"inverter FO2/FO4 chains, Cin, latches, {corner}", corner)
    L += [".model swm sw vt=0.5 vh=0.1 ron=1 roff=1e12", ".param dummy=1",
          "vpin pin 0 pulse(0 1 2n 20p 20p 9.98n 20n)",
          "vdd vdd 0 1.8",
          "bdrv din 0 v=v(pin)*v(vdd)"]
    saves = []
    for f in FLAV:
        L += inv_sub(f)
        for h in (4, 2):
            prev = "din"
            for k in range(4):                    # explicit copies, not m=: see caveats() (nested m= is dropped)
                sup = "vdd"
                if k == 2:
                    L.append(f"vd2_{f}{h} vdd2_{f}{h} 0 1.8")
                    sup = f"vdd2_{f}{h}"
                L += [f"x{f}{h}_{k}_{i} {prev} n{f}{h}_{k} {sup} 0 inv_{f}" for i in range(h ** k)]
                prev = f"n{f}{h}_{k}"
            saves += [f"n{f}{h}_1", f"n{f}{h}_2", f"i(vd2_{f}{h})"]
        # Cin: min inverter with fan-out 4 load, driven from the ideal ramp through an ammeter
        L += [f"vci_{f} din ci_{f} 0", f"xci_{f} ci_{f} co_{f} vdd 0 inv_{f}", *[f"xcl_{f}_{i} co_{f} cl_{f} vdd 0 inv_{f}" for i in range(4)]]
        saves += [f"i(vci_{f})", f"co_{f}"]
    L += [".control", "save all"]
    for t in TEMPS:
        for v in VDDS:
            L += [f"option temp={t}"]
            L += [f"alter vdd dc={v}"] + [f"alter vd2_{f}{h} dc={v}" for f in FLAV for h in (4, 2)]
            L += ["tran 2p 24n", f"write tr_{tn(t)}_{v}.raw " + " ".join(saves)]
    L += [".endc", ".end"]
    d = ngspice(f"logic_{corner}", "\n".join(L) + "\n")
    # latches, own deck: released at 2 ns
    L2 = head(f"cross-coupled latches, {corner}", corner)
    L2 += [".model swm sw vt=0.5 vh=0.1 ron=1 roff=1e9", "vctl ctl 0 pulse(1 0 2n 1p 1p 80n 160n)", "vddl vddl 0 1.8"]
    sv2 = []
    for f in FLAV:
        L2 += inv_sub(f)
        for c, cl in (("0", 0), ("2", "2f")):
            L2 += latch_netlist(f"{f}_{c}", f, cl)
            sv2 += [f"v(a_{f}_{c})", f"v(b_{f}_{c})"]
    L2 += [".control", "save " + " ".join(sv2)]
    for t in TEMPS:
        for v in VDDS:
            L2 += [f"option temp={t}", f"alter vddl dc={v}", f"tran 2p {TLATCH:g}", f"write la_{tn(t)}_{v}.raw " + " ".join(sv2)]
    L2 += [".endc", ".end"]
    dl = ngspice(f"latch_{corner}", "\n".join(L2) + "\n")
    out = {}
    for t in TEMPS:
        for v in VDDS:
            p = rd(d, f"tr_{tn(t)}_{v}.raw")
            tt = np.array(p.vector("time"))
            assert tt[-1] > 23.9e-9, f"logic_{corner} {t} {v}: tran stopped at {tt[-1]}"
            pl = rd(dl, f"la_{tn(t)}_{v}.raw")
            tl = np.array(pl.vector("time"))
            assert tl[-1] > 0.999 * TLATCH, f"latch_{corner} {t} {v}: tran stopped at {tl[-1]}"
            row = {}
            for f in FLAV:
                q = {}
                for h in (4, 2):
                    # DUT is stage 2 (x h^2); input n1 -> output n2
                    y1, y2 = vec(p, f"v(n{f}{h}_1)"), vec(p, f"v(n{f}{h}_2)")
                    lev = v / 2
                    # rising input at n1? n1 is inverted input (din 0->1 gives n1 falling)
                    f1 = xing(tt, y1, lev, 1.9e-9, rise=False)
                    f2 = xing(tt, y2, lev, f1, rise=True)
                    r1 = xing(tt, y1, lev, 12e-9, rise=True)
                    r2 = xing(tt, y2, lev, r1, rise=False)
                    q[h] = 0.5 * ((f2 - f1) + (r2 - r1))
                    if h == 4:
                        i2 = -vec(p, f"i(vd2_{f}{h})")
                        w = (tt > 1.9e-9) & (tt < 21.9e-9)
                        E = np.trapezoid(i2[w] * v, tt[w]) / 16      # per min inverter per full cycle (2 transitions), 16 copies of the DUT
                        q["E_fo4_cycle"] = float(E)
                q["tp_fo4"] = float(q.pop(4)); q["tp_fo2"] = float(q.pop(2))
                ci = vec(p, f"i(vci_{f})")
                w = (tt > 1.9e-9) & (tt < 2.5e-9)
                Qr = abs(np.trapezoid(ci[w], tt[w]))
                w = (tt > 11.9e-9) & (tt < 12.5e-9)
                Qf = abs(np.trapezoid(ci[w], tt[w]))
                q["cin_F"] = float(0.5 * (Qr + Qf) / v)
                taus = []
                for c in ("0", "2"):
                    dv = np.abs(vec(pl, f"v(a_{f}_{c})") - vec(pl, f"v(b_{f}_{c})"))
                    assert dv.max() > 30e-3, f"latch_{corner} {t} {v} {f}_{c}: only reached {dv.max():.3g} V, fit window not spanned"
                    s = np.where((tl > 2.005e-9) & (dv > 1e-3) & (dv < 30e-3))[0]
                    s = s[:np.argmax(np.diff(s) > 1) + 1] if (np.diff(s) > 1).any() else s      # first crossing only
                    if len(s) < 4:
                        taus.append(float("nan"))
                    else:
                        q[f"tau_fit_points_cl{c}"] = int(len(s))
                        k = np.polyfit(tl[s], np.log(dv[s]), 1)[0]
                        taus.append(float(1 / k))
                q["tau0"] = taus[0]
                q["tau_cl2fF"] = taus[1]
                if taus[1] > taus[0]:
                    g = 2e-15 / (taus[1] - taus[0])          # tau = (C0 + CL)/G
                    q["latch_G_S"] = g
                    q["latch_C0_F"] = g * taus[0]
                row[f] = q
            out.setdefault(tn(t), {})[str(v)] = row
    return out


# ---------- 4. mismatch MC ----------
SIZES = {d: [(WMIN, LM(d)), (1.0, LM(d)), (3.0, LM(d)), (1.0, 0.5), (2.0, 1.0), (5.0, 2.0)] for d in DEV}
NMC = 200


def mc(dev, seed=101, corner="tt_mm"):
    pol = DEV[dev]
    s = 1 if pol == "n" else -1
    L = head(f"mismatch MC {dev}", corner)
    L += ["vg g 0 0", f"vd d 0 {0.9*s}"]
    sv = []
    names = []
    for i, (w, l) in enumerate(SIZES[dev]):
        for k in range(NMC):
            n = f"x{i}_{k}"
            names.append(n)
            L.append(f"{n} d g 0 0 {inst(dev)} w={w:g} l={l:g} nf=1")
            sv += [f"@m.{n}.m{inst(dev)}[id]", f"@m.{n}.m{inst(dev)}[gm]"]
    L += [".control"] + ["save " + " ".join(sv[i:i + 100]) for i in range(0, len(sv), 100)]
    L += [f"dc vg 0 {1.8*s} {0.02*s}", "write mc.raw", ".endc", ".end"]
    d = ngspice(f"mc_{dev}", "\n".join(L) + "\n", seed=seed)
    p = rd(d, "mc.raw")
    vg = np.abs(np.array(p.vector("v(v-sweep)")))
    out = {"sizes": {}}
    for i, (w, l) in enumerate(SIZES[dev]):
        ID = np.abs(np.array([p.vector(f"i(@m.x{i}_{k}.m{inst(dev)}[id])") for k in range(NMC)]))
        GM = np.abs(np.array([p.vector(f"@m.x{i}_{k}.m{inst(dev)}[gm]") for k in range(NMC)]))
        expect(f"mc_{dev}", f"{w:g}x{l:g} samples x VGS points", list(ID.shape), [NMC, 91])
        expect(f"mc_{dev}", f"{w:g}x{l:g} distinct samples", len({tuple(r) for r in ID[:, 40:].tolist()}), NMC)
        gmid = (GM / np.maximum(ID, 1e-30)).mean(0)
        dI = np.log(ID).std(0, ddof=1)
        # each device: ln(I_k/I_mean) = -(gm/Id) dVT_k + dbeta_k over strong inversion; least squares per device, then spread
        d_ = np.log(ID) - np.log(ID).mean(0)
        def split(lo, hi):
            ok = (gmid > lo) & (gmid < hi) & (ID.mean(0) > 1e-9)
            A = np.stack([-gmid[ok], np.ones(ok.sum())], 1)
            if ok.sum() < 5:
                raise RuntimeError(f"mc_{dev} {w}x{l}: only {ok.sum()} VGS points in the gm/Id window")
            x, *_ = np.linalg.lstsq(A, d_[:, ok].T, rcond=None)
            r = d_[:, ok].T - A @ x
            return x[0].std(ddof=1), x[1].std(ddof=1), float(np.corrcoef(x)[0, 1]), float(np.sqrt((r ** 2).mean() / (d_[:, ok] ** 2).mean()))
        svt, sb, rho, res = split(2, 10)
        svt2, sb2, _, res2 = split(2, 6)                   # second window: how much the answer depends on the choice
        # gate-referred VT spread at a fixed current ~ constant-current VT, via each device's own gm
        g = {}
        for gt in (5, 10, 15, 20):
            ii = np.argmin(abs(gmid - gt)) if gmid.max() > gt else None
            if ii is not None:
                # delta VGS at fixed I ~ dI/I / (gm/Id) for each sample
                g[str(gt)] = float(dI[ii] / gmid[ii] * math.sqrt(w * l))
        rt = math.sqrt(w * l)
        npt = int(((gmid > 2) & (gmid < 10) & (ID.mean(0) > 1e-9)).sum())
        out["sizes"][f"{w:g}x{l:g}"] = {"w_um": w, "l_um": l, "n": int(ID.shape[0]), "fit_points": npt, "sigma_vt_single_V": float(svt), "sigma_beta_single": float(sb),
                                        "avt_single_Vum": float(svt * rt), "abeta_single_um": float(sb * rt), "corr_vt_beta": rho,
                                        "fit_rms_rel_residual": res, "window_gmid": [2, 10],
                                        "alt_window_2_6": {"avt_single_Vum": float(svt2 * rt), "abeta_single_um": float(sb2 * rt), "residual": res2},
                                        "sigma_vgs_at_gmid_Vum": g, "stat_err_rel": 1 / math.sqrt(2 * (NMC - 1))}
    # area fit over all sizes: sigma_vt^2 = AVT^2/(WL)
    expect(f"mc_{dev}", "sizes", len(out["sizes"]), len(SIZES[dev]))
    out["fit_sizes"], out["fit_samples_total"] = len(out["sizes"]), sum(z["n"] for z in out["sizes"].values())
    sz = out["sizes"].values()
    x = np.array([1 / (z["w_um"] * z["l_um"]) for z in sz])
    sv2 = np.array([z["sigma_vt_single_V"] ** 2 for z in sz])
    a = float((x @ sv2) / (x @ x))
    out["avt_single_fit_Vum"] = math.sqrt(a)
    out["avt_pair_fit_Vum"] = math.sqrt(2 * a)
    out["avt_fit_max_rel_residual"] = float(max(abs(np.sqrt(sv2) / np.sqrt(a * x) - 1)))
    sb = np.array([z["sigma_beta_single"] ** 2 for z in sz])
    ab = float((x @ sb) / (x @ x))
    out["abeta_fit_max_rel_residual"] = float(max(abs(np.sqrt(sb) / np.sqrt(max(ab, 1e-30) * x) - 1)))
    out["abeta_single_fit_um"] = math.sqrt(max(ab, 0))
    out["abeta_pair_fit_um"] = math.sqrt(2 * max(ab, 0))
    return out


# ---------- 5. passives ----------
def passive():
    res = {}
    # C: MIM, VPP
    MIMS = {"cap_mim_m3_1": 2, "cap_mim_m3_2": 2}
    VPP = {"sky130_fd_pr__cap_vpp_02p7x06p1_m1m2m3m4_shieldl1_fingercap": (2.7, 6.1, 3),
           "sky130_fd_pr__cap_vpp_04p4x04p6_m1m2m3_shieldl1": (4.4, 4.6, 3),
           "sky130_fd_pr__cap_vpp_08p6x07p8_m1m2m3_shieldl1": (8.6, 7.8, 3),
           "sky130_fd_pr__cap_vpp_11p5x11p7_m1m4_noshield": (11.5, 11.7, 3),
           "sky130_fd_pr__cap_vpp_11p5x11p7_m1m2m3m4_shieldm5": (11.5, 11.7, 4),
           "sky130_fd_pr__cap_vpp_11p5x11p7_l1m1m2m3m4_shieldm5": (11.5, 11.7, 4)}
    # ac: i(source at c0) with c1 and b grounded through own sources
    def captest(section, seed=None, n=1, sizes=(1, 2, 5, 10, 20)):
        L = head(f"capacitors {section}", section)
        sv = []
        inst_list = []
        idx = 0
        for mim in MIMS:
            for s in sizes:
                for k in range(n):
                    L += [f"vm{idx} c{idx} 0 0 ac 1", f"xm{idx} c{idx} 0 {INSTANCE}{mim} w={s} l={s}"]
                    sv.append(f"i(vm{idx})"); inst_list.append(("mim", mim, s, idx)); idx += 1
        for vn, (a, b, nt) in VPP.items():
            for k in range(n):
                nd = "c%d x%d" % (idx, idx)
                if nt == 4:
                    L += [f"vm{idx} c{idx} 0 0 ac 1", f"xm{idx} c{idx} 0 vb{idx} 0 {vn}", f"vb{idx} vb{idx} 0 0"]
                else:
                    L += [f"vm{idx} c{idx} 0 0 ac 1", f"xm{idx} c{idx} 0 vb{idx} {vn}", f"vb{idx} vb{idx} 0 0"]
                sv += [f"i(vm{idx})", f"i(vb{idx})"]
                inst_list.append(("vpp", vn, (a, b), idx)); idx += 1
        L += [".control"] + ["save " + " ".join(sv[i:i + 100]) for i in range(0, len(sv), 100)] + ["ac lin 1 1meg 1meg", "write cap.raw", ".endc", ".end"]
        return L, inst_list
    out = {"mim": {}, "vpp": {}, "res": {}}
    L, il = captest("tt")
    d = ngspice("cap_tt", "\n".join(L) + "\n")
    p = rd(d, "cap.raw")
    f = 1e6
    cval = lambda p, i: abs(vec(p, f"i(vm{i})")[0].imag) / (2 * math.pi * f)
    for kind, n, s, i in il:
        if kind == "mim":
            out["mim"].setdefault(n, {})[f"{s:g}x{s:g}"] = {"C_F": cval(p, i), "density_F_um2": cval(p, i) / (s * s)}
        else:
            a, b = s
            cb = abs(vec(p, f"i(vb{i})")[0].imag) / (2 * math.pi * f)
            out["vpp"][n.replace("sky130_fd_pr__", "")] = {"C_F": cval(p, i), "density_F_um2": cval(p, i) / (a * b), "c_bulk_F": cb,
                                                          "footprint_um": [a, b], "footprint_source": "device name (drawn WxL)"}
    for sec in ("hh", "ll"):
        L, il = captest(sec, sizes=(5, 10))
        d2 = ngspice(f"cap_{sec}", "\n".join(L) + "\n")
        p2 = rd(d2, "cap.raw")
        for kind, n, s, i in il:
            if kind == "mim":
                out["mim"][n].setdefault(f"corner_{sec}_{s}x{s}", {})["C_F"] = cval(p2, i)
    # MIM and VPP mismatch
    L, il = captest("tt_mm", n=150, sizes=(2, 5, 10, 20))
    dm = ngspice("cap_mm", "\n".join(L) + "\n", seed=202)
    pm = rd(dm, "cap.raw")
    acc = {}
    for kind, n, s, i in il:
        acc.setdefault((kind, n, s), []).append(cval(pm, i))
    mm = {}
    for (kind, n, s), v in acc.items():
        v = np.array(v)
        a = s * s if kind == "mim" else s[0] * s[1]
        sig = float(v.std(ddof=1) / v.mean())
        key = n.replace("sky130_fd_pr__", "")
        mm.setdefault(key, []).append({"area_um2": a, "n": len(v), "sigma_rel": sig, "k_c_rel_sqrtum2": sig * math.sqrt(a)})
    expect("passive", "mismatch groups", len(acc), 4 * len(MIMS) + len(VPP))
    expect("passive", "groups with 150 distinct samples", sum(len(set(v)) == 150 for v in acc.values()), len(acc))
    expect("passive", "MIM nominal sizes", sorted(len([k for k in v if not k.startswith("corner")]) for v in out["mim"].values()), [5, 5])
    expect("passive", "MIM corner values", sorted(len([k for k in v if k.startswith("corner")]) for v in out["mim"].values()), [4, 4])
    expect("passive", "VPP values", len(out["vpp"]), len(VPP))
    out["mim_vpp_mismatch"] = mm
    # kit-intended VPP coefficient: the model line "A*ctot + B/sqrt(a*b*2*mult)*ctot*AGAUSS(0,1,1)" is ONE draw for the whole cap, but
    # ngspice evaluates {ctot_a} once per use (4 metal parts), so the simulated spread is smaller than the kit's formula (caveats()).
    kf = {}
    for n in [k for k in mm if k.startswith("cap_vpp")]:
        f = PDK / f"libs.ref/sky130_fd_pr/spice/sky130_fd_pr__{n}.model.spice"
        ln, line = next((i, l) for i, l in enumerate(f.read_text().splitlines(), 1) if "ctot_a =" in l)
        ex = re.sub(r"sky130_fd_pr__\w+", "1.0", line[line.index("{") + 1:line.rindex("}")])
        ex = re.sub(r"AGAUSS\(0,([\d.eE+-]+),1\)", r"(\1*DRAW)", ex).replace("MC_MM_SWITCH", "1.0").replace("mult", "1.0")
        assert re.fullmatch(r"[\d.eE+*/() -]*(?:(?:sqrt|DRAW)[\d.eE+*/() -]*)*", ex), (n, ex)
        c0, c1 = (eval(ex.replace("DRAW", d), {"__builtins__": {}, "sqrt": math.sqrt}) for d in ("0.0", "1.0"))
        kc = (c1 / c0 - 1) * math.sqrt(mm[n][0]["area_um2"])
        kf[n] = {"sigma_rel": c1 / c0 - 1, "k_c_rel_sqrtum2": kc, "simulated_over_formula": mm[n][0]["k_c_rel_sqrtum2"] / kc, "ctot_nominal_F": c0,
                 "source": f"libs.ref/sky130_fd_pr/spice/{f.name}:{ln}"}
    out["vpp_kit_formula"] = kf
    # metal fringe (custom interdigitated fingers, same plane, min width and space): tech file sidewall numbers only
    fr = {}
    for name, plane, short, types, w, sp in METALS[1:5]:
        sw, swsrc = rule(rf"^ *defaultsidewall +{re.escape(types)} +{plane} +([\d.]+)\s+([\d.]+)")
        cgap = float(sw[1]) / (sp + float(sw[2]))                  # aF per um of finger length per side gap
        fr[name] = {"c_per_gap_aF_um": cgap, "density_F_um2": cgap * 1e-18 / (w + sp), "source": swsrc}
    out["fringe_mom"] = {"per_layer": fr, "stack_m1_m4_density_F_um2": sum(x["density_F_um2"] for x in fr.values()),
                         "note": "calculation from Magic tech sidewall C at minimum width/space: C per gap / (w+s); no vias, ends, or plate area",
                         "matching": "MISSING: the kit gives no mismatch coefficient for drawn metal fringe. VPP sub-element matching is a different structure."}
    rl = {"res_xhigh_po_0p35": 0.35, "res_xhigh_po_0p69": 0.69, "res_high_po_0p35": 0.35, "res_high_po_0p69": 0.69, "res_high_po_1p41": 1.41}
    RL = (5.0, 20.0)                                       # CHOICE: two lengths separate sheet from end resistance
    for sec in ("tt", "hh", "ll"):                         # hh / ll: resistor and capacitor high / low sections
        L = head(f"poly resistors {sec}", sec)
        for j, (n, w) in enumerate(rl.items()):
            for k, l in enumerate(RL):
                L += [f"vr{j}_{k} r{j}_{k} 0 0.1", f"xr{j}_{k} r{j}_{k} 0 0 {INSTANCE}{n} w={w} l={l}"]
        L += [".control", "op"] + [f"print i(vr{j}_{k})" for j in range(len(rl)) for k in range(2)] + [".endc", ".end"]
        log = (ngspice(f"res_{sec}", "\n".join(L) + "\n") / "log").read_text()
        iv = {(int(j), int(k)): abs(float(x)) for j, k, x in re.findall(r"^i\(vr(\d+)_(\d)\) = (\S+)", log, re.M)}
        for j, (n, w) in enumerate(rl.items()):
            r5, r20 = 0.1 / iv[j, 0], 0.1 / iv[j, 1]
            sheet = (r20 - r5) * w / (RL[1] - RL[0])
            out["res"].setdefault(n, {"w_um": w})[sec] = {"R_L5_ohm": r5, "R_L20_ohm": r20, "rsheet_from_slope_ohm_sq": sheet, "r_end_total_ohm": r5 - sheet * RL[0] / w}
    L = head("poly resistor mismatch", "tt_mm")
    for j, (n, w) in enumerate(rl.items()):
        for k in range(150):
            L += [f"vr{j}_{k} r{j}_{k} 0 0.1", f"xr{j}_{k} r{j}_{k} 0 0 {INSTANCE}{n} w={w} l=10"]
    sv = [f"i(vr{j}_{k})" for j in range(len(rl)) for k in range(150)]
    L += [".control"] + ["save " + " ".join(sv[i:i + 100]) for i in range(0, len(sv), 100)] + ["op", "write res.raw", ".endc", ".end"]
    p = rd(ngspice("res_mm", "\n".join(L) + "\n", seed=303), "res.raw")       # raw, not print: 6 printed digits make samples collide
    vals = {j: [1 / abs(p.vector(f"i(vr{j}_{k})")[0]) for k in range(150)] for j in range(len(rl))}
    for j, (n, w) in enumerate(rl.items()):
        v = np.array(vals[j])
        expect("passive", f"{n} distinct mismatch samples", len(set(v.tolist())), 150)
        sig = float(v.std(ddof=1) / v.mean())
        out["res"][n].update(mismatch_sigma_rel_L10=sig, mismatch_single_sqrtWL_um=sig * math.sqrt(w * 10.0), mismatch_n=len(v))
    g, gsrc = rule(r"resist \(allpolynonres\)/active\s+(\d+)")
    out["res"]["res_generic_po"] = {"rsheet": V(int(g[1]) / 1000, "ohm/sq", gsrc), "matching": "MISSING: the kit model has no mismatch term"}
    expect("passive", "resistor devices with tt, hh and ll", sum({"tt", "hh", "ll"} <= set(v) for v in out["res"].values()), len(rl))
    out["passives_meta"] = {"caps_deck": deckpath("cap_tt"), "mim_mismatch_deck": deckpath("cap_mm"), "res_deck": deckpath("res_tt"), "res_mismatch_deck": deckpath("res_mm")}
    return out


# ---------- 6. wires: Magic tech values + dense-array extraction ----------
WS = {"li1": (r"width \*li (\d+)", r"spacing \*locali,rli \*locali,rli,\*obsli (\d+)"),
      "met1": (r"width \*m1,rm1 (\d+)", r"spacing allm1,m1fill allm1,\*obsm1,m1fill (\d+)"),
      "met2": (r"width allm2,m2fill (\d+)", r"spacing allm2 +allm2,obsm2,m2fill (\d+)"),
      "met3": (r"width allm3,m3fill (\d+)", r"spacing allm3 +allm3,obsm3,m3fill +(\d+)"),
      "met4": (r"width allm4,m4fill (\d+)", r"spacing allm4 +allm4,obsm4,m4fill (\d+)"),
      "met5": (r"width allm5,m5fill (\d+)", r"spacing allm5 +allm5,obsm5,m5fill (\d+)")}
METALS = [(n, pl, pt, ty, um(WS[n][0]), um(WS[n][1])) for n, pl, pt, ty in
          (("li1", "locali", "li", "allli"), ("met1", "metal1", "m1", "allm1"), ("met2", "metal2", "m2", "allm2"),
           ("met3", "metal3", "m3", "allm3"), ("met4", "metal4", "m4", "allm4"), ("met5", "metal5", "m5", "allm5"))]


def wire():
    out = {}
    for name, plane, short, types, _w, _s in METALS:
        # widths/spacings and the R and C lines, each from the tech file
        esc = re.escape(types)
        rs, rsrc = rule(rf"^ *resist \({esc}\)/{plane}\s+(\d+)")
        ac, acsrc = rule(rf"^ *defaultareacap +{esc} +{plane} +([\d.]+)")
        pe, pesrc = rule(rf"^ *defaultperimeter +{esc} +{plane} +([\d.]+)")
        sw, swsrc = rule(rf"^ *defaultsidewall +{esc} +{plane} +([\d.]+)\s+([\d.]+)")
        wn, sn = rule(WS[name][0]), rule(WS[name][1])
        out[name] = {"rsheet_ohm_sq": V(int(rs[1]) / 1000, "ohm/sq", rsrc, note="tech file is in milliohm/sq; nominal extract style"),
                     "c_area_aF_um2": V(float(ac[1]), "aF/um^2", acsrc), "c_perim_aF_um": V(float(pe[1]), "aF/um", pesrc),
                     "c_sidewall_aF": V(float(sw[1]), "aF (per um length at sidewall spacing 1 um)", swsrc,
                                        offset_um=float(sw[2])), "wmin_um": V(_w, "um", wn[1]), "smin_um": V(_s, "um", sn[1])}
        out[name]["r_per_um"] = int(rs[1]) / 1000 / _w
        out[name]["c_sub_per_um_aF"] = _w * float(ac[1]) + 2 * float(pe[1])
        cc = float(sw[1]) / (_s + float(sw[2]))
        out[name]["c_coupling_per_side_aF_um"] = cc
        out[name]["c_total_dense_calc_aF_um"] = out[name]["c_sub_per_um_aF"] + 2 * cc
    # Magic extraction of 5 parallel lines at min width and pitch, 100 um; and one isolated line
    scr = ["drc off"]
    for k, (name, plane, short, types, w, s) in enumerate(METALS):
        for nm, n in ((f"dense_{name}", 5), (f"iso_{name}", 1)):
            scr += [f"cellname create {nm}", f"load {nm}"]
            for i in range(n):
                x0 = i * (w + s)
                scr += [f"box {x0}um 0um {x0+w}um 100um", f"paint {plane}" if plane != "locali" else "paint locali",
                        f"box {x0}um 50um {x0+w}um 50um", f"label L{i} c {plane}"]
            scr += ["select top cell", "extract all", f"save {nm}"]
    scr += ["quit -noprompt"]
    d = TMP / "magic"
    shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    (d / "w.tcl").write_text("\n".join(scr) + "\n")
    rc = PDK / "libs.tech/magic/sky130A.magicrc"
    r = subprocess.run(["magic", "-dnull", "-noconsole", "-rcfile", str(rc), "w.tcl"], cwd=d, capture_output=True, text=True, timeout=600)
    (d / "log").write_text(r.stdout + r.stderr)
    if r.returncode != 0:
        raise RuntimeError(f"stage wire: magic returned {r.returncode} (log {d/'log'})")
    for name, *_ in METALS:
        for tag in ("dense", "iso"):
            f = d / f"{tag}_{name}.ext"
            if not f.exists():
                raise RuntimeError(f"stage wire: Magic wrote no {f.name} (log {d/'log'})")
            n, caps = {}, {}
            for line in f.read_text().splitlines():
                p = line.split()
                if p and p[0] == "node":
                    n[p[1].strip('"')] = float(p[3])
                elif p and p[0] == "cap":
                    caps[(p[1].strip('"'), p[2].strip('"'))] = float(p[3])
            me = "L2" if tag == "dense" else "L0"
            tot = n.get(me, 0.0) + sum(v for k, v in caps.items() if me in k)
            out[name][f"magic_{tag}"] = {"c_sub_aF_per_um": n.get(me, 0.0) / 100, "c_coupling_total_aF_per_um": sum(v for k, v in caps.items() if me in k) / 100,
                                         "c_total_aF_per_um": tot / 100, "source": f"Magic {tag} extraction, 100 um line"}
    expect("wire", "extractions with positive total C", sum(out[m[0]][f"magic_{t}"]["c_total_aF_per_um"] > 0 for m in METALS for t in ("dense", "iso")), 2 * len(METALS))
    return out


# ---------- 7. rules, limits, non-volatile devices ----------
def rules():
    R = {}
    def r(key, pat, scale=1e-3, n=1, unit="um"):
        m, src = rule(pat, n)
        R[key] = V(float(m[1]) * scale, unit, src, text=m.string.strip()[:110])
        return R[key]["value"]
    poly_w = r("poly_width_min", r"width allpoly,polyfill (\d+)")
    poly_s = r("poly_space_min", r"spacing allpoly,polyfill allpoly,polyfill (\d+)")
    licon = r("licon_width", r"width ndc/li (\d+)")
    gate_licon = r("licon_to_gate_space", r"spacing ndc,pdc nfet,nfetlvt,pfet,pfethvt,pfetlvt,pfetmvt (\d+)")
    licon_enc = r("diff_enclose_licon", r"surround ndc/a \*ndiff,nfet,scnfet,scnfetlvt,npd,npass,nfetlvt,rnd (\d+) absence")
    m, src = rule(r"spacing alldifflv,var,varhvt,corenvar,corepvar,fomfill")
    i = int(src.split(":")[1])
    m2 = re.search(r"(\d{3})\s+touching", _tech[i - 1] + _tech[i])
    diff_space = float(m2[1]) / 1000 if m2 else float("nan")
    R["diff_space"] = V(diff_space, "um", f"{src} (+1 line)", text=(_tech[i - 1] + _tech[i]).strip()[:120])
    poly_gate_ext = r("poly_overhang_of_gate", r"overhang \*poly allfetsstd,allfetsspecial (\d+)")
    # wmin: transistor min width line
    m, src = rule(r"edge4way \*poly allfetsstd (\d+)")
    R["nfet_wmin_std"] = V(float(m[1]) / 1000, "um", src)
    # derived (arithmetic shown)
    cpp = poly_w + 2 * gate_licon + licon
    R["contacted_poly_pitch"] = V(cpp, "um", f"poly_w + 2*licon_to_gate + licon = {poly_w}+2*{gate_licon}+{licon}; inputs above")
    R["sd_extension_end"] = V(sd_ext(), "um", "licon_to_gate_space + licon_width + diff_enclose_licon")
    R["sd_shared_half"] = V((2 * gate_licon + licon) / 2, "um", "half the contacted-gate-to-gate shared diffusion, per device")
    xt = 2 * (licon_enc + licon + gate_licon) + poly_w
    yt = R["nfet_wmin_std"]["value"] + 2 * poly_gate_ext
    xp, yp = xt + diff_space, yt + poly_s
    R["min_transistor_footprint"] = V(round(xp * yp, 4), "um^2",
        f"x = 2*(enc+licon+gate_space)+L + diff_space = {xp:.3f}; y = W_min + 2*poly_overhang + poly_space = {yp:.3f}. "
        "single contacted device of W_min x 0.15, no well or tap, no metal, no SRAM rules", x_um=xp, y_um=yp)
    R["metal_pitch"] = {}
    for k, (pw, ps) in WS.items():
        (a, sa), (c, sb) = rule(pw), rule(ps)
        w, sp = int(a[1]) / 1000, int(c[1]) / 1000
        R["metal_pitch"][k] = {"width": V(w, "um", sa), "space": V(sp, "um", sb), "pitch": V(round(w + sp, 4), "um", f"{sa} + {sb}")}
    R["mim"] = {}
    for key, c, m in (("cap_mim_m3_1", "mimcap", "metal3/m3"), ("cap_mim_m3_2", "mimcap2", "metal4/m4")):
        R["mim"][key] = {n: V(int(x[0][1]) / 1000, "um", x[1]) for n, x in
                         (("min_width", rule(rf"width \*{c} (\d+)")), ("min_space", rule(rf"spacing \*{c} \*{c} (\d+)")),
                          ("bottom_plate_surround", rule(rf"surround \*{c} \*{m} (\d+)")))}
    kl = PDK / "libs.tech/klayout/drc/sky130A_mr.drc"
    R["mim"]["klayout_agrees"] = [f"libs.tech/klayout/drc/sky130A_mr.drc:{i}: {l.strip()}" for i, l in enumerate(kl.read_text().splitlines(), 1)
                                  if re.search(r"cap2?m\.(width|space)\(", l)]
    # bottom plate parasitic (Magic: metal area and fringe to substrate)
    for layer, plate, w, key in (("met3", "metal3", None, "cap_mim_m3_1"), ("met4", "metal4", None, "cap_mim_m3_2")):
        ac, s1 = rule(rf"^ *defaultareacap +allm{layer[-1]} +{plate} +([\d.]+)")
        pe, s2 = rule(rf"^ *defaultperimeter +allm{layer[-1]} +{plate} +([\d.]+)")
        R.setdefault("mim_bottom_plate_to_sub", {})[key] = V([float(ac[1]), float(pe[1])], "aF/um^2, aF/um", f"{s1}; {s2}",
            note=f"bottom plate is {layer}: area*C_a + perimeter*C_p; plate size = MIM size + 2 * bottom_plate_surround")
    return R


def nvm():
    def has(pat, *paths):
        hits = []
        for p in paths:
            for f in sorted(PDK.glob(p)):
                if f.is_file() and f.suffix in (".spice", ".tech", ".tcl", ".lvs", ".drc", ".lib", ".mag", ".lef", ".txt", "", ".lyp"):
                    try:
                        for i, l in enumerate(f.read_text(errors="ignore").splitlines(), 1):
                            if l.lstrip().startswith(("#", "*", "//", "$")):
                                continue
                            if re.search(pat, l):
                                hits.append(f"{f.relative_to(PDK)}:{i}")
                                break
                    except OSError:
                        pass
        return hits
    files = ("libs.tech/ngspice/**/*", "libs.tech/magic/*", "libs.tech/netgen/*", "libs.tech/klayout/**/*", "libs.ref/sky130_fd_pr/spice/*")
    sonos_sub = [h for h in has(r"^\.subckt\s+sky130_fd_bs_flash__special_sonosfet", "libs.tech/ngspice/**/*")]
    pf = has(r"^\.subckt +sky130_fd_pr__special_nfet_pass_flash", "libs.ref/sky130_fd_pr/spice/*")
    rr = has(r"(?i)reram|rram", *files)
    mtj = has(r"(?i)\bmtj\b|magnetic tunnel|stt.?mram", *files)
    return {"RRAM": {"present": bool(rr), "evidence": rr[:5] or f"no non-comment match for reram|rram in {len(files)} file globs {files}", "note": "sky130A has no ReRAM layer or model (it is a sky130B feature; not in this kit)."},
            "SONOS_flash": {"present_in_sky130_fd_pr": bool(has(r"special_sonosfet", "libs.ref/sky130_fd_pr/spice/*")), "models_exist": bool(sonos_sub), "subckt_files": sonos_sub[:8],
                            "library": "sky130_fd_bs_flash (subcircuit name); NOT part of sky130_fd_pr and not included by any sky130.lib.spice section",
                            "pass_flash_nfet": pf[:3],
                            "layout_type": [rule(r"-active nsonos")[1], *has(r"special_sonosfet_star", "libs.tech/klayout/lvs/*.lvs", "libs.tech/netgen/*.tcl")],
                            "note": "device exists as a layout/LVS type and as models under libs.tech/ngspice/sonos*; needs special cell layers (LDNTM, TUNM, areaid.ce). Program/erase voltage data not in kit files read."},
            "MTJ": {"present": bool(mtj), "evidence": mtj[:3] or "no match in the same files", "note": "no magnetic device or model found"}}


def supply():
    cvc = PDK / "libs.tech/openlane/cvc/models"
    lf = PDK / "libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__ff_n40C_1v95.lib"
    n, l = next((i, l) for i, l in enumerate(lf.read_text().splitlines(), 1) if "nom_voltage" in l)
    lib_max = V(float(re.search(r"[\d.]+", l.split(":")[1])[0]), "V", f"{lf.relative_to(PDK)}:{n}")
    lim = []
    for i, l in enumerate(cvc.read_text().splitlines(), 1):
        if re.match(r"M[NP] sky130_fd_pr__[np]fet_01v8(_[a-z]+)? ", l):
            lim.append({"line": l.strip(), "source": f"libs.tech/openlane/cvc/models:{i}"})
    return {"vdd_nom": V(1.8, "V", "lib sprack Device.vdd (kit manifest sky130A.json) and libs.tech/openlane/cvc/models: Vgs=1.8 Vds=1.8"),
            "device_limits": lim,
            "model_valid_to": V(1.95, "V", "https://raw.githubusercontent.com/google/skywater-pdk/main/docs/rules/device-details.rst lines 14-16 (SPICE models valid VDS, VGS 0 to 1.95 V; VBS +0.3 to -1.95 V)"),
            "liberty_max": lib_max,
            "warning": "1.98 V (1.8 V + 10 %) lies outside the published model validity range of 1.95 V; results at 1.98 V are extrapolated by 0.03 V."}


# ---------- 8. checks (decks whose inputs the card did not use) ----------
def liberty_fo4(cell="sky130_fd_sc_hd__inv_1", corner="tt_025C_1v80"):
    """FO4 of a real standard cell from liberty tables: self-consistent slew, load 4x its own input cap."""
    f = PDK / f"libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__{corner}.lib"
    t = f.read_text()
    i = t.index(f'cell ("{cell}")')
    sec = t[i:i + 40000]
    cap = float(re.search(r'pin \("A"\) \{\s*capacitance : ([\d.]+)', sec)[1]) * 1e-12 * 1e0
    sec = sec[sec.index('pin ("Y")'):]
    def tab(name):
        m = re.search(name + r' \("[^"]+"\) \{\s*index_1\("([^"]+)"\);\s*index_2\("([^"]+)"\);\s*values\((.*?)\);', sec, re.S)
        x = [float(v) for v in m[1].split(",")]; y = [float(v) for v in m[2].split(",")]
        z = np.array([[float(v) for v in q.split(",")] for q in re.findall(r'"([^"]+)"', m[3])])
        return x, y, z
    def look(tb, slew, load):
        x, y, z = tb
        from bisect import bisect
        def loc(a, v):
            i = min(max(bisect(a, v) - 1, 0), len(a) - 2)
            return i, (v - a[i]) / (a[i + 1] - a[i])
        i, u = loc(x, slew); j, v = loc(y, load)
        return float(z[i, j] * (1 - u) * (1 - v) + z[i + 1, j] * u * (1 - v) + z[i, j + 1] * (1 - u) * v + z[i + 1, j + 1] * u * v)
    ft, rt, cf, cr = tab("fall_transition"), tab("rise_transition"), tab("cell_fall"), tab("cell_rise")
    load = 4 * cap * 1e12                    # pF, liberty units
    sr = sf = 0.05
    for _ in range(60):
        sf = look(ft, sr, load)              # input rising -> output falls
        sr = look(rt, sf, load)
    d = 0.5 * (look(cf, sr, load) + look(cr, sf, load))
    return {"fo4_ps": d * 1e3, "c_in_fF": cap * 1e15, "in_slew_ns": [sr, sf], "source": f"libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__{corner}.lib cell {cell} (25 C, 1.80 V): delay tables, load = 4 x input cap, slew self-consistent"}


def checks(card):
    import prim
    out = {}
    tt = 27
    # (1) switch settling: small step at three signal levels, three process points, and one large step
    e, W, CLOAD = sd_ext(), 2.0, 100e-15
    sw = card["switch"]["nfet_01v8"]
    def settle(tag, corner, temp, v, v0, v1):
        L = head("check: nfet switch settles a capacitor", corner)
        L += [f".temp {temp}", f"vg g 0 {v}", f"vb s 0 pulse({v0} {v1} 1n 1p 1p 400n 800n)",
              f"x1 d g s 0 {inst('nfet_01v8')} w={W:g} l={LM_STD:g} nf=1 ad={W*e:.6g} pd={2*(e+W):.6g} as={W*e:.6g} ps={2*(e+W):.6g}",
              f"c1 d 0 {CLOAD:g}", ".control", "tran 1p 60n", "write s.raw v(d)", ".endc", ".end"]
        p = rd(ngspice(f"check_switch_{tag}", "\n".join(L) + "\n"), "s.raw")
        t, y = vec(p, "time"), vec(p, "v(d)")
        done = abs(y[-1] - v1) < abs(v1 - v0) * 2 ** -10       # must have reached the source value, not merely stopped moving
        k = np.where(abs(y - v1) > abs(v1 - v0) * 2 ** -9)[0].max()
        sim = t[min(k + 1, len(t) - 1)] - 1e-9
        ron = lambda x: np.interp(x / v, sw["vsig_frac"], sw["ron_w"][corner][TN[temp]][f"{v:g}"]) / W
        cap = sw["caps"]["0.9"]
        cd = cap["cj_area"] * W * e + cap["cj_perim"] * 2 * (e + W) + cap["c_drain_fixed_w"] * W
        pred = prim.settle_time(ron((v0 + v1) / 2), CLOAD + cd, 8)          # R at the middle of the step
        pend = prim.settle_time(ron(max(v0, v1)), CLOAD + cd, 8)            # R at the worst end of the step
        rw = np.array(sw["ron_w"][corner][TN[temp]][f"{v:g}"]) / W
        pcur = prim.settle_time_curve([x * v for x in sw["vsig_frac"]], list(map(float, rw)), CLOAD + cd, v0, v1, 8)
        out[f"switch_settle_{tag}"] = {"pred_curve_s": float(pcur), "error_curve": float(pcur / sim - 1), "sim_s": float(sim), "settled_in_window": bool(done), "pred_s": float(pred), "error": float(pred / sim - 1),
            "pred_R_at_high_end_s": float(pend), "error_R_at_high_end": float(pend / sim - 1),
            "conditions": f"nfet_01v8 2/{LM_STD}, gate {v} V, {v0}->{v1} V, 100 fF + junction, to 2^-9 of the step, {corner} {temp} C"}
    settle("low", "tt", 27, 1.8, 0.40, 0.45)
    settle("mid", "tt", 27, 1.8, 0.75, 0.80)
    settle("ss_mid", "ss", -40, 1.62, 0.60, 0.65)
    settle("large", "tt", 27, 1.8, 0.0, 0.8)
    # (2) latch regeneration at a size and load the card did not use
    f, WNb, WPb, CL = "svt", 2.0, 4.0, 5e-15
    def regen(tag, corner, temp, v):
        L = head("check: latch regeneration, W 2/4 um, 5 fF", corner)
        L += [f".temp {temp}", ".model swm sw vt=0.5 vh=0.1 ron=1 roff=1e9", "vctl ctl 0 pulse(1 0 2n 1p 1p 40n 80n)", f"vdd vdd 0 {v}"]
        L += inv_sub(f, WNb, WPb, "inv_big") + [x.replace(" 0.2m", " 1m") for x in latch_netlist("c", f, "5f", sub="inv_big", vdd="vdd")]
        L += [".control", "tran 1p 12n", "write l.raw v(a_c) v(b_c)", ".endc", ".end"]
        p = rd(ngspice(f"check_latch_{tag}", "\n".join(L) + "\n"), "l.raw")
        t = vec(p, "time"); dv = abs(vec(p, "v(a_c)") - vec(p, "v(b_c)"))
        t0, t1 = xing(t, dv, 2e-3, 2.002e-9, rise=True), xing(t, dv, v / 2, 2.002e-9, rise=True)
        q, k = card["logic"][f]["latch"][corner][TN[temp]][f"{v:g}"], WNb / WMIN
        tau = prim.latch_tau(q["G_S"] * k, q["C0_F"] * k, CL)
        pred = prim.regen_time(tau, v / 2, 2e-3)
        sel = (t > 2.002e-9) & (dv > 2e-3) & (dv < 30e-3)
        tau_sim = 1 / np.polyfit(t[sel], np.log(dv[sel]), 1)[0]          # small-signal tau of THIS latch
        sp = prim.regen_time(tau_sim, v / 2, 2e-3)                       # exact tau, so what is left is the constant-tau assumption
        out[f"latch_regen_{tag}"] = {"tau_sim_small_signal_s": float(tau_sim), "error_tau_scaling": float(tau / tau_sim - 1),
                                     "error_constant_tau": float(sp / (t1 - t0) - 1), "sim_s": float(t1 - t0), "pred_s": float(pred), "error": float(pred / (t1 - t0) - 1), "tau_pred_s": float(tau),
            "conditions": f"svt latch Wn 2 Wp 4, 5 fF per node, 2 mV -> VDD/2, {corner} {temp} C {v} V"}
    regen("tt", "tt", 27, 1.8)
    regen("ss", "ss", -40, 1.62)
    regen("ff", "ff", 125, 1.98)
    # (3) inverter chain with fanout 8, Wn=1 Wp=2
    L = head("check: FO8 inverter chain, Wn 1 Wp 2", "tt")
    L += ["vpin pin 0 pulse(0 1.8 2n 20p 20p 9.98n 20n)", "vdd vdd 0 1.8"] + inv_sub("svt", 1.0, 2.0, "inv_w")
    prev = "pin"
    for k in range(3):
        L += [f"xc{k}_{i} {prev} n{k} vdd 0 inv_w" for i in range(8 ** k)]; prev = f"n{k}"
    L += [".control", "tran 1p 24n", "write c.raw v(n0) v(n1)", ".endc", ".end"]
    d = ngspice("check_chain", "\n".join(L) + "\n")
    p = rd(d, "c.raw"); t = np.array(p.vector("time")); n0, n1 = np.array(p.vector("v(n0)")), np.array(p.vector("v(n1)"))
    f1 = xing(t, n0, 0.9, 1.9e-9, rise=False); f2 = xing(t, n1, 0.9, f1, rise=True)
    r1 = xing(t, n0, 0.9, 11.9e-9, rise=True); r2 = xing(t, n1, 0.9, r1, rise=False)
    # stage 1 drives stage 2 (m 8 -> 64): FO8
    simt = 0.5 * ((f2 - f1) + (r2 - r1))
    q = card["logic"]["svt"]["fo"]["tt"]["27"]["1.8"]
    pred = prim.fo_delay(q["tp_fo2"], q["tp_fo4"], 8)
    out["inv_chain_fo8"] = {"sim_s": float(simt), "pred_s": float(pred), "error": float(pred / simt - 1),
                            "conditions": "svt FO8, Wn 1/Wp 2, tt 27C 1.8 V, stage 1 of 4"}
    # (4) offset of a pair at a size absent from the mismatch fit: nfet_01v8 4/0.5, 20 uA
    n = 300
    w, l = 4.0, 0.5
    L = head("check: VGS pair offset, nfet 4/0.5, 20 uA, tt_mm", "tt_mm")
    L += ["vdd vdd 0 1.8"]
    for k in range(n):
        for m in ("a", "b"):
            L += [f"i{m}{k} vdd d{m}{k} 20u", f"x{m}{k} d{m}{k} d{m}{k} 0 0 {inst('nfet_01v8')} w={w} l={l} nf=1"]
    L += [".control", "op"] + ["print " + " ".join(f"v(d{m}{k})" for k in range(s, min(s + 40, n)) for m in "ab") for s in range(0, n, 40)] + [".endc", ".end"]
    d = ngspice("check_offset", "\n".join(L) + "\n", seed=404)
    log = (d / "log").read_text()
    vals = {}
    for m, k, v in re.findall(r"^v\(d([ab])(\d+)\) = (\S+)", log, re.M):
        vals.setdefault(int(k), {})[m] = float(v)
    diffs = np.array([x["a"] - x["b"] for x in vals.values() if len(x) == 2])
    mm = card["mismatch"]["nfet_01v8"]
    gm_id = float(Lut.load(KIT / "nfet_01v8.tt.27.glut").point(jd=20e-6 / (w * 1e-6), l=l * 1e-6).gm_id)
    pred = prim.offset_sigma(mm["avt_pair_fit_Vum"], mm["abeta_pair_fit_um"], w, l, gm_id)
    sz = prim.avt_at(mm, w, l)
    pred_bin = prim.offset_sigma(sz["avt_pair_Vum"], sz["abeta_pair_um"], w, l, gm_id)
    out["pair_offset"] = {"sim_V": float(diffs.std(ddof=1)), "n": len(diffs), "pred_fit_V": float(pred), "error_fit": float(pred / diffs.std(ddof=1) - 1),
                          "pred_nearest_size_V": float(pred_bin), "error_nearest": float(pred_bin / diffs.std(ddof=1) - 1),
                          "stat_err_rel": 1 / math.sqrt(2 * (len(diffs) - 1)), "gm_id_used": gm_id, "conditions": "nfet_01v8 4/0.5 diode-connected, 20 uA, tt_mm, 27 C"}
    expect("check", "pair offset samples", len(diffs), n)
    expect("check", "checks", len(out), 9)
    return out


# ---------- 9. simulator behaviour that silently changes results ----------
def caveats():
    """Two ngspice behaviours, each shown by a deck with no kit in it."""
    m = {}
    base = ["* nested m=", ".subckt inner a b", ".param l=1", "r1 a b 1k", ".ends", ".subckt wrap a b", "xi a b inner", ".ends", "v1 in 0 1", "xm in 0 wrap m=4"]
    tail = [".control", "op", "print i(v1)", ".endc", ".end"]
    for n, extra in (("without", []), ("with", ["xk 0 0 inner m=2"])):
        d = ngspice(f"caveat_m_{n}", "\n".join(base + extra + tail) + "\n")
        m[n] = abs(float(re.search(r"i\(v1\) = (\S+)", (d / "log").read_text())[1])) / 1e-3
    d = ngspice("caveat_agauss", "\n".join(["* one agauss param used twice", ".subckt two a b c", ".param x = {1000*(1+0.1*AGAUSS(0,1.0,1))}", "r1 a b {x}", "r2 a c {x}", ".ends",
                "v1 in 0 1", "x1 in p q two", "vp p 0 0", "vq q 0 0", ".control", "op", "print i(vp) i(vq)", ".endc", ".end"]) + "\n", seed=7)
    i = [float(x) for x in re.findall(r"i\(v[pq]\) = (\S+)", (d / "log").read_text())]
    body = ["* seed", ".subckt one a b", ".param x = {1000*(1+0.1*AGAUSS(0,1.0,1))}", "r1 a b {x}", ".ends", "v1 in 0 1", "x1 in p one", "vp p 0 0"] + [".control", "op", "print i(vp)", ".endc", ".end"]
    runs = []
    for n in ("seed_a", "seed_b"):
        log = (ngspice(f"caveat_{n}", "\n".join(body) + "\n", seed=101) / "log").read_text()
        runs.append(float(re.search(r"i\(vp\) = (\S+)", log)[1]))
    assert runs[0] == runs[1], "seeded runs differ: every Monte Carlo number in this card would be unrepeatable"
    return {"seed": {"option_seed_two_runs_A": runs, "meaning": "only `.option seed=N` in the deck repeats; setseed and rndseed in .spiceinit are ignored without a message. Card Monte Carlo uses .option seed."},
            "nested_m": {"effective_m_of_4_without_direct_instance": m["without"], "with_direct_instance": m["with"],
                         "meaning": "m= on a wrapper subckt reaches the inner device only if the inner subckt also has a direct m= instance in the deck; otherwise it is dropped with no error. Card decks use explicit copies."},
            "agauss_redrawn": {"same_param_two_uses_A": i, "differ": i[0] != i[1],
                               "meaning": "a .param holding AGAUSS is drawn again at each use. MOS, MIM and resistor models use each draw once; VPP models split one draw over several metal parts, so their simulated spread is too small (passives.vpp_kit_formula)."}}


def sanity(card):
    """Card values against a number from outside the runs that made them. Disagreement is reported, never used to choose."""
    url = "https://raw.githubusercontent.com/google/skywater-pdk/main/docs/rules/device-details/cap_mim/cap_mim-table0.rst"
    ca, cp = 2.0e-15, 0.19e-15                             # CMIMA, CMIMP nominal in that table, F/um^2 and F/um
    c = card["passives"]["mim"]["cap_mim_m3_1"]
    lib = liberty_fo4()
    fo = card["logic"]["hd"]["fo"]["tt"]["27"]["1.8"]["tp_fo4"]
    slope = {}
    for d in DEV:
        f = PDK / f"libs.ref/sky130_fd_pr/spice/{INSTANCE}{d}__mismatch.corner.spice"
        slope[d] = {"file": str(f.relative_to(PDK)), "vth0_slopes_V_um": {m[1]: float(m[2]) for m in re.finditer(r"__(vth0_slope\d*) *= *([\d.eE+-]+)", f.read_text())},
                    "mc_avt_single_V_um": {k: z["avt_single_Vum"] for k, z in card["mismatch"][d]["sizes"].items()}}
    return {"mim_density": {k: {"card_F": c[k]["C_F"], "published_F": (n := float(k.split("x")[0])) ** 2 * ca + 4 * n * cp,
                                "card_over_published": c[k]["C_F"] / (n ** 2 * ca + 4 * n * cp)} for k in ("1x1", "2x2", "5x5", "10x10", "20x20")},
            "mim_url": url,
            "fo4": {"card_hd_tt_27C_s": fo, "liberty": lib, "card_over_liberty": fo / (lib["fo4_ps"] * 1e-12),
                    "note": "the liberty cell has different widths and its own layout parasitics, so agreement is a plausibility check only. The same table is public in google/skywater-pdk-libs-sky130_fd_sc_hd"},
            "avt": {"published": None, "kit_slopes": slope,
                    "note": "kit slopes are the vth0 term only and come from the same models, so this is a consistency check and not an independent value; toxe and voff terms add to the MC result"}}


ASAP7 = "gmidw.characterize(sprack.PDK('asap7')) failed at sprack.PDK: no HSPICE/ngspice model card models/hspice/7nm_TT.pm under $ASAP7_ROOT (it holds only drc, lef, KLayout, rcx files) and $BSIMCMG_OSDI is unset. Tried once; deferred."


def complete(card):
    """Every section the card promises is there and not empty, and every deck it cites exists."""
    need = [f"counts/{x}" for x in ("gluts", "fet", "gamma", "logic", "passive", "wire", "check", *(f"mc_{d}" for d in DEV))]
    need += ["gluts/tables/value", "gamma/data", "rules/min_transistor_footprint", "rules/contacted_poly_pitch", "rules/mim/cap_mim_m3_1", "rules/mim/cap_mim_m3_2",
            "rules/mim_bottom_plate_to_sub", "nvm/RRAM", "nvm/SONOS_flash", "nvm/MTJ", "supply/device_limits", "simulator_caveats/seed", "passives/fringe_mom", "passives/vpp",
            "passives/vpp_kit_formula", "passives/mim_vpp_mismatch", "checks", "sanity/mim_density", "sanity/fo4", "validity", "missing", "meta"]
    need += [f"passives/mim/{m}" for m in ("cap_mim_m3_1", "cap_mim_m3_2")] + [f"passives/res/{r}" for r in
             ("res_xhigh_po_0p35", "res_xhigh_po_0p69", "res_high_po_0p35", "res_high_po_0p69", "res_high_po_1p41", "res_generic_po")]
    need += [f"switch/{d}/{k}" for d in DEV for k in ("ron_w", "ron_full_w", "leak_A_per_um", "caps_by_corner")] + [f"mismatch/{d}/sizes" for d in DEV]
    need += [f"logic/{f}/{k}/{c}/{t}/{v}" for f in FLAV for k in ("fo", "latch", "energy_fo4_cycle_J") for c in CORNERS for t in TN.values() for v in VDDS]
    need += [f"wires/{m[0]}/magic_dense" for m in METALS] + [f"rules/metal_pitch/{m[0]}" for m in METALS]
    bad = []
    for path in need:
        x = card
        for k in path.split("/"):
            x = x.get(k) if isinstance(x, dict) else None
        if x in (None, {}, [], ""):
            bad.append(path)

    def nans(x, k=""):
        if isinstance(x, dict):
            for a, b in x.items():
                nans(b, f"{k}/{a}")
        elif isinstance(x, list):
            for i, b in enumerate(x):
                nans(b, f"{k}[{i}]")
        elif x is None and k.startswith(("/logic", "/mismatch", "/passives", "/wires")):
            bad.append(f"None: {k}")
        elif isinstance(x, float) and not math.isfinite(x):
            bad.append(f"not finite: {k}")
        elif isinstance(x, str):
            for d in re.findall(r"decks/([\w<>]+)\.sp", x):
                if not list(DECKS.glob(re.sub(r"<\w+>", "*", d) + ".sp")):
                    bad.append(f"cited deck missing: {d}")
    nans(card)
    assert not bad, f"card incomplete: {bad[:10]} ({len(bad)} in all)"


def main(which):
    KIT.mkdir(exist_ok=True)
    cf = KIT / "card.json"
    card = {}
    if which != "all" and cf.exists():
        card = json.loads(cf.read_text())
    run = lambda n: which in ("all", n)
    if run("gluts"):
        card["gluts"] = gluts()
    if run("rules"):
        card["rules"] = rules()
        card["nvm"] = nvm()
        card["supply"] = supply()
        card["simulator_caveats"] = caveats()
    if run("fet"):
        with ThreadPoolExecutor(JOBS) as ex:
            res = dict(zip(CORNERS, ex.map(fet, CORNERS)))
        cur = [x for c in CORNERS for d in DEV for t in res[c]["switch"][d].values() for v in t.values() for x in v.values()]
        expect("fet", "switch curves (corner x device x temp x VDD x width)", len(cur), len(CORNERS) * len(DEV) * len(TEMPS) * len(VDDS) * 3)
        expect("fet", "full switch curves (NSIG+1 finite positive points)", sum(len(x) == NSIG + 1 and all(math.isfinite(z) and z > 0 for z in x) for x in cur), len(cur))
        expect("fet", "leakage points", sum(math.isfinite(z) and z > 0 for c in CORNERS for d in DEV for t in res[c]["leak"][d].values() for z in t.values()),
               len(CORNERS) * len(DEV) * len(TEMPS) * len(VDDS))
        expect("fet", "capacitance sets (3 drain biases)", sum(all(f"{b:g}" in res[c]["caps"][d] for b in (0.0, 0.9, 1.8)) for c in CORNERS for d in DEV), len(CORNERS) * len(DEV))
        sw = {}
        grid = [i / NSIG for i in range(NSIG + 1)]
        for d in DEV:
            ron = {c: {t: {v: res[c]["switch"][d][t][v]["1"] for v in res[c]["switch"][d][t]} for t in res[c]["switch"][d]} for c in CORNERS}
            vspread = {}
            for w in ("0.42", "5"):
                a = np.array(res["tt"]["switch"][d]["27"]["1.8"][w]); b = np.array(res["tt"]["switch"][d]["27"]["1.8"]["1"])
                i = 0 if DEV[d] == "n" else -1
                vspread[w] = float(a[i] / b[i] - 1)
            sw[d] = {"vsig_frac": grid, "l_um": LM(d), "w_ref_um": 1.0,
                     "ron_w": ron, "unit_ron_w": "ohm*um",
                     "ron_w_source": f"ngspice DC, 1 mV drain-source, gate = VDD (n) / 0 (p), bulk 0 / VDD, signal node swept 0..VDD (body effect included); {deckpath('fet_<corner>')}",
                     "ron_full_w": {c: {t: {v: float(ron[c][t][v][0] if DEV[d] == "n" else ron[c][t][v][-1]) for v in ron[c][t]} for t in ron[c]} for c in CORNERS},
                     "width_spread_tt27_1p8": vspread, "width_spread_note": "R*W at W=0.42 and 5 um relative to W=1, at the fully-on end; micro-binned models",
                     "leak_A_per_um": {c: {t: res[c]["leak"][d][t] for t in res[c]["leak"][d]} for c in CORNERS},
                     "leak_source": f"W=1 um, gate off, |VDS|=VDD, source at bulk; {deckpath('fet_<corner>')}",
                     "caps": res["tt"]["caps"][d], "caps_by_corner": {c: res[c]["caps"][d] for c in CORNERS},
                     "caps_note": "AC 1 MHz small-signal, W=1 um L=Lmin, tt/others; gate-on: |VGS|=1.8, S=D=B=0; off: 0 V. Keys 0/0.9/1.8 = drain reverse bias V. "
                                  "cgg_* per um of width in F; cgd_off_w gate-drain cap with the gate off (overlap plus residual intrinsic, so above cov_w/2) F/um; cov_w = both overlaps; cj_area F/um^2 and cj_perim F/um drain junction; c_drain_fixed_w F/um "
                                  "(overlap + gate-edge sidewall) per um. cj_* assume unshared drain, ad/pd fitted by difference of 3 runs"}
        card["switch"] = sw
        card["caps_note"] = "glut cgg_w is intrinsic only. Total on-gate cap = AC cgg_on_w. fT_with_overlap = gm/(2 pi (cgg_w + Cov)), with Cov the AC-minus-table difference (largest at short L)."
        card["gamma"] = {"data": gamma(), "unit": "1", "source": f"S_id/(4 k T gm) by ngspice .noise at 1, 10, 100 GHz, smallest of the three, vds 0.9, gm/Id 10 at each L; {deckpath('gamma_tt')}",
                             "corner": "tt, 27 C", "note": "as the kit model reports it (BSIM4 tnoimod 1); not compared with silicon"}
    if run("logic"):
        with ThreadPoolExecutor(JOBS) as ex:
            lr = dict(zip(CORNERS, ex.map(logic, CORNERS)))
        pts = [lr[c][t][v][f] for c in lr for t in lr[c] for v in lr[c][t] for f in lr[c][t][v]]
        expect("logic", "flavor x corner x temp x VDD points", len(pts), len(FLAV) * len(CORNERS) * len(TEMPS) * len(VDDS))
        expect("logic", "points with every FO, energy, Cin and latch value finite and positive", sum(all(math.isfinite(z) and z > 0 for z in q.values())
               and {"tp_fo4", "tp_fo2", "E_fo4_cycle", "cin_F", "tau0", "tau_cl2fF", "latch_G_S", "latch_C0_F"} <= set(q) for q in pts), len(pts))
        expect("logic", "latch fits with at least 10 points", sum(min(q["tau_fit_points_cl0"], q["tau_fit_points_cl2"]) >= 10 for q in pts), len(pts))
        cl = {}
        for f in FLAV:
            fo, latch, en, cin = {}, {}, {}, {}
            for c in CORNERS:
                for t in lr[c]:
                    for v in lr[c][t]:
                        q = lr[c][t][v][f]
                        fo.setdefault(c, {}).setdefault(t, {})[v] = {k: q[k] for k in ("tp_fo4", "tp_fo2", "cin_F")}
                        latch.setdefault(c, {}).setdefault(t, {})[v] = {"tau0_s": q["tau0"], "tau_2fF_s": q["tau_cl2fF"],
                                                                        "G_S": q.get("latch_G_S"), "C0_F": q.get("latch_C0_F"),
                                                                        "fit_points": q["tau_fit_points_cl0"], "fit_points_2fF": q["tau_fit_points_cl2"]}
                        en.setdefault(c, {}).setdefault(t, {})[v] = q["E_fo4_cycle"]
            cl[f] = {"devices": FLAV[f], "wn_um": WN, "wp_um": WP, "l_um": [LM(x) for x in FLAV[f]],
                     "fo": fo, "fo_unit": "s (tp averaged over both edges); cin_F input charge of a minimum inverter / VDD",
                     "energy_fo4_cycle_J": en, "latch": latch, "latch_unit": "s, S, F; tau = (C0 + CL)/G for the minimum cross-coupled pair (Wn .42 Wp .84, L .15), drain diffusions included",
                     "source": f"ngspice tran, deck flow/kit/sky130A/decks/logic_<corner>.sp, FO4 chain, stage 2 of 5 (m=4^k), vdd 1.62/1.8/1.98, -40/27/125 C"}
        card["logic"] = cl
    if run("mc"):
        with ThreadPoolExecutor(min(JOBS, 5)) as ex:
            rr = dict(zip(DEV, ex.map(mc, DEV)))
        card["mismatch"] = rr
        card["mismatch_meta"] = {"unit": "V*um (A_VT), um (A_beta as relative beta); 'single' = one device sigma, 'pair' = difference of two (x sqrt 2, Pelgrom convention)",
                                 "source": "kit tt_mm section, ngspice agauss, VDS 0.9 V; per-device least squares of ln(I/Imean) = -(gm/Id) dVT + dbeta over 2 < gm/Id < 10 (alt window 2..6 stored); sigma_vgs_at_gmid is model-free: sigma(lnI)/(gm/Id); deck flow/kit/sky130A/decks/mc_<dev>.sp",
                                 "samples_per_size": NMC,
                                 "sizes": {d: [f"{w:g}x{l:g}" for w, l in s] for d, s in SIZES.items()}}
    if run("passive"):
        card["passives"] = passive()
    if run("wire"):
        card["wires"] = wire()
    if run("check"):
        card["checks"] = checks(card)
        card["sanity"] = sanity(card)
    card["meta"] = {"pdk": "sky130A", "pdk_root": str(PDK.parent), "ngspice": sprack.tool_version("ngspice"), "regenerate": "nix develop -c python3 aimc/flow/kit/build.py",
                    "units": "SI unless the key or unit field says otherwise; W, L, areas in um", "corners": CORNERS, "temps": list(TN.values()), "vdd": VDDS,
                    "body_bias": "gm/ID tables have the body at the source; switch R_on includes the body effect"}
    card["counts"] = {**card.get("counts", {}), **COUNTS}
    card["validity"] = {
        "rule": "errors are in card.checks, every form that was tried is stored. A form off by more than 20 % at a point is not to be used there.",
        "over_20_percent": {k: {a: round(b, 3) for a, b in v.items() if a.startswith("error") and abs(b) > 0.2} for k, v in card.get("checks", {}).items()
                            if any(a.startswith("error") and abs(b) > 0.2 for a, b in v.items())},
        "chosen_after_seeing_results": "settle_time with R at mid-step for small steps and settle_time_curve for large ones was read off these four nfet cases; it has not been tested on cases held out from that choice, nor on pfet or transmission gates.",
        "history": ["R_on was first measured with V_DS = 10 mV on 19 points, then 1 mV on 73; settle_time_curve was added after settle_time missed the large step. No constant was fitted.",
                    "A_beta was first taken as the intercept of var(dI/I) against (gm/Id)^2 and came out negative (clipped to 0) at 3 of 6 nfet sizes; replaced by a per-device fit before any check was run."]}
    card["missing"] = {
        "metal_fringe_matching": "no coefficient in the kit for drawn metal fingers; only the fixed VPP cells have one",
        "mim_bottom_plate_matching": "none in the kit",
        "published_AVT": "no published silicon A_VT for sky130 was found (two web searches); the kit's own Monte Carlo is unchecked against silicon",
        "vds0_in_gmid_tables": "gmidw's VDS axis starts at VDD/12; V_DS = 0 values are in switch.*",
        "absolute_maximum_ratings": "no stress or lifetime limit in the kit files; supply.model_valid_to is a model range",
        "layout_parasitics": "FO4, latch and switch values have device junctions but no wires or contacts",
        "asap7": ASAP7}
    if which == "all":
        complete(card)
    cf.write_text(json.dumps(card, indent=1))
    print("wrote", cf, cf.stat().st_size, "bytes")


if __name__ == "__main__":
    sys.path[:0] = [str(HERE.parent), str(HERE)]
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
