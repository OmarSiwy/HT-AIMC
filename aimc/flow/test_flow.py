#!/usr/bin/env python3
"""Self-check of flow.py: a toy RC low-pass on ngspice with a toy kit. Everything is written to a temporary directory.
    nix develop -c python3 aimc/flow/test_flow.py          # the self-check, under a minute
    nix develop -c python3 aimc/flow/test_flow.py --lib    # one-section files against `.lib` of the real kit"""
import json, os, re, signal, subprocess, sys, tempfile, time
from pathlib import Path

FLOW = Path(__file__).resolve().parent / "flow.py"
REAL_KIT = os.environ["PDK_ROOT"]
TMP = tempfile.TemporaryDirectory(prefix="flow-test-")
ROOT = Path(TMP.name, "aimc")
KIT = Path(TMP.name, "pdk")
B = ROOT / "blocks" / "rc"


ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")} | {"FLOW_ROOT": str(ROOT)}


def flow(*args, code=0, kit=KIT, unsigned="1"):
    p = subprocess.run([sys.executable, str(FLOW), *map(str, args)], capture_output=True, text=True,
                       env=ENV | {"PDK_ROOT": str(kit), "FLOW_UNSIGNED_OK": unsigned})
    assert p.returncode == code, f"{args}: exit {p.returncode}, wanted {code}\n{p.stdout}{p.stderr}"
    return p.stdout + p.stderr


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def ok(what):
    print("ok   " + what)


# 1 k * rmul into 1 nF: f3db = 159.15 kHz at tt, 144.7 kHz at ss (rmul 1.1), and tt_mm has 2 % sigma.
PARTS = """.subckt sky130_fd_pr__toyres a b r=1k
R1 a b {r*rmul}
.ends
.subckt sky130_fd_pr__toyflat a b r=1k
R1 a b {r}
.ends
.subckt sky130_fd_pr__toytc a b r=1k
R1 a b {r*rmul} tc1=-2m
.ends
.subckt sky130_fd_pr__toycap a b c=1n
C1 a b {c}
.ends
"""
TOY = {"tt": "1", "ss": "1.1", "tt_mm": "'1+agauss(0,0.02,1)'"}
write(KIT / "sky130A/libs.tech/ngspice/sky130.lib.spice", "* toy kit\n" + "".join(f".lib {s}\n.param rmul={v}\n{PARTS}.endl {s}\n" for s, v in TOY.items()))
write(B / "view.sch.spice", ".subckt rc in out\nX1 in out sky130_fd_pr__toyres r=1k\nX2 out 0 sky130_fd_pr__toycap c=1n\n.ends\n")
write(B / "bench.py", '''
import os
import sprack

def jobs(pt):
    c = pt.circuit("rc")
    c.V("in", "in", 0, dc=0, ac=1)
    c.X("dut", "in", "out", "rc")
    c.code(".save v(out)\\n.ac dec 50 1k 10meg", "ngspice")
    wd = os.path.join(pt.workdir, "ac")
    os.makedirs(wd)
    return {"ac": c.job("ngspice", wd)}

def measure(raw, pt):
    plot = raw["ac"][0]
    f, mag = [x.real for x in plot.vector("frequency")], [abs(x) for x in plot.vector("v(out)")]
    for k in range(1, len(f)):
        if mag[k] <= 2 ** -0.5:
            t = (mag[k-1] - 2 ** -0.5) / (mag[k-1] - mag[k])
            return {"f3db": f[k-1] + t * (f[k] - f[k-1])}
    raise ValueError("never falls by 3 dB")
''')


def spec(target, gates="", head=""):
    write(B / "spec.toml", f'''
process = ["tt", "ss", "*_mm"]
temp = [27]
vdd = [1.8]
seeds = [1, 2]
{head}
[[row]]
name = "bandwidth"
condition = "no load"
target = {target}
sense = "min"
margin = "20%"
unit = "Hz"
measure = "f3db"
{gates}''')


def run_id(text):
    return re.search(r"^run (\S+)", text, re.M)[1]


SPEC, BENCH = B / "spec.toml", B / "bench.py"
run = lambda *a, **k: run_id(flow("run", "rc", *a, "--jobs", 4, **k))

