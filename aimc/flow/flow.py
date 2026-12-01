#!/usr/bin/env python3
"""Flow verbs (aimc/PLAN.md, Harness): status caps log freeze check lut run gate render.

Stands in for the schematic editor; delete when the editor provides these verbs. Run in `nix develop`.
Exit status: 0 done or PASS, 1 FAIL or diff, 2 refused. State is under aimc/ (or $FLOW_ROOT, for tests):
flow/log.jsonl, flow/frozen.sha256, flow/kit/<pdk>/*.glut, blocks/<block>/, runs/<id>/.

blocks/<block>/spec.toml
    process = ["tt", "s?", "*_mm"]   # fnmatch patterns on the sections of the kit's sky130.lib.spice
    temp = [-40, 27, 125]            # C
    vdd = [1.62, 1.8, 1.98]          # V
    seeds = [1, 2, 3]                # used by *_mm and mc sections; every other section runs once, seed 0
    # allow_sources = ["Vref"]       # sources a view may contain, by name; a signed waiver, printed in every verdict
    # allow_ideal = ["Rload"]        # ideal elements or .model cards a view may contain, by name; the same
    # insensitive = ["vdd"]          # axes (process temp vdd seed) the data need not depend on; a signed waiver
    [[row]]                          # all seven keys required
    name = "bandwidth"
    condition = "CL 1 pF"            # what the bench applies, beyond the corner; text for the reader
    target = 100e6                   # in `unit`
    sense = "min"                    # "min": value >= target. "max": value <= target
    margin = "20%"                   # of |target|, or a number in `unit`. Must be > 0
    unit = "Hz"
    measure = "f3db"                 # key of the dict that the bench's measure() returns
    # gates = ["G1f"]                # optional; default G1, G2 and G5

  A corner is process/temp/vdd. Required points = process x temp x vdd x seeds, from the spec, never from the
  run. slack = value - target (min) or target - value (max). Pass: slack >= margin at every point. No matched
  mismatch section, a missing point, row, measure or finite value: FAIL. So are two required points with bit-identical
  data, unless every axis they differ on is listed in `insensitive`.

  Views (and every .spice, .sp, .cir in the block) hold definitions only, checked by `run` and `gate` against a
  whitelist (scan() below): .subckt, .param, .include inside the block, and X instances of kit or block subcircuits.
  view.ext.spice may also hold extracted R and C (plain positive values; count and total are printed), view.beh.spice N
  instances and their OSDI .model. No kit name may be redefined, and no m= on a kit subcircuit. flow/compared.json (written by test_flow.py --lib, frozen) lists the kit sections a spec
  may select: those shown equal to `.lib`.

  Signing: gate refuses unless flow/frozen.sha256 is the one committed at git HEAD. Only the orchestrator commits, after
  the human signs. Outside a git work tree gate needs FLOW_UNSIGNED_OK=1 and its verdict line says so.

  Model library: a deck includes runs/<id>/lib/<section>.spice, which is that section's own lines of sky130.lib.spice
  (1.6 s to load). `.lib` makes ngspice expand all 51 sections of the file before it picks one (105 s).

blocks/<block>/bench.py   (one file; imports from aimc/ must be frozen too)
    def jobs(pt) -> {name: sprack.Job}      # plan the simulations of one point, under pt.workdir
    def measure(raw, pt) -> {key: float}    # pure. raw = {name: [gmidw.raw.Plot]}. Called by `gate` only
    TIMEOUT = 3600                          # optional, seconds per job

  pt: process, temp, vdd, seed, corner. In jobs() also view, workdir, and circuit(title): a sprack.Circuit that
  already holds the corner's library, temperature, `.param vdd=`, the seed and the .include of view.<beh|sch|ext>.spice.
  `run` refuses a deck without those lines. Use one sub-directory of pt.workdir per job.

run BLOCK|PATH/bench.py [view=sch] [corners=GLOB,GLOB] [seeds=1,2] [--jobs 6]   globs match process/temp/vdd
gate G0|G1|G1f|G2|G5 BLOCK [run=ID]     G1, G1f, G2 read the newest `sch` run, G5 the newest `ext` run
lut DEVICE SECTION/TEMP gm_id=|jd=|gm_w=VALUE L= [vds=] [id=]     SI suffixes; id= also prints W
"""
import argparse, array, concurrent.futures, dataclasses, fnmatch, hashlib, itertools, json, math, os, re, secrets, shutil, subprocess, sys, threading, time
import tomllib, types
from pathlib import Path

ROOT = Path(os.environ.get("FLOW_ROOT") or Path(__file__).parents[1]).resolve()
FLOW, PDK = ROOT / "flow", "sky130A"
LOG, FROZEN, KIT, COMPARED = FLOW / "log.jsonl", FLOW / "frozen.sha256", FLOW / "kit", FLOW / "compared.json"
MOS = set("nmos pmos vdmos vdmosn vdmosp nmf pmf nhfet phfet njf pjf npn pnp".split())
GATES = {"G1": "sch", "G1f": "sch", "G2": "sch", "G5": "ext"}   # gates graded from runs, and the view they need
AXES = ("process", "temp", "vdd", "seed")
SIM_BAD = re.compile(r"timestep too small|simulation\(s\) aborted|analysis aborted|run aborted|fatal error", re.I)
SI = dict(zip("fpnumkMG", (1e-15, 1e-12, 1e-9, 1e-6, 1e-3, 1e3, 1e6, 1e9)))
TOOLS = {"ngspice": ("--version", r"ngspice-\S+"), "vacask": ("--version", r"vacask \S+"),
         "openvaf-r": ("--version", r"OpenVAF.*"), "vera": ("--version", r"vera \S+"),
         "magic": ("--version", r"\d+\.\d+\.\d+"), "netgen": ("-batch quit", r"Netgen \S+"),
         "klayout": ("-v", r"KLayout \S+"), "yosys": ("-V", r"Yosys \S+"), "iverilog": ("-V", r"Icarus.*version \S+")}


class Refused(Exception):
    pass


def need(ok, why):
    if not ok:
        raise Refused(why)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def num(text):
    return float(text[:-1]) * SI[text[-1]] if text[-1:] in SI else float(text)


def kv(words, *known):
    d = dict(w.split("=", 1) for w in words if "=" in w)
    need(len(d) == len(words) and set(d) <= set(known), f"arguments are {', '.join(k + '=' for k in known)}; got {words}")
    return d