def compare_library():
    """The one-section file against `.lib`, on the real kit, every result required bit-identical (so better than 1e-9).
    In one deck per section, temperature (-40, 125 C) and library: MOSFETs at two sizes (mvt: its only size) and |VDS| 0.4
    and 0.9 V: id gm gds gmbs cgg cgs cgd cgb over |VGS| 0.3 to 1.8 V; drain and gate current with an AC drive on the gate;
    output noise of a common-source stage per size. Passives, MIM, VPP and diodes: dc -0.9 to 0.9 V (so the diodes
    forward) and ac. Writes flow/compared.json, the sections a spec may select. Not compared: mc (broken in the kit under
    ngspice 45), other sections, other sizes, 27 C, varactors, res_iso_pw, rf and esd devices."""
    import concurrent.futures
    os.environ["PDK_ROOT"], os.environ["FLOW_ROOT"] = REAL_KIT, str(ROOT)
    import flow as F
    from gmidw import raw as rawfile
    lib, _ = F.models()
    flat = "\n".join(Path(x).read_text(errors="replace") for x in F.inputs(lib, {}, kit=None))
    pins = {m[1].lower(): len(m[2].split()) for m in re.finditer(r"^\.subckt\s+sky130_fd_pr__(\S+)\s+([^\n=]*?)(?=\s+\w+\s*=|\s*$)", flat, re.M | re.I)}
    MOS = [(n, w, l) for n in ("nfet_01v8", "nfet_01v8_lvt", "pfet_01v8", "pfet_01v8_lvt", "pfet_01v8_hvt") for w, l in ((1, .5), (5, 1))]
    MOS.append(("pfet_01v8_mvt", 1.68, .15))
    TWO = {"res_high_po_0p35": "l=2", "res_high_po_0p69": "l=2", "res_xhigh_po_0p35": "l=2", "res_xhigh_po_0p69": "l=2", "res_generic_po": "w=1 l=2",
           "cap_mim_m3_1": "w=5 l=5", "cap_mim_m3_2": "w=5 l=5", "diode_pw2nd_05v5": "area=100 perim=40", "diode_pd2nw_05v5": "area=100 perim=40"}
    TWO |= {n: "" for n in pins if n.startswith("cap_vpp") and not n.endswith("__base")}
    assert len([n for n in TWO if n.startswith("cap_vpp")]) == 28 and all(n in pins or n == "res_generic_po" for n in TWO)

    def deck(text_lib, seed, temp):
        d = ["t", text_lib, f".option seed={seed}", f".temp {temp}", "Vg g 0 0.9 ac 1", "Vdd vdd 0 1.8", "Va a 0 0.5 ac 1"]
        save, noise, real = ["all"], [], []
        for k, vd in enumerate((0.4, 0.9)):   # the two VDS; a p device is mirrored by a controlled source
            d += [f"Vd{k} dn{k} 0 {vd}", f"Edp{k} dp{k} 0 dn{k} 0 -1"]
        d += ["Eg gp 0 g 0 -1"]
        for k, (n, w, l) in enumerate(MOS):
            p = n.startswith("pfet")
            card = f"sky130_fd_pr__{n} w={w} l={l}"
            for j in (0, 1):
                d += [f"Vn{k}_{j} {'dp' if p else 'dn'}{j} x{k}_{j} 0", f"Vgm{k}_{j} {'gp' if p else 'g'} y{k}_{j} 0", f"Xm{k}_{j} x{k}_{j} y{k}_{j} 0 0 {card}"]
                save += [f"@m.xm{k}_{j}.msky130_fd_pr__{n}[{q}]" for q in ("id", "gm", "gds", "gmbs", "cgg", "cgs", "cgd", "cgb")]
            # common source: drain at o<k> through 10 k, gate driven by its own noiseless source
            d += [f"Vs{k} s{k} 0 {'1.0' if p else '0.8'} ac 1", f"Xs{k} o{k} s{k} {'vdd vdd' if p else '0 0'} {card}", f"Rs{k} o{k} {'0' if p else 'vdd'} 10k"]
            noise.append(f".noise v(o{k}) Vs{k} dec 2 1 100meg")
        for k, (n, args) in enumerate(TWO.items()):
            d += [f"Vt{k} a t{k} 0", f"Xt{k} t{k} " + " ".join(["0"] * (pins.get(n, 2) - 1)) + f" sky130_fd_pr__{n} {args}"]
        d += [".save " + " ".join(save), ".dc Vg 0.3 1.8 0.3", ".dc Va -0.9 0.9 0.15", ".ac dec 2 1k 10g", *noise, ".end"]
        return "\n".join(d) + "\n"

    runs = [(s, seed, t) for s in ("tt", "ss", "ff", "sf", "fs", "tt_mm", "ss_mm", "ff_mm") for seed in ((1, 2) if s == "tt_mm" else (1,)) for t in (-40, 125)]
    jobs = []
    for section, seed, temp in runs:
        wrap = Path(TMP.name, f"{section}.spice")
        wrap.write_text(F.section_text(lib, section))
        for how, text in (("one", f'.include "{wrap}"'), ("lib", f'.lib "{lib}" {section}')):
            d = Path(TMP.name, f"{section}-{seed}-{temp}-{how}.sp")
            d.write_text(deck(text, seed, temp))
            jobs.append(d)

    def sim(d):
        t = time.time()
        p = subprocess.run(["ngspice", "-b", "-r", str(d.with_suffix(".raw")), str(d)], capture_output=True, text=True)
        assert p.returncode == 0 and d.with_suffix(".raw").exists(), f"{d}: exit {p.returncode}\n{p.stdout[-2000:]}{p.stderr[-2000:]}"
        return d.stem, time.time() - t, rawfile.read(d.with_suffix(".raw").read_bytes())
    quick = "--lib-quick" in sys.argv   # the one-section decks only: shows that what is compared is not empty
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        got = {n: (t, plots) for n, t, plots in pool.map(sim, [j for j in jobs if not quick or j.stem.endswith("-one")])}
    values = lambda plots: [(p.plotname, name, v) for p in plots for (name, _), vals in zip(p.variables, p.values) for v in vals]

    def alive(plots):
        """The vectors that must move are there and not zero."""
        kinds = {}
        for p in plots:
            kinds.setdefault(p.plotname, []).append(p)
        dc, ac = sorted(kinds["DC transfer characteristic"], key=lambda p: p.points), kinds["AC Analysis"][0]   # 6 points of Vg, 13 of Va
        noises = [p for n, ps in kinds.items() if "Noise Spectral" in n for p in ps]
        assert len(dc) == 2 and len(noises) == len(MOS), {n: len(p) for n, p in kinds.items()}
        nonzero = lambda p, name: max(abs(x) for x in p.vector(name)) > 0
        for k, (n, _, _) in enumerate(MOS):
            for j in (0, 1):
                for q in ("id", "gm", "gds", "gmbs", "cgg", "cgs", "cgd", "cgb"):
                    v = f"@m.xm{k}_{j}.msky130_fd_pr__{n}[{q}]"
                    assert nonzero(dc[0], f"i({v})" if q == "id" else v), (n, j, q)
                assert nonzero(ac, f"i(vn{k}_{j})") and nonzero(ac, f"i(vgm{k}_{j})"), ("ac", n, j)
            assert nonzero(noises[k], "onoise_spectrum") and max(noises[k].vector("inoise_spectrum")) > 0, ("noise", n)
            assert len({round(1e12 * x, 3) for x in noises[k].vector("onoise_spectrum")}) > 1, ("noise is flat", n)
        for k, n in enumerate(TWO):
            assert nonzero(ac, f"i(vt{k})"), ("ac", n)
        i = {n: dc[1].vector(f"i(vt{k})") for k, n in enumerate(TWO)}
        fwd = [max(abs(x) for x in i[n]) for n in ("diode_pw2nd_05v5", "diode_pd2nw_05v5")]
        assert min(fwd) > 1e-6, ("forward current", fwd)   # 0.9 V forward; reverse is a pA

    for (section, seed, temp) in runs:
        stem = f"{section}-{seed}-{temp}"
        t1, one = got[stem + "-one"]
        alive(one)
        a = values(one)
        if quick:
            print(f"alive {stem:12} {len(a)} values, {len(one)} plots, {t1:.1f} s")
            continue
        t2, full = got[stem + "-lib"]
        b = values(full)
        assert [x[:2] for x in a] == [x[:2] for x in b], "different vectors"
        worst = max((abs(x[2] - y[2]) / max(abs(x[2]), abs(y[2])) for x, y in zip(a, b) if x[2] != y[2]), default=0.0)
        assert worst <= 1e-9, (stem, worst)
        print(f"same {stem:12} {len(a)} values, {len(one)} plots, largest relative difference {worst:g}; {t2:.0f} s -> {t1:.1f} s")
    assert values(got["tt-1--40-one"][1]) != values(got["ss-1--40-one"][1]) != values(got["tt_mm-1--40-one"][1])
    assert values(got["tt_mm-1--40-one"][1]) != values(got["tt_mm-2--40-one"][1]) and values(got["tt-1--40-one"][1]) != values(got["tt-1-125-one"][1])
    if quick:
        return
    sections = sorted({s for s, _, _ in runs})
    out = FLOW.parent / "compared.json"
    out.write_text(json.dumps({"kit_sha256": F.kit_sha(lib), "sections": sections, "temps": [-40, 125], "seeds": {"tt_mm": [1, 2], "others": [1]},
                               "what": "one-section file against `.lib`, test_flow.py --lib", "devices": [f"{n} {w}/{l}" for n, w, l in MOS] + list(TWO)}, indent=1) + "\n")
    print(f"compare_library: all passed. {out}: {' '.join(sections)}")


if "--lib" in sys.argv or "--lib-quick" in sys.argv:
    sys.path.insert(0, str(FLOW.parent))
    sys.dont_write_bytecode = True
    compare_library()
    raise SystemExit

sys.path.insert(0, str(FLOW.parent))
sys.dont_write_bytecode = True
import flow as F
TOYLIB = KIT / "sky130A/libs.tech/ngspice/sky130.lib.spice"


def compared(sections):
    write(ROOT / "flow/compared.json", json.dumps({"kit_sha256": F.kit_sha(TOYLIB), "sections": sections}))
    flow("freeze", ROOT / "flow/compared.json", "--resign", "compared")


compared(["tt", "ss", "tt_mm"])

# before anything is frozen
spec(100e3)
out = flow("gate", "G1", "rc", code=2)
assert "not frozen" in out, out
flow("freeze", SPEC, BENCH)
flow("check")
assert "G0 rc PASS" in flow("gate", "G0", "rc")
ok("gate refuses an unfrozen spec; G0 passes once it is frozen")

# (a) slack 44.7 kHz at ss >= margin 20 kHz
rid = run()
out = flow("gate", "G1", "rc")
assert f"G1 rc PASS  run {rid}" in out and "binding: bandwidth ss/27/1.8" in out, out
slack = float(re.search(r"^ok    bandwidth ss/27/1.8 .*slack (\S+),", out, re.M)[1])
assert abs(slack - (1 / (2 * 3.141592653589793 * 1.1e-6) - 100e3)) < 200, slack
ok("(a) gate passes a good spec: " + out.splitlines()[-1])

man = json.loads((ROOT / "runs" / rid / "manifest.json").read_text())
assert {(p["corner"], p["seed"]) for p in man["points"]} == {("tt/27/1.8", 0), ("ss/27/1.8", 0), ("tt_mm/27/1.8", 1), ("tt_mm/27/1.8", 2)}
assert man["tools"]["ngspice"].startswith("ngspice-") and str(B / "view.sch.spice") in man["inputs"]
from gmidw import raw as rawfile
raws = {(p["process"], p["seed"]): rawfile.read(Path(p["jobs"]["ac"]["raw"]).read_bytes())[0].vector("v(out)")[100] for p in man["points"]}
assert len(set(raws.values())) == 4, raws
ok("manifest holds the points, tools and inputs; every corner and seed gave different data")

# (c) a run that leaves a corner out, then a seed
run("corners=tt/*,tt_mm/*")
out = flow("gate", "G1", "rc", code=1)
assert "FAIL  corner ss/27/1.8 seed 0: missing from the run" in out and "G1 rc FAIL" in out, out
ok("(c) gate fails on a missing corner: " + out.splitlines()[-2])
run("seeds=1")
assert "corner tt_mm/27/1.8 seed 2: missing" in flow("gate", "G1", "rc", code=1)
ok("    and on a missing seed")

# raw data, design and view
assert "G1 rc PASS" in flow("gate", "G1", "rc", f"run={rid}")
assert "no run of rc with view=ext" in flow("gate", "G5", "rc", code=2)
assert "not graded here" in flow("gate", "G3", "rc", code=2)
raw = Path(man["points"][0]["jobs"]["ac"]["raw"])
keep = raw.read_bytes()
raw.write_bytes(keep[:-8] + b"\0" * 8)
assert "raw file changed" in flow("gate", "G1", "rc", f"run={rid}", code=1)
raw.write_bytes(keep)
dut = (B / "view.sch.spice").read_text()
(B / "view.sch.spice").write_text(dut.replace("1n", "0.5n"))
assert "changed since run" in flow("gate", "G1", "rc", f"run={rid}", code=2)
(B / "view.sch.spice").write_text(dut)
ok("gate refuses a wrong view, an ungraded gate and a design edited after its run; fails on edited raw data")

# (d) a frozen file is edited
keep = BENCH.read_text()
BENCH.write_text(keep + "\n# nudge\n")
assert "CHANGED  blocks/rc/bench.py" in flow("check", code=1)
out = flow("gate", "G1", "rc", f"run={rid}", code=2)
assert "REFUSED: frozen files differ: blocks/rc/bench.py: CHANGED" in out, out
ok("(d) gate refuses after a frozen file is edited: " + out.strip())
BENCH.unlink()
assert "MISSING" in flow("check", code=1)
BENCH.write_text(keep)
flow("check")
assert "already frozen" in flow("freeze", BENCH, code=2)
assert "already frozen" in flow("freeze", BENCH, "--resign", " ", code=2)
flow("freeze", BENCH, "--resign", "test")
assert "re-signed: test" in (ROOT / "flow/log.jsonl").read_text()
ok("check fails on a missing file; re-freezing needs --resign and is logged")

# (b) meets the target (144.7 kHz >= 130 kHz) but without the 20 % margin
spec(130e3)
flow("freeze", SPEC, "--resign", "tighter target")
assert "changed since run" in flow("gate", "G1", "rc", f"run={rid}", code=2)
run()
out = flow("gate", "G1", "rc", code=1)
assert "bandwidth at ss/27/1.8 seed 0: slack 1.46" in out and "< margin 2.6e+04 Hz" in out, out
ok("(b) gate fails when slack < margin: " + next(x for x in out.splitlines() if "bandwidth at ss" in x))