def models():
    need(os.environ.get("PDK_ROOT"), "PDK_ROOT is not set: run inside `nix develop`")
    lib = Path(os.environ["PDK_ROOT"], PDK, "libs.tech/ngspice/sky130.lib.spice")
    need(lib.is_file(), f"no model library {lib}")
    return lib, re.findall(r"^\s*\.lib\s+(\w+)\s*$", lib.read_text(), re.M | re.I)


def section_text(lib, section):
    """The lines of one section, includes made absolute: what `.lib lib section` selects, without the other 50."""
    body = re.search(rf"^\s*\.lib\s+{section}\s*$\n(.*?)^\s*\.endl\b", lib.read_text(), re.M | re.S | re.I)[1]
    return re.sub(r"""^(\s*\.include\s+)["']?([^"'\s]+)["']?""", lambda m: f'{m[1]}"{os.path.normpath(lib.parent / m[2])}"', body, flags=re.M | re.I)


def kit_sha(lib):
    """Hash of the kit library and everything it includes, all sections."""
    h = hashlib.sha256()
    for p, d in sorted(inputs(lib, {}, kit=None).items()):
        h.update(f"{os.path.relpath(p, lib.parent)} {d}\n".encode())
    return h.hexdigest()


def signing():
    """(signed at HEAD, note). Git is asked about ROOT alone, whatever GIT_DIR says."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, env=env)
    if git("rev-parse", "--is-inside-work-tree").stdout.strip() != b"true":
        need(os.environ.get("FLOW_UNSIGNED_OK") == "1", f"{ROOT} is not in a git work tree, so signing cannot be verified; FLOW_UNSIGNED_OK=1 accepts that")
        return True, "SIGNING NOT VERIFIED (no git work tree)"
    head = git("show", "HEAD:./flow/frozen.sha256")
    if head.returncode or not FROZEN.exists() or head.stdout != FROZEN.read_bytes():
        return False, "flow/frozen.sha256 differs from git HEAD: not signed. The orchestrator commits it after the human signs"
    return True, f"signed at {git('rev-parse', '--short', 'HEAD').stdout.decode().strip()}"


def versions():
    out = {}
    for tool, (args, pattern) in TOOLS.items():
        exe = shutil.which(tool)
        if not exe:
            out[tool] = "missing"
            continue
        try:
            p = subprocess.run([exe, *args.split()], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=30)
            m = re.search(pattern, p.stdout + p.stderr)
            out[tool] = m[0] if m else f"present, version not readable (exit {p.returncode}): {exe}"
        except (OSError, subprocess.TimeoutExpired) as e:
            out[tool] = f"present, does not run: {e}"
    return out


# ---- log and frozen files

def log(text, source="", run="", **more):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a") as f:
        f.write(json.dumps({"time": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "text": text, "source": source, "run": run, **more}) + "\n")


def entries():
    return [json.loads(x) for x in LOG.read_text().splitlines()] if LOG.exists() else []


def frozen():
    return {p: h for h, p in (x.split("  ", 1) for x in FROZEN.read_text().splitlines())} if FROZEN.exists() else {}


def frozen_state():
    return {p: "MISSING" if not (ROOT / p).is_file() else "ok" if sha(ROOT / p) == h else "CHANGED" for p, h in frozen().items()}


def freeze(files, resign):
    have, new = frozen(), {}
    for f in files:
        p = Path(f).resolve()
        need(p.is_file() and p.is_relative_to(ROOT), f"not a file under {ROOT}: {f}")
        new[str(p.relative_to(ROOT))] = sha(p)
    old = sorted(set(new) & set(have))
    need(not old or (resign or "").strip(), f"already frozen: {', '.join(old)}. A human re-signs with --resign REASON")
    FROZEN.parent.mkdir(parents=True, exist_ok=True)
    FROZEN.write_text("".join(f"{h}  {p}\n" for p, h in sorted((have | new).items())))
    log(("re-signed: " + resign) if old else "froze", "flow.py freeze", files=new, replaced={p: have[p] for p in old})
    print("\n".join(f"frozen  {p}" for p in new))
    print("not signed yet: needs the orchestrator's commit of flow/frozen.sha256 to take effect (gate compares it with git HEAD)")


def compared(lib):
    need(COMPARED.is_file(), f"no {COMPARED}: run test_flow.py --lib, which shows a section equals `.lib` and lists it")
    d = json.loads(COMPARED.read_text())
    need(d.get("kit_sha256") == kit_sha(lib), f"{COMPARED} was made for another kit (hash differs)")
    return set(d["sections"])


# ---- views: definitions only

_kit_names = {}
BUILTIN = MOS | set("r res c cap l ind d sw csw urc ltra txl cpl numd nbjt numos".split())   # model types that are not OSDI
VALUE = re.compile(r"(\d+\.?\d*(?:e[+-]?\d+)?)(t|g|meg|k|m|u|n|p|f|a)?(?:f|ohm)?")
SCALE = {None: 1, "t": 1e12, "g": 1e9, "meg": 1e6, "k": 1e3, "m": 1e-3, "u": 1e-6, "n": 1e-9, "p": 1e-12, "f": 1e-15, "a": 1e-18}
ASSIGN = r"""\s+[A-Za-z_]\w*\s*=\s*(?:\{[^{}]*\}|'[^']*'|[^\s={}'",;()]+)"""   # name=value; value quoted, braced or one plain word
TEMPS = {"tnom", "tref", "temp", "dtemp", "t_abs", "t_rel_global", "t_measured"}


def kit_names(lib):
    """What the kit defines, all sections, lower case: (every .param, the .params outside subcircuits, .model names,
    {.subckt name: set of pin counts})."""
    if lib not in _kit_names:
        every, top, models_, subs = set(), set(), set(), {}
        name = re.compile(r"([A-Za-z_]\w*)\s*=(?!=)")
        for f in inputs(lib, {}, kit=None):
            t = "\n".join(x.split(";")[0] for x in Path(f).read_text(errors="replace").splitlines() if not x.lstrip().startswith("*"))
            params = lambda s: {n.lower() for p in re.findall(r"^[ \t]*\.(?:param|func)\b(.*(?:\n[ \t]*\+.*)*)", s, re.M | re.I) for n in name.findall(p)}
            every |= params(t)
            top |= params(re.sub(r"^[ \t]*\.subckt\b.*?^[ \t]*\.ends\b", "", t, flags=re.M | re.S | re.I))
            models_ |= {re.sub(r"\.\d+$", "", n.lower()) for n in re.findall(r"^[ \t]*\.model\s+(\S+)", t, re.M | re.I)}
            for n, pins in ports(t):
                subs.setdefault(n, set()).add(pins)
        _kit_names[lib] = every, top, models_, subs
    return _kit_names[lib]


def logical(text):
    """Comment lines out, `+` lines joined; nothing else is taken for a comment, so nothing can hide after `;` or `$`."""
    out = []
    for x in text.splitlines():
        s = x.strip()
        if s.startswith("+") and out:
            out[-1] += " " + s[1:]
        elif s and not (s.startswith("*") and not s.startswith("*#")):
            out.append(s)
    return out


def ports(text):
    """(name, pin count) of every .subckt in `text`, lower case: the words before the first name=value or params:."""
    for line in logical(text):
        if m := re.match(r"\.subckt\s+(\S+)(.*)", line.lower()):
            yield m[1], len(re.split(r"\s\S+\s*=|\sparams:", m[2] + " ")[0].split())


def scan(block, kit, allow, ideal=(), tally=None):
    """(problems, names the files define) for every netlist file of `block`, included ones too. Files are held to the rules
    of the view that includes them, and any other netlist file to those of `sch`. `tally` collects ext's R and C."""
    every, top, models_, subs = kit
    bad, defined, seen = [], set(), set()
    files = [f for f in sorted(block.rglob("*")) if f.is_file() and f.suffix in (".spice", ".sp", ".cir")]
    own = {}
    for f in (f for f in block.rglob("*") if f.is_file() and f.suffix in (".spice", ".sp", ".cir", ".inc")):
        for n, p in ports(f.read_text(errors="replace")):
            own.setdefault(n, set()).add(p)
    block = block.resolve()
    ideal = {a.lower() for a in ideal}
    view = {"view.beh.spice": "beh", "view.ext.spice": "ext"}
    # The views in their own mode first; another netlist file is scanned as `sch` unless a view already reached it.
    rest = [f for f in files if not (f.parent.resolve() == block and f.name.startswith("view."))]
    todo = [(f, "other") for f in rest] + [(f, view.get(f.name, "sch")) for f in files if f not in rest]
    while todo:
        f, mode = todo.pop()
        if f.is_symlink():
            bad.append(f"{f}: a symbolic link")
            continue
        f = f.resolve()
        if (f, mode) in seen or (mode == "other" and any(g == f for g, _ in seen)):
            continue
        mode = "sch" if mode == "other" else mode
        seen.add((f, mode))
        if not f.is_file():
            bad.append(f"{f}: an included file that does not exist")
            continue
        raw = f.read_bytes()
        if re.search(rb"[^\t\n -~]|\\", raw):
            bad.append(f"{f}: a backslash, carriage return or non-ASCII character")
            continue
        depth, local = 0, set()
        for line in logical(raw.decode()):
            low = line.lower()
            word, why = low.split()[0], None
            names = {n.lower() for n in re.findall(r"([A-Za-z_]\w*)\s*=(?!=)", line)}
            # `temper`, `time`, `hertz`, v(), i() and @ make a value depend on the operating point or the corner.
            live = re.search(r"\b(?:temper|time|hertz)\b|\b[vi]\s*\(|@", low)
            if word == ".subckt":
                n = re.match(r"\.subckt\s+(\S+)", low)
                why = "cannot read it" if not n or not re.fullmatch(rf"\.subckt\s+\S+(?:\s+[\w.+\-#\[\]<>!]+(?!\s*=))*(?:\s+params:)?(?:{ASSIGN})*\s*", low) else f"redefines the kit's {n[1]}" if n[1] in subs or n[1].startswith("sky130_") else \
                    f"defined twice: {n[1]}" if n[1] in local else f"parameter name {sorted(names & top | names & {'vdd'})} belongs to the kit" if names & (top | {"vdd"}) else None
                local.add(n[1] if n else "")
                depth += 1
            elif word == ".ends":
                depth -= 1
                why = ".ends without .subckt" if depth < 0 else None
            elif word == ".model":
                n = re.match(r"\.model\s+(\S+)\s+(\w+)", low)
                why = "cannot read it" if not n else f"redefines the kit's model {n[1]}" if n[1] in models_ or n[1] in subs or n[1].startswith("sky130_") else \
                    f"model card {n[1]} in {mode}: only an OSDI card in view.beh.spice, unless spec `allow_ideal` lists it" if n[1] not in ideal and (mode != "beh" or n[2] in BUILTIN) else \
                    "`tnom`, `temp` or `dtemp`" if names & TEMPS else None
                local.add(n[1] if n else "")
            elif word == ".param":
                why = "not a plain list of name=value" if not re.fullmatch(rf"\.param(?:{ASSIGN})+\s*", low) else \
                    "uses temper/time/hertz/v()/i()/@" if live else \
                    f"parameter {sorted(names & (every | {'vdd', 'rmul'}))} belongs to the kit or to the harness" if names & (every | {"vdd", "rmul"}) else None
                local |= names
            elif word == ".include":
                g = re.match(r"""\.include\s+(?:"([^"]+)"|'([^']+)'|(\S+))\s*$""", line, re.I)
                p = (f.parent / next(x for x in g.groups() if x)).resolve() if g else None
                why = "cannot read it" if not g else f"{p} is outside the block" if not p.is_relative_to(block) else \
                    "view.beh.spice is only for the beh view" if p.name == "view.beh.spice" else None
                if not why:
                    todo.append((p, mode))
            elif word.startswith("."):
                why = f"{word} is not allowed (only .subckt .ends .model .param .include)"
            elif word.startswith("*#"):
                why = "`*#` lines are commands to ngspice"
            else:
                kind, listed = word[0], word[0] in "viefghb" and word in {a.lower() for a in allow}
                rc = mode == "ext" and kind in "rc" and re.fullmatch(rf"\S+\s+[^\s=]+\s+[^\s=]+\s+({VALUE.pattern})(?:\s+\$ \*\*floating)?", low)
                value = rc and float(rc[2]) * SCALE[rc[3]]
                inst = re.fullmatch(rf"x\S*((?:\s+[^\s={{}}'\",;()$]+(?!\s*=))+)(?:\s+params:)?((?:{ASSIGN})*)\s*", low) if kind == "x" else None
                nodes = inst[1].split()[:-1] if inst else []
                part = inst[1].split()[-1] if inst else ""
                pins = subs.get(part) or own.get(part)
                why = "an element outside a .subckt" if depth < 1 else \
                    f"a source ({word}) that spec `allow_sources` does not list" if kind in "viefghb" and not listed else \
                    f"element {word}: value is not a plain positive number" if mode == "ext" and kind in "rc" and word not in ideal and not (value and 0 < value < math.inf) else \
                    f"element {word} ({mode}): an ideal element; only X (N in view.beh.spice), unless spec `allow_ideal` lists it" \
                    if kind not in ("xn" if mode == "beh" else "x") and not rc and not listed and word not in ideal else \
                    f"{word}: cannot read it as an instance" if kind == "x" and not inst else \
                    f"{word}: {part} is neither a kit subcircuit nor one this block defines" if kind == "x" and not pins else \
                    f"{word}: {len(nodes)} pins, {part} has {sorted(pins)}" if kind == "x" and len(nodes) not in pins else \
                    f"{word}: m= on the kit's {part} is silently dropped by ngspice inside wrapper subcircuits; draw multiple instances" if kind == "x" and part in subs and "m" in names else \
                    "`tnom`, `temp` or `dtemp`" if names & TEMPS else \
                    f"{word}: value uses temper/time/hertz/v()/i()/@" if live and not listed else \
                    f"{word}: sets {sorted(names & (top | {'vdd'}))}, which belongs to the kit or the harness" if names & (top | {"vdd"}) else None
                if rc and tally is not None and not why:
                    tally.append((kind, value))
            if why:
                bad.append(f"{f.name}: {why}: `{line[:70]}`")
        if depth > 0:
            bad.append(f"{f.name}: .subckt without .ends")
        defined |= local
    return bad, defined