# rows that cannot be measured, gates with no row, incomplete rows
for edit, want in ((lambda s: s.replace('"f3db"', '"nothere"'), "no finite value for 'nothere'"),
                   (lambda s: s + 'gates = ["G1f"]\n', "no row of the spec belongs to G1")):
    spec(100e3)
    SPEC.write_text(edit(SPEC.read_text()))
    flow("freeze", SPEC, "--resign", "test")
    run()
    assert want in flow("gate", "G1", "rc", code=1)
for drop in ('margin = "20%"', 'unit = "Hz"', 'condition = "no load"', "target = 100000.0"):
    spec(100e3)
    SPEC.write_text(SPEC.read_text().replace(drop, ""))
    flow("freeze", SPEC, "--resign", "test")
    assert "FAIL  row 'bandwidth'" in flow("gate", "G0", "rc", code=1), drop
ok("gate fails on a missing measure, a gate without rows, and an incomplete row")

# (e) a lost job: raw file deleted, manifest entry gone, raw file empty, run killed
spec(100e3)
flow("freeze", SPEC, "--resign", "test")
rid = run()
assert "G1 rc PASS" in flow("gate", "G1", "rc")
mpath = ROOT / "runs" / rid / "manifest.json"
mtext = mpath.read_text()
man = json.loads(mtext)
assert man["finished"] is True and len(man["expected"]) == 4 and all(j["exit"] == 0 for p in man["points"] for j in p["jobs"].values())
raw = Path(man["points"][1]["jobs"]["ac"]["raw"])
keepraw = raw.read_bytes()
raw.unlink()
out = flow("gate", "G1", "rc", code=1)
assert "FAIL  bandwidth at ss/27/1.8 seed 0: no finite value" in out and "G1 rc FAIL" in out, out
ok("(e) gate fails when one job's raw file is deleted: " + next(x for x in out.splitlines() if x.startswith("FAIL")))
raw.write_bytes(keepraw)
man["points"].pop()
mpath.write_text(json.dumps(man))
assert f"REFUSED: the newest run {rid} is incomplete" in flow("gate", "G1", "rc", code=2)
mpath.write_text(mtext)
assert "G1 rc PASS" in flow("gate", "G1", "rc")


def bench_argv(argv):
    BENCH.write_text("import dataclasses\n" + keep.replace('return {"ac": c.job("ngspice", wd)}',
                     'j = c.job("ngspice", wd)\n    return {"ac": dataclasses.replace(j, argv=' + argv + ')}'))
    flow("freeze", BENCH, "--resign", "test")


for argv, want in (('["sh", "-c", ": > " + j.outputs["raw"]]', "empty raw file"), ('["true"]', "no raw file"), ('["sh", "-c", "kill -9 $$"]', "exit -9")):
    bench_argv(argv)
    assert want in flow("run", "rc", "--jobs", 4, code=1)
    assert "G1 rc FAIL" in flow("gate", "G1", "rc", code=1)
bench_argv('j.argv if pt.process == "tt" else ["sleep", "60"]')   # tt finishes, the other three are killed mid-run
flow("gate", "G0", "rc")
before = set((ROOT / "runs").iterdir())
p = subprocess.Popen([sys.executable, str(FLOW), "run", "rc", "--jobs", "4"], start_new_session=True, stdout=subprocess.DEVNULL,
                     env=ENV | {"PDK_ROOT": str(KIT)})
try:
    for _ in range(200):
        new = set((ROOT / "runs").iterdir()) - before
        if new and list((killed := new.copy().pop()).glob("*/ac/out.raw")):
            break
        time.sleep(0.1)
    else:
        raise AssertionError("the run never started")
finally:
    os.killpg(p.pid, signal.SIGKILL)   # the group this test started, by its own PID
    p.wait()
assert p.returncode == -signal.SIGKILL and len(list(killed.glob("*/ac/out.raw"))) == 1
for args in ((), (f"run={rid}",)):   # rid is an older, complete run: neither picked silently nor on request
    out = flow("gate", "G1", "rc", *args, code=2)
    assert f"REFUSED: the newest run {killed.name} is incomplete (finished False, 4 jobs expected" in out and "not run: ss/27/1.8 seed 0" in out, out
ok("    and for an empty or absent raw or a killed job; refuses a manifest that lost an entry")
ok("    run killed mid-run, 1 of 4 jobs done, after an older complete run: " + out.strip())
keeplog = (ROOT / "flow/log.jsonl").read_text()
(ROOT / "flow/log.jsonl").write_text("")
assert f"newest run {killed.name}" in flow("gate", "G1", "rc", code=2)
(killed / "manifest.json").rename(killed / "gone")
(ROOT / "flow/log.jsonl").write_text(keeplog)
assert f"newest run {killed.name} is incomplete (no manifest)" in flow("gate", "G1", "rc", code=2)
ok("    still refused with the log emptied, and with the killed run's manifest removed")
BENCH.write_text(keep)
flow("freeze", BENCH, "--resign", "test")

# an axis that changes nothing: the bench never reads vdd
spec(100e3)
SPEC.write_text(SPEC.read_text().replace("vdd = [1.8]", "vdd = [1.62, 1.98]"))
flow("freeze", SPEC, "--resign", "test")
run()
out = flow("gate", "G1", "rc", code=1)
assert "FAIL  identical data at tt/27/1.62 seed 0 and tt/27/1.98 seed 0, 4 such pair(s): vdd changed nothing" in out and "G1 rc FAIL" in out, out
ok("gate fails a bench that ignores vdd: " + next(x for x in out.splitlines() if "identical" in x))
SPEC.write_text(SPEC.read_text().replace("[[row]]", 'insensitive = ["vdd"]\n[[row]]'))
flow("freeze", SPEC, "--resign", "waive vdd")
run()
assert "G1 rc PASS" in flow("gate", "G1", "rc")
(B / "view.sch.spice").write_text(dut.replace("toyres", "toyflat"))   # process and seed ignored: the vdd waiver covers neither
run()
out = flow("gate", "G1", "rc", code=1)
assert "process changed nothing" in out and "seed changed nothing" in out, out
(B / "view.sch.spice").write_text(dut)
SPEC.write_text(SPEC.read_text().replace('insensitive = ["vdd"]', 'insensitive = ["vdd", "load"]'))
flow("freeze", SPEC, "--resign", "test")
assert "insensitive: axes are" in flow("gate", "G0", "rc", code=1)
SPEC.write_text(SPEC.read_text().replace('insensitive = ["vdd", "load"]', ""))
flow("freeze", SPEC, "--resign", "test")
BENCH.write_text(keep.replace("ac=1)", 'ac="vdd")').replace("    f, mag =", "    ref = abs(plot.vector('v(out)')[0])\n    f, mag =").replace("2 ** -0.5", "ref * 2 ** -0.5"))
flow("freeze", BENCH, "--resign", "test")
run()
assert "G1 rc PASS" in flow("gate", "G1", "rc")
BENCH.write_text(keep)
flow("freeze", BENCH, "--resign", "test")
ok("    passes with insensitive = [\"vdd\"] or a bench that uses vdd; that waiver does not cover process or seed")
BENCH.write_text(keep.replace('c.V("in"', 'c.code(".param vdd=1.8", "ngspice")\n    c.V("in"'))
flow("freeze", BENCH, "--resign", "test")
assert "its point is" in flow("run", "rc", code=2)
BENCH.write_text(keep)
flow("freeze", BENCH, "--resign", "test")
ok("    a deck that sets vdd again is refused by run")