def scan_all(lib, blocks, allow, ideal, tally=None):
    """Problems and defined names over several blocks. A block's own spec may allow sources; only `allow` is signed here."""
    bad, names, kit = [], set(), kit_names(lib)
    for b in sorted(blocks):
        x, n = scan(b, kit, allow, ideal, tally)
        bad, names = bad + x, names | n
    return bad, names


# ---- spec

def spec(path, sections):
    """The spec and the list of what G0 finds wrong with it."""
    need(path.is_file(), f"no spec {path}")
    try:
        s, bad = tomllib.loads(path.read_text()), []
    except tomllib.TOMLDecodeError as e:
        raise Refused(f"{path}: {e}")
    number = lambda x: type(x) in (int, float) and math.isfinite(x)
    for key, ok in (("process", lambda x: isinstance(x, str)), ("temp", number), ("vdd", number), ("seeds", lambda x: type(x) is int and x > 0)):
        v = s.get(key)
        if not (isinstance(v, list) and v and all(map(ok, v))):
            bad.append(f"{key}: a non-empty list is needed, got {v!r}")
    if not bad:
        for p in s["process"]:
            if not fnmatch.filter(sections, p):
                bad.append(f"process: {p!r} matches no section of the kit")
        s["sections"] = [x for x in sections if any(fnmatch.fnmatchcase(x, p) for p in s["process"])]
        if not any(map(mismatch, s["sections"])):
            bad.append("process: no mismatch section (*_mm or mc): nominal only is not a pass")
    if not (isinstance(s.get("allow_sources", []), list) and all(isinstance(x, str) for x in s.get("allow_sources", []))):
        bad.append("allow_sources: a list of element names")
    if not (isinstance(s.get("allow_ideal", []), list) and all(isinstance(x, str) for x in s.get("allow_ideal", []))):
        bad.append("allow_ideal: a list of element or model names")
    if not set(s.get("insensitive", [])) <= set(AXES):
        bad.append(f"insensitive: axes are {', '.join(AXES)}")
    rows = s.get("row", [])
    if not rows:
        bad.append("no [[row]]")
    for k, r in enumerate(rows):
        tag = f"row {r.get('name', k)!r}"
        for key in ("name", "condition", "unit", "measure"):
            if not (isinstance(r.get(key), str) and r[key].strip()):
                bad.append(f"{tag}: {key} missing")
        if not number(r.get("target")):
            bad.append(f"{tag}: target is not a finite number")
        elif not (m := margin(r)) or not math.isfinite(m) or m <= 0:
            bad.append(f"{tag}: margin must be a number or 'N%' and come out > 0, got {r.get('margin')!r}")
        if r.get("sense") not in ("min", "max"):
            bad.append(f"{tag}: sense is min or max")
        if not set(r.get("gates", ["G1"])) <= set(GATES):
            bad.append(f"{tag}: gates are {', '.join(GATES)}")
    names = [r.get("name") for r in rows]
    bad += [f"row {n!r} appears twice" for n in {n for n in names if names.count(n) > 1}]
    return s, bad


def margin(row):
    m = row.get("margin")
    if isinstance(m, str) and re.fullmatch(r"[\d.]+%", m):
        return float(m[:-1]) / 100 * abs(row["target"])
    return m if type(m) in (int, float) else None


def mismatch(section):
    return section == "mc" or section.endswith("_mm")


def points(s):
    for p in s["sections"]:
        for t in s["temp"]:
            for v in s["vdd"]:
                for seed in s["seeds"] if mismatch(p) else [0]:
                    yield types.SimpleNamespace(process=p, temp=t, vdd=v, seed=seed, corner=f"{p}/{t:g}/{v:g}")


# ---- run and gate

def load(path):
    need(path.is_file(), f"no bench {path}")
    mod = types.ModuleType("bench")
    mod.__file__ = str(path)
    exec(compile(path.read_bytes(), str(path), "exec"), mod.__dict__)   # never a cached .pyc
    return mod


def inputs(path, seen, kit=""):
    """`path` and every file it includes: {path: sha256}. Files under `kit` (default PDK_ROOT; None: nothing) are skipped.
    Bare names resolve beside the includer."""
    kit = Path(os.environ["PDK_ROOT"]) if kit == "" else kit
    path = Path(os.path.normpath(path))
    if str(path) in seen or not path.is_file():
        return seen
    seen[str(path)] = sha(path)
    for f in re.findall(r"^\s*(?:\.inc\w*|\.lib|pre_osdi|osdi)\s+[\"']?([^\s\"']+)", path.read_text(errors="replace"), re.M | re.I):
        if kit is None or not Path(os.path.normpath(path.parent / f)).is_relative_to(kit):
            inputs(path.parent / f, seen, kit)
    return seen


def run(bench, opts, njobs):
    import sprack
    path = Path(bench).resolve() if "/" in bench else ROOT / "blocks" / bench / "bench.py"
    block, view = path.parent, opts.get("view", "sch")
    need(view in ("beh", "sch", "ext"), f"view is beh, sch or ext, not {view!r}")
    need(block.parent == ROOT / "blocks", f"a bench is {ROOT}/blocks/<block>/bench.py")
    dut = block / f"view.{view}.spice"
    need(dut.is_file(), f"no {dut}")
    mod = load(path)
    lib, sections = models()
    s, bad = spec(block / "spec.toml", sections)
    need(not bad, "spec.toml: " + "; ".join(bad))
    globs, seeds = opts.get("corners", "*").split(","), opts.get("seeds")
    pts = [p for p in points(s) if any(fnmatch.fnmatchcase(p.corner, g) for g in globs)
           and (seeds is None or not mismatch(p.process) or str(p.seed) in seeds.split(","))]
    need(pts, f"corners={globs} seeds={seeds} select nothing in the spec")
    bad_sections = [x for x in s["sections"] if x not in compared(lib)]
    need(not bad_sections, f"sections {bad_sections} are not in {COMPARED}: not shown equal to the kit's `.lib`")
    allow, ideal = s.get("allow_sources", []), s.get("allow_ideal", [])
    problems, defined = scan_all(lib, {block}, allow, ideal)
    need(not problems, "view files: " + "; ".join(problems))
    rid = f"{time.strftime('%Y%m%d-%H%M%S')}-{time.time_ns() // 1000 % 10**6:06d}-{block.name}-{view}-{secrets.token_hex(2)}"
    out = ROOT / "runs" / rid
    work, recs = [], []
    hashes = {str(f): sha(f) for f in (path, block / "spec.toml", block / "intents.toml", Path(__file__).resolve()) if f.is_file()}
    for f in [dut, *(f for f in block.rglob("*") if f.suffix in (".spice", ".sp", ".cir"))]:
        inputs(f, hashes)
    (out / "lib").mkdir(parents=True)
    for p in {p.process for p in pts}:
        (out / "lib" / f"{p}.spice").write_text(section_text(lib, p))
    for k, p in enumerate(pts):
        wd = out / f"{k:04d}-{p.corner.replace('/', '_')}-s{p.seed}"
        wd.mkdir(parents=True)
        wrap = out / "lib" / f"{p.process}.spice"
        corner = [f'.include "{wrap}"', f".param vdd={p.vdd:g}", f".temp {p.temp:g}", f'.include "{dut}"']
        corner += [f".options seed={p.seed}"] if mismatch(p.process) else []

        def circuit(title, corner=corner):
            c = sprack.Circuit(title)
            c.code("\n".join(corner), "ngspice")
            return c
        pt = types.SimpleNamespace(**vars(p), view=view, workdir=str(wd), circuit=circuit)
        rec = {**vars(p), "jobs": {}}
        recs.append(rec)
        planned = mod.jobs(pt)
        need(planned, f"{path}: jobs() planned nothing at {p.corner}")
        for name, job in planned.items():
            deck = Path(job.inputs["netlist"])
            says, text = {}, deck.read_text()   # sprack may merge .temp and .options into one line
            says["lib"] = re.findall(rf'^\.(?:lib|include) "?({re.escape(str(wrap))}|{re.escape(str(lib))})"?', text, re.M)
            says["vdd"] = [x for o in re.findall(r"^\.param .*", text, re.M | re.I) for x in re.findall(r"\bvdd *= *(\S+)", o)]
            says["temp"] = [x for o in re.findall(r"^\.(?:temp|options?) .*", text, re.M | re.I) for x in re.findall(r"temp[ =]+(\S+)", o)]
            says["seed"] = [x for o in re.findall(r"^\.options? .*", text, re.M | re.I) for x in re.findall(r"seed=(\S+)", o)]
            says["include"] = re.findall(rf'^\.include "?({re.escape(str(dut))})"?', text, re.M)
            want = {"lib": [str(wrap)], "vdd": [f"{p.vdd:g}"], "temp": [f"{p.temp:g}"], "seed": [str(p.seed)] if mismatch(p.process) else [], "include": [str(dut)]}
            need(says == want, f"{deck}: the deck says {says}, its point is {want}; build it from pt.circuit()")
            inputs(deck, hashes)
            # A bench deck may include other blocks' views, by the same rules; the view may not collide with the deck's names.
            others = {Path(x).resolve().relative_to(ROOT / "blocks").parts[0] for x in inputs(deck, {})
                      if Path(x).resolve() != deck.resolve() and not Path(x).is_relative_to(out) and Path(x).resolve().is_relative_to(ROOT / "blocks")}
            outside = [x for x in inputs(deck, {}) if Path(x).resolve() != deck.resolve() and not Path(x).is_relative_to(out)
                       and not Path(x).resolve().is_relative_to(ROOT / "blocks")]
            need(not outside, f"{deck}: includes {outside}, which is not a block's file")
            problems, names = scan_all(lib, {ROOT / "blocks" / o for o in others} - {block}, allow, ideal)
            need(not problems, f"{deck} includes a block's file that fails the view rules: " + "; ".join(problems))
            mine = {n.lower() for n in re.findall(r"^\s*\.(?:subckt|model)\s+(\S+)", deck.read_text(), re.M | re.I)}
            params = {n.lower() for o in re.findall(r"^\s*\.param\b(.*)", deck.read_text(), re.M | re.I) for n in re.findall(r"(\w+)\s*=(?!=)", o)} - {"vdd"}
            clash = sorted((mine | params) & (defined | names))
            need(not clash, f"{deck}: {clash} is defined both by the deck and by a view file")
            job = dataclasses.replace(job, env={**job.env, "HOME": str(out)})   # ~/.spiceinit is not part of the run
            work.append((job, rec["jobs"].setdefault(name, {"exit": None, "error": "not run", "raw": job.outputs["raw"], "log": job.outputs.get("log"), "argv": job.argv})))

    def go(item):
        job, j = item
        try:
            p = sprack.run(job, timeout=getattr(mod, "TIMEOUT", 3600))
            text = Path(j["log"]).read_text(errors="replace") if j["log"] and os.path.exists(j["log"]) else ""
            aborted = SIM_BAD.search(text + p.stdout.decode(errors="replace") + p.stderr.decode(errors="replace"))
            j["exit"] = p.returncode
            data = Path(j["raw"]).read_bytes() if os.path.exists(j["raw"]) else None
            j["error"] = f"exit {p.returncode}" if p.returncode else aborted[0] if aborted else "no raw file" if data is None else \
                "empty raw file" if not data or re.search(rb"^No\. Points:\s*0\s*$", data[:65536], re.M) else None
            if not j["error"]:
                j["sha256"] = hashlib.sha256(data).hexdigest()
        except Exception as e:
            j["error"] = f"{type(e).__name__}: {e}"
        with lock:
            save()   # so a killed run's manifest says which jobs ran
    drop = [x for x in hashes if Path(x).is_relative_to(out)]
    man = {
        "id": rid, "block": block.name, "view": view, "corners": sorted({p.corner for p in pts}), "seeds": sorted({p.seed for p in pts}),
        "tools": versions(), "kit": {"lib": str(lib), "sha256": kit_sha(lib), "sections": "runs/<id>/lib/<section>.spice, the kit's own lines"}, "inputs": {x: h for x, h in hashes.items() if x not in drop},
        "decks": {x: hashes[x] for x in drop}, "finished": False,
        "expected": [[r["corner"], r["seed"], n] for r in recs for n in r["jobs"]], "points": recs}

    lock = threading.Lock()

    def save():
        (out / "manifest.tmp").write_text(json.dumps(man, indent=1))
        os.replace(out / "manifest.tmp", out / "manifest.json")
    # Both before any job starts: a killed run stays the newest one and `gate` refuses it, never an older run instead.
    save()
    log(f"run {block.name} view={view}: {len(work)} jobs launched", "flow.py run", rid, block=block.name, view=view)
    try:
        with concurrent.futures.ThreadPoolExecutor(njobs) as pool:
            list(pool.map(go, work))
        man["finished"] = True
    finally:
        save()
    errors = [(r["corner"], r["seed"], n, j["error"], j["log"]) for r in recs for n, j in r["jobs"].items() if j["error"]]
    log(f"run {block.name} view={view}: {len(work)} jobs, {len(errors)} failed", "flow.py run end", rid, block=block.name, view=view)
    for e in errors:
        print("job failed: corner %s seed %s job %s: %s (%s)" % e)
    print(f"run {rid}\nraw {out}/manifest.json   points {len(pts)}, jobs {len(work)}, failed {len(errors)}")
    return 1 if errors else 0