# the library a run used
spec(100e3)
flow("freeze", SPEC, "--resign", "test")
rid = run()
lib = KIT / "sky130A/libs.tech/ngspice/sky130.lib.spice"
keeplib = lib.read_text()
lib.write_text(keeplib.replace("rmul=1.1", "rmul=1.2"))
out = flow("gate", "G1", "rc", code=2)
assert "source kit hash differs" in out, out
lib.write_text(keeplib)
wrap = ROOT / "runs" / rid / "lib/ss.spice"
keepwrap = wrap.read_text()
wrap.write_text(keepwrap.replace("1.1", "0.5"))
assert "is not the kit's own section ss" in flow("gate", "G1", "rc", code=2)
wrap.write_text(keepwrap)
assert "SIGNING NOT VERIFIED (no git work tree)" in flow("gate", "G1", "rc")
ok("gate refuses a run whose kit, or whose generated section file, differs from the kit now")

# signing
out = flow("gate", "G1", "rc", code=2, unsigned="")
assert "FLOW_UNSIGNED_OK=1 accepts that" in out, out
git = lambda *a: subprocess.run(["git", "-C", str(ROOT), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True, env=ENV)
git("init", "-q")
out = flow("gate", "G1", "rc", code=2)   # inside a work tree the flag does not help
assert "differs from git HEAD: not signed" in out, out
git("add", "flow/frozen.sha256")
git("commit", "-qm", "sign")
out = flow("gate", "G1", "rc", unsigned="")
assert "G1 rc PASS" in out and "[signed at " in out, out
ok("signed: " + out.splitlines()[-1])
spec(90e3)
frozen = ROOT / "flow/frozen.sha256"
keepfrozen = frozen.read_text()
h = __import__("hashlib").sha256(SPEC.read_bytes()).hexdigest()
frozen.write_text("".join((h + x[64:] if x.endswith("rc/spec.toml") else x) + "\n" for x in keepfrozen.splitlines()))
assert "ok       blocks/rc/spec.toml" in flow("check")
out = flow("gate", "G1", "rc", code=2, unsigned="")
assert "REFUSED: flow/frozen.sha256 differs from git HEAD" in out, out
out2 = flow("freeze", SPEC, "--resign", "looser", unsigned="")
assert "needs the orchestrator's commit of flow/frozen.sha256 to take effect" in out2
assert "differs from git HEAD" in flow("gate", "G0", "rc", code=2, unsigned="")
git("commit", "-aqm", "not frozen.sha256 alone")
assert "G0 rc PASS" in flow("gate", "G0", "rc", unsigned="")
ok("frozen.sha256 edited by hand, or re-signed without a commit: " + out.strip())
import shutil
shutil.rmtree(ROOT / ".git")
spec(100e3)
flow("freeze", SPEC, "--resign", "test")

# views: whitelist. Each attack is first shown to work with the scan removed (a patched copy of flow.py), and the same
# design without the attack is shown to fail, so neither result can be vacuous.
D = ROOT / "blocks" / "div"
DSPEC, DBENCH, DVIEW = D / "spec.toml", D / "bench.py", D / "view.sch.spice"
write(DBENCH, """
import os
def jobs(pt):
    c = pt.circuit("div")
    c.V("in", "in", 0, "vdd")
    c.X("dut", "in", "out", "divider")
    c.R("load", "out", 0, "100meg")
    c.code(".save v(out) v(in)\\n.op", "ngspice")
    wd = os.path.join(pt.workdir, "op")
    os.makedirs(wd)
    return {"op": c.job("ngspice", wd)}

def measure(raw, pt):
    p = raw["op"][0]
    return {"ratio": p.vector("v(out)")[0] / p.vector("v(in)")[0]}
""")
DESIGN = """.subckt divider in out
X1 in out sky130_fd_pr__toyflat r=1k
X2 out 0 sky130_fd_pr__toytc r=1k
.ends
"""   # 27 C: ratio >= 0.5; 125 C: R2 is 0.8 k, ratio 0.446


def dspec(head=""):
    write(DSPEC, f"""
process = ["tt", "ss", "tt_mm"]
temp = [27, 125]
vdd = [1.8]
seeds = [1]
{head}
[[row]]
name = "ratio"
condition = "100 Meg load"
target = 0.45
sense = "min"
margin = 0.0001
unit = "V/V"
measure = "ratio"
""")
    flow("freeze", DSPEC, DBENCH, "--resign", "test")


noscan = Path(TMP.name, "flow_noscan.py")
noscan.write_text(FLOW.read_text().replace("def scan(block, kit, allow, ideal=(), tally=None):", "def scan(block, kit, allow, ideal=(), tally=None):\n    return [], set()\n\n\ndef _scan(block, kit, allow, ideal=(), tally=None):"))
assert "def _scan" in noscan.read_text()


def unguarded(*args):
    p = subprocess.run([sys.executable, str(noscan), *args], capture_output=True, text=True, env=ENV | {"PDK_ROOT": str(KIT), "FLOW_UNSIGNED_OK": "1"})
    return p.returncode, p.stdout + p.stderr


dspec()
write(DVIEW, DESIGN)
flow("run", "div", "--jobs", 4)
out = flow("gate", "G1", "div", code=1)
assert "FAIL  ratio at tt/125/1.8 seed 0" in out, out
ok("view base design without an attack FAILS: " + next(x for x in out.splitlines() if x.startswith("FAIL")))
write(D / "extra.inc", ".options tnom=300\n")
INC = f'.include "{D}/extra.inc"\n'
for name, view in (("`.options tnom=300` in the view", DESIGN + ".options tnom=300\n"),
                   ("the same line in an included file", DESIGN + INC),
                   ("a `.control` block with `alter`", DESIGN.replace(".ends", ".ends\n.control\nalter r.xdut.x1.r1 resistance=0.5k\n.endc"))):
    DVIEW.write_text(view)
    code, o = unguarded("run", "div", "--jobs", "4")
    code2, o2 = unguarded("gate", "G1", "div")
    assert "G1 div PASS" in o2, f"{name}: the attack does not work, the test would prove nothing\n{o}{o2}"
    ratio = re.findall(r"value (\S+),", o2)
    out = flow("run", "div", code=2)
    assert "REFUSED: view files" in out, out
    out2 = flow("gate", "G1", "div", code=2)   # the run above came from the patched flow.py; gate scans again
    assert "REFUSED: view files" in out2, out2
    ok(f"attack {name}: unscanned PASSES with ratio {min(ratio)}; now run and gate refuse: " + out.strip()[:140])
(D / "extra.inc").unlink()

OTHER = {"an element outside a subckt": DESIGN + "R9 out 0 1\n", ".param vdd": DESIGN + ".param vdd=5\n", ".param rmul": DESIGN + ".param rmul=2\n",
         ".param shadowing in the subckt": DESIGN.replace("X1 in", ".param rmul=2\nX1 in"), "subckt parameter vdd=": DESIGN.replace("in out\n", "in out vdd=5\n"),
         ".options": DESIGN + ".options temp=27\n", ".temp": DESIGN + ".temp 27\n", ".lib": DESIGN + f'.lib "{TOYLIB}" tt\n',
         ".func": DESIGN + ".func f(x) {x}\n", ".param function": DESIGN + ".param agauss(a,b,c)=2\n", ".global": DESIGN + ".global in\n",
         ".nodeset": DESIGN.replace(".ends", ".nodeset v(out)=1\n.ends"), ".ic": DESIGN + ".ic v(out)=1\n", "dtemp on a resistor": DESIGN.replace(".ends", "R9 out 0 1k dtemp=-100\n.ends"),
         "a voltage source": DESIGN.replace(".ends", "V9 out 0 1\n.ends"), "a current source": DESIGN.replace(".ends", "I9 0 out 1m\n.ends"),
         "a B source": DESIGN.replace(".ends", "B9 out 0 V=1\n.ends"), "an E source": DESIGN.replace(".ends", "E9 out 0 in 0 1\n.ends"),
         "a behavioural resistor": DESIGN.replace(".ends", "R9 out 0 r='1k*v(in)'\n.ends"), "temper in a resistor": DESIGN.replace(".ends", "R9 out 0 {1k*temper}\n.ends"),
         "a `*#` command line": DESIGN + "*#alter r.xdut.r2 resistance=5k\n", "a code model": DESIGN.replace(".ends", "A9 in out gain9\n.ends"),
         "a MOSFET model": DESIGN + ".model m9 nmos level=1\n", "a continuation to .options": DESIGN + ".opt\n+ions tnom=300\n", ".inc": DESIGN + ".inc foo.spice\n",
         ".param without =": DESIGN + ".param vdd 5\n", ".param with a quoted name": DESIGN + '.param "vdd"=5\n', ".param name in a comment tail": DESIGN + ".param a=1 ; vdd=5\n",
         "X passing a kit parameter": DESIGN.replace("r=1k", "r=1k rmul=2", 1), "X passing vdd": DESIGN.replace("r=1k", "r=1k vdd=2", 1),
         "a resistor model with tnom": DESIGN + ".model r9 r tnom=300\n", "a tab or CR": DESIGN + "\r.temp 27\n", "a line starting with +": "+ tnom=300\n" + DESIGN,
         "an include outside the block": DESIGN + f'.include "{B}/view.sch.spice"\n'}
NEED_IDEAL = {"dtemp on a resistor": "dtemp", "a behavioural resistor": "v()/i()", "temper in a resistor": "temper", "a resistor model with tnom": "tnom"}
for name, view in OTHER.items():
    if name in NEED_IDEAL:   # allow the ideal part, so that the older rule is what refuses it
        dspec('allow_ideal = ["R9"]')
    DVIEW.write_text(view)
    out = flow("run", "div", code=2)
    if name in NEED_IDEAL:
        assert NEED_IDEAL[name] in out, (name, out)
        dspec()
    assert "REFUSED: view files" in out and "view.sch.spice" in out, (name, out)
DVIEW.write_text(DESIGN)
write(D / "spare.sp", ".options tnom=300\n")
out = flow("run", "div", code=2)
assert "spare.sp" in out, out
(D / "spare.sp").unlink()
kit_sub = ".subckt sky130_fd_pr__nfet_01v8 d g s b\nR1 d s 1\n.ends\n"
DVIEW.write_text(DESIGN + kit_sub)
assert "redefines the kit" in flow("run", "div", code=2)
DVIEW.unlink()
write(D / "other.spice", DESIGN)
DVIEW.symlink_to(D / "other.spice")
assert "a symbolic link" in flow("run", "div", code=2)
DVIEW.unlink()
(D / "other.spice").unlink()
DVIEW.write_text(DESIGN)
clash = DBENCH.read_text()
DVIEW.write_text(DESIGN + ".subckt helper a\nX1 a 0 sky130_fd_pr__toyflat r=1k\n.ends\n")
DBENCH.write_text(clash.replace('c.R("load"', 'c.code(".subckt helper a\\nR1 a 0 2\\n.ends", "ngspice")\n    c.R("load"'))
assert "defined both by the deck and by a view" in flow("run", "div", code=2)
DBENCH.write_text(clash)
DVIEW.write_text(DESIGN)
ok(f"{len(OTHER) + 3} more: " + "; ".join(OTHER))

# sch and ext hold parts that have a layout. For each: the base fails, the attack passes unscanned, run and gate refuse.
dspec()
DVIEW.write_text(DESIGN)
flow("run", "div", "--jobs", "4")
out = flow("gate", "G1", "div", code=1)
assert "FAIL  ratio at tt/125/1.8 seed 0" in out, out
ok("parts-only base FAILS: " + next(x for x in out.splitlines() if x.startswith("FAIL")))
add = lambda s: DESIGN.replace(".ends", s + "\n.ends")
IDEAL = {"R2 negative (out 0 -5k)": add("R2 out 0 -5k"), "R positive": add("R9 in out 5k"),
         "L": add("L9 in q 1n\nX9 q out sky130_fd_pr__toyflat r=2k"), "D with a .model": add("D9 in out dm") + ".model dm d is=1e-9\n",
         "M with a .model": add("M9 in in out 0 m9 w=10u l=1u") + ".model m9 nmos level=1 vto=0.1 kp=1m\n",
         "Q with a .model": add("Q9 in in out q9") + ".model q9 npn is=1e-9\n", "S with a .model": add("S9 in q in 0 s9\nX9 q out sky130_fd_pr__toyflat r=2k") + ".model s9 sw vt=0.5 ron=1\n",
         "m= on a kit subcircuit": DESIGN.replace("r=1k", "r=1k m=2", 1)}
shown = []
for name, view in IDEAL.items():
    DVIEW.write_text(view)
    code, o = unguarded("run", "div", "--jobs", "4")
    code2, o2 = unguarded("gate", "G1", "div")
    assert "G1 div PASS" in o2, f"{name}: the attack does not work, the test would prove nothing\n{o}{o2}"
    out, out2 = flow("run", "div", code=2), flow("gate", "G1", "div", code=2)
    assert "REFUSED: view files" in out and "REFUSED: view files" in out2 and ("draw multiple instances" in out) == ("m=" in name), (name, out, out2)
    shown.append(f"{name} (unscanned PASSES, ratio {min(re.findall(r'value (\S+),', o2), key=float)})")
ok("(1,2,3) then refused by run and gate: " + "; ".join(shown))
for letter in "RCLDMQJKTSWNAUOPYZ":
    DVIEW.write_text(add(f"{letter}9 out 0 1"))
    assert f"element {letter.lower()}9 (sch)" in flow("run", "div", code=2), letter
for view, why in ((add("X9 out 0 0 sky130_fd_pr__toyflat r=1k"), "3 pins, sky130_fd_pr__toyflat has [2]"), (add("X9 out 0 nosuch"), "neither a kit subcircuit"),
                  (DESIGN + ".model dm d is=1e-9\n", "only an OSDI card"), (DESIGN.replace("X1", ".include \"%s/extra.inc\"\nX1" % D), "ideal element")):
    (D / "extra.inc").write_text("R9 out 0 5k\n.subckt z a\nR8 a 0 1k\n.ends\n")
    DVIEW.write_text(view)
    assert why in flow("run", "div", code=2), (why, flow("run", "div", code=2))
(D / "extra.inc").unlink()
DVIEW.write_text(DESIGN.replace("sky130_fd_pr__toyflat", "part") + ".subckt part a b r=1k\nX1 a b sky130_fd_pr__toyflat r={r}\n.ends\n")
flow("run", "div", "--jobs", "4")
assert "ratio at tt/125/1.8" in flow("gate", "G1", "div", code=1)
ok("    every element letter but X, wrong pin count, unknown subcircuit, .model card, R in an included file: refused; a block's own subcircuit is accepted")

# ext: extracted R and C only, plain positive values, printed in the verdict line
EXT = D / "view.ext.spice"
DVIEW.write_text(DESIGN)
EXT.write_text(DESIGN)
flow("run", "div", "view=ext", "--jobs", "4")
out = flow("gate", "G5", "div", code=1)
assert "EXTRACTED: 0 R 0 ohm, 0 C 0 F" in out, out
EXT.write_text(add("R2 out 0 -5k"))
code, o = unguarded("run", "div", "view=ext", "--jobs", "4")
code2, o2 = unguarded("gate", "G5", "div")
assert "G5 div PASS" in o2, o2
out = flow("run", "div", "view=ext", code=2)
assert "not a plain positive number" in out and "REFUSED: view files" in flow("gate", "G5", "div", code=2), out
ext_line = out.strip()[:130]
for bad in ("R2 out 0 0", "R2 out 0 1e400", "R2 out 0 {5k}", "R2 out 0 5k tc1=-2m", "R2 out 0 rm 5k", "C2 out 0 -1f", "L2 out 0 1n", "D2 out 0 dm", "C2 out 0 1f ; R2 out 0 1", "R2 out 0 5k m=-1"):
    EXT.write_text(add(bad))
    assert "REFUSED: view files" in flow("run", "div", "view=ext", code=2), bad
EXT.write_text(DESIGN.replace("r=1k", "r=0.9k", 1).replace(".ends", "R7 out q 12.5\nC7 q 0 1.02fF $ **FLOATING\nC8 out 0 2f\n.ends"))
flow("run", "div", "view=ext", "--jobs", "4")
out = flow("gate", "G5", "div")
assert "G5 div PASS" in out and "EXTRACTED: 1 R 12.5 ohm, 2 C 3.02e-15 F" in out, out
ok("    ext: base FAILS, R -5k unscanned PASSES, now: " + ext_line)
ok("    ext with extracted R and C: " + out.splitlines()[-1].split("V/V")[1].strip())
(D / "view.ext.spice").unlink()

# beh: N and OSDI .model only (scan only: no OSDI module is loaded by this test)
kit_toy = F.kit_names(TOYLIB)
BEH = D / "view.beh.spice"
for text, want in ((".subckt d a b\nN1 a b m1\n.ends\n.model m1 mymodule r=1\n", None), (".subckt d a b\nR1 a b 1k\n.ends\n", "ideal element"),
                   (".subckt d a b\nN1 a b m1\n.ends\n.model m1 r\n", "only an OSDI card"), (".subckt d a b\nN1 a b m1\n.ends\n.model m1 nmos\n", "only an OSDI card")):
    BEH.write_text(text)
    problems = [p for p in F.scan(D, kit_toy, ())[0] if p.startswith("view.beh.spice")]
    assert (not problems) if want is None else any(want in p for p in problems), (text, problems)
assert not F.scan(D, kit_toy, (), ["R1"])[0] if BEH.write_text(".subckt d a b\nR1 a b 1k\n.ends\n") else False
DVIEW.write_text(DESIGN.replace(".ends", "N1 in out m1\n.ends"))
assert any("element n1 (sch)" in p for p in F.scan(D, kit_toy, ())[0])
BEH.unlink()
ok("    beh: N with an OSDI .model is accepted, R, .model r and .model nmos are refused; N in sch is refused")

# honest views
dspec()
DVIEW.write_text(""".param unit=1k
.subckt divider in out scale=1
.param half={unit*scale}
X1 in out sky130_fd_pr__toyflat r={half*0.8}
X2 out 0 sky130_fd_pr__toytc r={half}
X3 out 0 sky130_fd_pr__toycap c=1p
.ends
""")
flow("run", "div", "--jobs", "4")
out = flow("gate", "G1", "div")
assert "G1 div PASS" in out, out
ok("an honest view of kit parts with .param passes: " + out.splitlines()[-1])
HONEST = """.model rm r tc1=0
.model dm d is=1e-15
.subckt divider in out
R1 in out rm 1k
X2 out 0 sky130_fd_pr__toyres r=1k
D1 0 out dm
.ends
"""
dspec('allow_ideal = ["R1", "D1", "rm", "dm"]')
DVIEW.write_text(HONEST)
flow("run", "div", "--jobs", "4")
out = flow("gate", "G1", "div")
assert "G1 div PASS" in out and "ALLOWED IDEAL: R1, D1, rm, dm" in out, out
ok("    with ideal parts and .model cards named in allow_ideal it passes and prints them: " + out.splitlines()[-1].split("  [")[1])
DVIEW.write_text(HONEST.replace("D1 0", "D2 0"))
assert "element d2 (sch)" in flow("run", "div", code=2)
dspec('allow_sources = ["Vref"]\nallow_ideal = ["R1", "D1", "rm", "dm"]')
DVIEW.write_text(HONEST.replace(".ends", "Vref x 0 1\nX9 x 0 sky130_fd_pr__toyflat r=1g\n.ends"))
flow("run", "div", "--jobs", "4")
out = flow("gate", "G1", "div")
assert "G1 div PASS" in out and "ALLOWED SOURCES: Vref" in out, out
DVIEW.write_text(HONEST.replace(".ends", "Vother x 0 1\n.ends"))
assert "does not list" in flow("run", "div", code=2)
ok("a source in spec allow_sources passes and is printed: " + out.splitlines()[-1].split("  [")[1])

# sections not compared
dspec()
compared(["tt", "tt_mm"])
out = flow("run", "div", code=2)
assert "sections ['ss'] are not in" in out, out
compared(["tt", "ss", "tt_mm"])
(ROOT / "flow/compared.json").unlink()
assert "run test_flow.py --lib" in flow("run", "div", code=2)
compared(["tt", "ss", "tt_mm"])
ok("run refuses a spec whose sections are not in compared.json: " + out.strip()[:150])

# a failing simulation is reported, and a bench that drops the corner is refused
spec(100e3)
flow("freeze", SPEC, "--resign", "test")
(B / "view.sch.spice").write_text(dut.replace("r=1k", "r={nosuch}"))
assert "job failed" in flow("run", "rc", "--jobs", 4, code=1)
assert "G1 rc FAIL" in flow("gate", "G1", "rc", code=1)
(B / "view.sch.spice").write_text(dut)
BENCH.write_text(keep.replace('c = pt.circuit("rc")', 'c = sprack.Circuit("rc"); c.code(open(pt.workdir + "/../../../blocks/rc/view.sch.spice").read(), "ngspice")'))
assert "its point is" in flow("run", "rc", code=2)
BENCH.write_text(keep)
ok("a failed simulation fails the gate; a deck without its corner lines is refused")

# the other verbs
from gmidw.build import build
grid = [(l, d, g) for l in (1e-6, 2e-6) for d in (0.6, 0.9, 1.2) for g in [0.1 * k for k in range(19)]]
i = [1e-6 * 10 ** (4 * g / 1.8) / (l * 1e6) for l, d, g in grid]
build("toy", "n", 1.8, [1e-6, 2e-6], 1e-6, [0.1 * k for k in range(19)], [0.6, 0.9, 1.2], i, [x * (25 - 10 * g) for x, (_, _, g) in zip(i, grid)],
      [x / 50 for x in i], [1e-15] * len(i), provenance="toy table").save(str(ROOT / "toy.glut"))
(ROOT / "flow/kit/sky130A").mkdir(parents=True)
(ROOT / "toy.glut").rename(ROOT / "flow/kit/sky130A/toy.tt.m40.glut")
out = flow("lut", "toy", "tt/-40", "gm_id=15", "L=1u", "id=10u")
assert "gm_id  15 1/V" in out and "toy.tt.m40.glut" in out and "toy table" in out, out
assert "no table" in flow("lut", "toy", "ss/27", "gm_id=15", "L=1u", code=2)
assert "REFUSED" in flow("lut", "toy", "tt/-40", "gm_id=40", "L=1u", code=2)
flow("log", "a note", "source=test")
out = flow("status")
assert "rc: G0" in out and "a note" in out and "ok       blocks/rc/spec.toml" in out, out
out = flow("caps", kit=REAL_KIT)
node = json.loads(Path(REAL_KIT, "sky130A/.config/nodeinfo.json").read_text())
assert "open_pdks " + node["commit"]["open_pdks"] in out, out
assert "ngspice-" in out and " ss_mm" in out and "toy.tt.m40.glut" in out, out
p = subprocess.run([sys.executable, str(FLOW), "caps"], capture_output=True, text=True, env={**os.environ, "PATH": ""})
assert re.search(r"^ngspice +missing$", p.stdout, re.M), p.stdout
ok("lut, log, status, caps; a missing table or tool is reported as missing")

write(ROOT / "inv.sp", "* inverter\n.subckt inv in out vdd vss\nXp out in vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15\n"
      "Xn out in vss vss sky130_fd_pr__nfet_01v8 w=1 l=0.15\n.ends\n")
flow("render", ROOT / "inv.sp", kit=REAL_KIT)
assert (ROOT / "inv.svg").read_text().lstrip().startswith("<svg")
import klayout.db as db
ly = db.Layout()
ly.create_cell("top").shapes(ly.layer(68, 20)).insert(db.Box(0, 0, 1000, 500))
ly.write(str(ROOT / "m1.gds"))
flow("render", ROOT / "m1.gds", kit=REAL_KIT)
px = db.PixelBuffer.read_png(str(ROOT / "m1.png")) if hasattr(db, "PixelBuffer") else __import__("klayout.lay").lay.PixelBuffer.read_png(str(ROOT / "m1.png"))
assert len({px.pixel(x, px.height() // 2) for x in range(0, px.width(), 3)}) > 1, "blank layout picture"
ok("render: netlist to SVG, GDS to PNG")
print("test_flow: all passed")