def fingerprint(block):
    """Hash of everything in the block's directory but notes: a verdict holds only while this does."""
    files = sorted(f for f in block.rglob("*") if f.is_file() and f.suffix != ".md" and "__pycache__" not in f.parts)
    return hashlib.sha256("".join(f"{f.relative_to(block)} {sha(f)}\n" for f in files).encode()).hexdigest()


def gate(name, block_name, opts):
    from gmidw import raw as rawfile
    need(name == "G0" or name in GATES, f"{name} is not graded here (graded: G0, {', '.join(GATES)}). Nothing was checked")
    changed = [f"{p}: {s}" for p, s in frozen_state().items() if s != "ok"]
    need(not changed, "frozen files differ: " + "; ".join(changed))
    signed, note = signing()
    need(signed, note)
    block = ROOT / "blocks" / block_name
    for f in ("spec.toml", "bench.py"):
        need(str((block / f).relative_to(ROOT)) in frozen(), f"{block}/{f} is not frozen: sign and freeze it first (G0)")
    lib, sections = models()
    s, bad = spec(block / "spec.toml", sections)
    rid, worst = "", None
    rows = [r for r in s.get("row", []) if name in r.get("gates", ["G1", "G2", "G5"])]
    if name != "G0" and not bad:
        # The newest run by the log and the disk, so that losing one of them does not bring an older run back.
        ids = {x["run"] for x in entries() if x["source"] == "flow.py run" and x.get("block") == block_name and x.get("view") == GATES[name]}
        ids |= {d.name for d in (ROOT / "runs").glob("*") if re.fullmatch(rf"[\d-]+-{re.escape(block_name)}-{GATES[name]}-[0-9a-f]{{4}}", d.name)}
        need(ids, f"no run of {block_name} with view={GATES[name]}")
        rid = opts.get("run") or max(ids)
        newest = manifest(max(ids))
        need(not incomplete(newest), f"the newest run {max(ids)} is incomplete ({incomplete(newest)}). An older run is not graded instead; run again")
        man = manifest(rid)
        need(not incomplete(man), f"run {rid} is incomplete ({incomplete(man)})")
        need((man["block"], man["view"]) == (block_name, GATES[name]), f"run {rid} is {man['block']} view={man['view']}; {name} needs {block_name} view={GATES[name]}")
        need(man["kit"]["sha256"] == kit_sha(lib), f"run {rid} used another kit than {lib} as it is now: source kit hash differs")
        need(str(COMPARED.relative_to(ROOT)) in frozen(), f"{COMPARED} is not frozen: freeze and sign it first")
        need(set(s["sections"]) <= compared(lib), f"the spec selects sections that {COMPARED} does not list")
        for p in {r["process"] for r in man["points"]}:
            f = ROOT / "runs" / rid / "lib" / f"{p}.spice"
            need(f.is_file() and f.read_text() == section_text(lib, p), f"run {rid}: {f} is not the kit's own section {p}")
        stale = [p for p, h in {**man["inputs"], **man["decks"]}.items() if not os.path.isfile(p) or sha(p) != h]
        allow = s.get("allow_sources", [])
        blocks = {ROOT / "blocks" / Path(p).resolve().relative_to(ROOT / "blocks").parts[0]
                  for p in man["inputs"] if Path(p).resolve().is_relative_to(ROOT / "blocks")} | {block}
        ideal, tally = s.get("allow_ideal", []), []
        problems, _ = scan_all(lib, blocks, allow, ideal, tally)   # again here: `run` may have been another flow.py
        need(not problems, "view files: " + "; ".join(problems))
        if ideal:
            note += f"; ALLOWED IDEAL: {', '.join(ideal)}"
        if GATES[name] == "ext":
            total = lambda k: (sum(1 for x, _ in tally if x == k), sum(v for x, v in tally if x == k))
            note += "; EXTRACTED: %d R %.6g ohm, %d C %.6g F" % (*total("r"), *total("c"))
        if allow:
            note += f"; ALLOWED SOURCES: {', '.join(allow)}"
        need(not stale, f"changed since run {rid}, run again: {', '.join(stale)}")
        if not rows:
            bad.append(f"no row of the spec belongs to {name}")
        worst = judge(load(block / "bench.py"), rows, man, list(points(s)), rawfile, bad, s.get("insensitive", []))
        helpers = [m.__file__ for m in list(sys.modules.values()) if getattr(m, "__file__", None) and Path(m.__file__).resolve().is_relative_to(ROOT)
                   and Path(m.__file__).resolve() != Path(__file__).resolve()]
        loose = [f for f in helpers if str(Path(f).resolve().relative_to(ROOT)) not in frozen()]
        need(not loose, f"the bench imports files that are not frozen: {', '.join(loose)}")
    for b in bad:
        print("FAIL  " + b)
    verdict = "FAIL" if bad else "PASS"
    tail = f"  binding: {worst[1]}" if worst else ""
    print(f"{name} {block_name} {verdict}" + (f"  run {rid}" if rid else "") + tail + f"  [{note}]")
    log(f"gate {name} {block_name} {verdict}{tail} [{note}]", "flow.py gate", rid, block=block_name, gate=name, verdict=verdict, state=fingerprint(block))
    return 1 if bad else 0


def manifest(rid):
    f = ROOT / "runs" / rid / "manifest.json"
    return json.loads(f.read_text()) if f.is_file() else {}


def incomplete(man):
    """Why `man` is not the record of a finished run; None when it is."""
    if not man:
        return "no manifest"
    lost = [f"{r['corner']} seed {r['seed']} job {n}" for r in man["points"] for n, j in r["jobs"].items()
            if j.get("exit") is None and j["error"] == "not run"]
    listed = sorted([r["corner"], r["seed"], n] for r in man["points"] for n in r["jobs"])
    expected = man.get("expected", [])
    if man.get("finished") is not True or lost or listed != sorted(expected):
        return f"finished {man.get('finished')}, {len(expected)} jobs expected, {len(listed)} listed, not run: {'; '.join(lost) or 'none'}"


def data_key(plots):
    """The vectors of every job, without the raw files' headers (they carry a date)."""
    h = hashlib.sha256()
    for name in sorted(plots):
        for plot in plots[name]:
            h.update(repr((name, plot.plotname, plot.variables)).encode())
            for v in plot.values:
                flat = [x for z in v for x in (z.real, z.imag)] if plot.complex else v
                h.update(array.array("d", flat).tobytes())
    return h.digest()


def twins(keys, insensitive, bad):
    """Two points with identical data, when they differ on an axis that no one waived: the bench or the design ignores it."""
    group = {}
    for p, k in keys:
        group.setdefault(k, []).append(p)
    seen = {}
    for ps in group.values():
        for p, q in itertools.combinations(ps, 2):
            axes = [a for a in AXES if getattr(p, a) != getattr(q, a)]
            if not set(axes) <= set(insensitive):
                seen.setdefault(tuple(axes), []).append((p, q))
    for axes, pairs in seen.items():   # one line per set of axes, not per pair
        p, q = pairs[0]
        bad.append(f"identical data at {p.corner} seed {p.seed} and {q.corner} seed {q.seed}, {len(pairs)} such pair(s): "
                   f"{', '.join(axes)} changed nothing (spec key `insensitive` waives an axis)")


def judge(mod, rows, man, required, rawfile, bad, insensitive):
    """Print slack per row per corner, worst seed each; append failures to `bad`. Returns the binding (headroom, text)."""
    have = {(r["corner"], r["seed"]): r for r in man["points"]}
    worst, cell, keys = None, {}, []
    for p in required:
        rec, values, why = have.get((p.corner, p.seed)), {}, None
        if rec is None:
            bad.append(f"corner {p.corner} seed {p.seed}: missing from the run")
            continue
        try:
            for n, j in rec["jobs"].items():
                if j["error"] or sha(j["raw"]) != j["sha256"]:
                    raise ValueError(f"job {n}: {j['error'] or 'raw file changed since the run'}")
            plots = {n: rawfile.read(Path(j["raw"]).read_bytes()) for n, j in rec["jobs"].items()}
            keys.append((p, data_key(plots)))
            values = mod.measure(plots, p)
        except Exception as e:
            why = f"{type(e).__name__}: {e}"
        for r in rows:
            at = f"{r['name']} at {p.corner} seed {p.seed}"
            x = values.get(r["measure"]) if isinstance(values, dict) else None
            try:
                x = None if isinstance(x, (bool, str)) else float(x)
            except (TypeError, ValueError):
                x = None
            if x is None or not math.isfinite(x):
                bad.append(f"{at}: no finite value for {r['measure']!r}" + (f" ({why})" if why else ""))
                continue
            m = margin(r)
            slack = x - r["target"] if r["sense"] == "min" else r["target"] - x
            headroom = (slack - m) / (abs(r["target"]) or m)
            line = f"{r['name']} {p.corner} seed {p.seed}: value {x:.6g}, target {r['sense']} {r['target']:g}, slack {slack:.4g}, margin {m:.4g} {r['unit']}"
            if not slack >= m:
                bad.append(f"{at}: slack {slack:.4g} < margin {m:.4g} {r['unit']}")
            key = (r["name"], p.corner)
            cell[key] = min(cell.get(key, (math.inf, "")), (headroom, line))
            if worst is None or headroom < worst[0]:
                worst = (headroom, line)
    twins(keys, insensitive, bad)
    for (_, _), (headroom, line) in sorted(cell.items()):
        print(("ok    " if headroom >= 0 else "below ") + line)
    return worst


# ---- the other verbs

def status():
    plan = ROOT / "docs/log/PLAN.md"
    line = next((x for x in plan.read_text().splitlines() if x.startswith("Status:")), None) if plan.exists() else None
    print("plan:", line or "no Status line in docs/log/PLAN.md")
    print("frozen:" + ("".join(f"\n  {v:8} {p}" for p, v in frozen_state().items()) or " none"))
    blocks = sorted((ROOT / "blocks").glob("*/spec.toml"))
    print("open gates (stage = the first):" + ("" if blocks else " no block has a spec.toml"))
    for b in (x.parent for x in blocks):
        last = {e["gate"]: e for e in entries() if e.get("block") == b.name and "gate" in e}
        now = fingerprint(b)
        left = [g + ("" if g not in last else "(fail)" if last[g]["verdict"] != "PASS" else "(stale)")
                for g in ("G0", "G1", "G1f", "G2", "G3", "G4", "G5", "G6", "G7")
                if g not in last or last[g]["verdict"] != "PASS" or last[g]["state"] != now]
        print(f"  {b.name}: {' '.join(left) or 'none'}")
    print("log:" + ("".join(f"\n  {e['time']} {e['text']} {e['run']}" for e in entries()[-5:]) or " empty"))


def caps():
    for t, v in versions().items():
        print(f"{t:10} {v}")
    for lib in ("numpy", "scipy", "gmidw", "sprack", "cktimg", "klayout.db"):
        try:
            __import__(lib)
            print(f"{lib:10} importable")
        except Exception as e:
            print(f"{lib:10} missing ({type(e).__name__}: {e})")
    print(f"PDK_ROOT   {os.environ.get('PDK_ROOT', 'missing')}")
    try:
        lib, sections = models()
        info = lib.parents[2] / ".config/nodeinfo.json"
        kit = json.loads(info.read_text()) if info.is_file() else {}
        commit, fd_pr = kit.get("commit", {}).get("open_pdks", "missing"), kit.get("primitive", {}).get("sky130_fd_pr", "missing")
        print(f"kit        {PDK}, open_pdks {commit}, sky130_fd_pr {fd_pr}")   # `reference` there is another commit
        print(f"corners    {len(sections)} in {lib}\n           {' '.join(sections)}")
    except Refused as e:
        print(f"kit        missing: {e}")
    tables = sorted(KIT.rglob("*.glut"))
    print(f"tables     {len(tables) or 'none'} under {KIT}")
    for t in tables:
        print(f"           {t.relative_to(KIT)}")


def lut(device, corner, words):
    import gmidw
    o = kv(words, "gm_id", "jd", "gm_w", "L", "vds", "id")
    key = [k for k in ("gm_id", "jd", "gm_w") if k in o]
    need(len(key) == 1 and "L" in o, "give one of gm_id= jd= gm_w= and L=")
    section, _, temp = corner.partition("/")
    need(temp, "corner is SECTION/TEMP, such as ss/125 or tt/27 (temperature is never assumed)")
    path = KIT / PDK / f"{device}.{section}.{temp.replace('-', 'm')}.glut"
    need(path.is_file(), f"no table {path}")
    table = gmidw.Lut.load(path)
    ask = {key[0]: num(o[key[0]]), "l": num(o["L"]), **({"vds": num(o["vds"])} if "vds" in o else {})}
    try:
        p = table.point(**ask)
    except gmidw.Miss as e:
        raise Refused(f"{path}: {e} (index {e.kind})")
    for f, unit in (("vgs", "V"), ("gm_id", "1/V"), ("jd", "A/m"), ("gm_w", "S/m"), ("gds_w", "S/m"), ("cgg_w", "F/m"), ("gain", "V/V"), ("ft", "Hz")):
        print(f"{f:6} {getattr(p, f):.6g} {unit}")
    if "id" in o:
        print(f"w      {num(o['id']) / p.jd:.6g} m")
    print(f"table  {path} sha256 {sha(path)[:12]}\nasked  {device} {corner} {' '.join(words)} (vds {ask.get('vds', table.vds_nom):g} V)\nfrom   {table.provenance}")


def render(src, dst):
    src = Path(src)
    need(src.is_file(), f"no file {src}")
    if src.suffix in (".gds", ".oas") or src.name.endswith(".gds.gz"):
        import klayout.lay as lay
        dst = Path(dst or src.with_suffix(".png"))
        v = lay.LayoutView()
        v.load_layout(str(src), True)
        lyp = Path(os.environ.get("PDK_ROOT", "/none"), PDK, "libs.tech/klayout/tech/sky130A.lyp")
        if lyp.is_file():
            v.load_layer_props(str(lyp))
        v.max_hier()
        v.zoom_fit()
        v.save_image(str(dst), 1600, 1200)
        findings = []
    else:
        import cktimg, sprack
        dst = Path(dst or src.with_suffix(".svg"))
        # A PDK transistor is an X instance; its devices tell cktimg so. `*@` statements live in the netlist.
        r = cktimg.draw(src.read_text(), "", devices=sprack.PDK(PDK).devices)
        dst.write_text(cktimg.render_svg(r.schema, r.circuit))
        print(cktimg.read_back(r))
        findings = r.findings
    for f in findings:
        print("not legal:", f)
    print(dst)
    return 1 if findings else 0


def main(argv):
    ap = argparse.ArgumentParser(prog="flow.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="verb", required=True)
    for v, args in {"status": "", "caps": "", "check": "", "log": "text *opts", "freeze": "+files", "lut": "device corner *opts",
                    "run": "bench *opts", "gate": "gate block *opts", "render": "src ?dst"}.items():
        p = sub.add_parser(v)
        for a in args.split():
            p.add_argument(a.lstrip("*+?"), **({"nargs": a[0]} if a[0] in "*+?" else {}))
        if v == "run":
            p.add_argument("--jobs", type=int, default=6)
        if v == "freeze":
            p.add_argument("--resign", metavar="REASON")
    a = ap.parse_args(argv)
    try:
        if a.verb in ("status", "caps"):
            return {"status": status, "caps": caps}[a.verb]()
        if a.verb == "check":
            st = frozen_state()
            print("\n".join(f"{v:8} {p}" for p, v in st.items()) or "nothing frozen")
            if st:
                try:
                    print("signing:", signing()[1])
                except Refused as e:
                    print("signing:", e)
            return 1 if any(v != "ok" for v in st.values()) else 0
        if a.verb == "log":
            return log(a.text, **kv(a.opts, "source", "run"))
        if a.verb == "freeze":
            return freeze(a.files, a.resign)
        if a.verb == "lut":
            return lut(a.device, a.corner, a.opts)
        if a.verb == "run":
            return run(a.bench, kv(a.opts, "view", "corners", "seeds"), a.jobs)
        if a.verb == "gate":
            return gate(a.gate, a.block, kv(a.opts, "run"))
        return render(a.src, a.dst)
    except Refused as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.exit(main(sys.argv[1:]))
