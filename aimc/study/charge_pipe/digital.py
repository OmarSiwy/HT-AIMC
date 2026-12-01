"""Digital slice of n04/n08 from sky130_fd_sc_hd liberty files, nothing typed: area and stage delay from yosys + abc (stime -p, no wire load), clock-to-Q and setup
from the dfxtp_1 tables, energy from a gate-level simulation (zero delay, so glitches are not counted) times liberty internal power and pin capacitance.
usage: python3 digital.py  -> results/digital.json  (needs the nix shell: yosys, iverilog, PDK_ROOT)"""
import json, os, re, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
SCR = Path("/tmp/claude-1000/-home-omare-Documents-Projects-Research-HT-AIMC/0a750a55-d20a-474a-8388-47784607e323/scratchpad/p2_charge_pipe/dig")
PDK = Path(os.environ["PDK_ROOT"]) / "sky130A/libs.ref/sky130_fd_sc_hd"
LIBS = ["ss_n40C_1v60", "ss_100C_1v60", "ss_n40C_1v76", "tt_025C_1v80", "ff_n40C_1v95", "ff_100C_1v95"]
ABC = "strash\nifraig\nscorr\ndc2\nstrash\ndch -f\nmap -B 0.9\ntopo\nbuffer -p\ntopo\nupsize\ndnsize\nstime -p\n"

def cells(lib):
    """Split a liberty file into {cell name: text of its block} (balanced braces)."""
    t = (PDK / "lib" / f"sky130_fd_sc_hd__{lib}.lib").read_text()
    out = {}
    for m in re.finditer(r'cell \("(\w+)"\) \{', t):
        i, d = m.end(), 1
        while d:
            c = t[i]
            d += (c == "{") - (c == "}")
            i += 1
        out[m[1]] = t[m.start():i]
    return out

def blocks(text, head):
    """All blocks `head (...) {` inside text, returned as (args, body)."""
    out = []
    for m in re.finditer(re.escape(head) + r'\s*\(([^)]*)\)\s*\{', text):
        i, d = m.end(), 1
        while d:
            d += (text[i] == "{") - (text[i] == "}")
            i += 1
        out.append((m[1].strip('"'), text[m.end():i - 1]))
    return out

def table(body):
    v = [[float(x) for x in r.split(",")] for r in re.findall(r'"([^"]*)"', re.search(r'values\((.*?)\);', body, re.S)[1])]
    return v

def mid(body, slew=0.1, load=0.005):
    """Table entry at the index nearest input slew 0.1 ns and load 5 fF (about two inverter inputs): one table value, not an average or extrapolation."""
    ix = [[float(x) for x in re.search(r'index_%d\s*\("([^"]*)"' % k, body)[1].split(",")] if re.search(r'index_%d\s*\("([^"]*)"' % k, body) else None for k in (1, 2)]
    v = table(body)
    near = lambda g, x: min(range(len(g)), key=lambda i: abs(g[i] - x))
    if ix[0] is None:
        return v[0][0]
    i = near(ix[0], slew)
    if ix[1] is None:
        return v[0][i] if len(v) == 1 else v[i][0]
    if len(v) == 1:                                          # 1-D table printed on one line
        return v[0][near(ix[1], load)] if len(v[0]) == len(ix[1]) else v[0][i]
    return v[i][near(ix[1], load)]

def synth(P, lib):
    d = SCR / f"{lib}_P{P}"
    d.mkdir(parents=True, exist_ok=True)
    (d / "abc.scr").write_text(ABC)
    l = PDK / "lib" / f"sky130_fd_sc_hd__{lib}.lib"
    scr = f"read_verilog -DPIPE={P} {HERE}/hybrid_col.v; synth -top hybrid_col -flatten; dfflibmap -liberty {l}; abc -liberty {l} -script {d}/abc.scr; clean; stat -liberty {l}; write_verilog -noattr {d}/col.v"
    o = subprocess.run(["yosys", "-p", scr], capture_output=True, text=True, timeout=900)
    (d / "log").write_text(o.stdout + o.stderr)
    assert o.returncode == 0, o.stdout[-500:]
    t = o.stdout
    delay = float(re.findall(r"Delay =\s*([\d.]+) ps", t)[-1]) * 1e-12
    area = float(re.findall(r"Chip area for module '\\hybrid_col': ([\d.]+)", t)[-1])
    ff = int(re.findall(r"\n\s+(\d+)\s+[\d.eE+]+\s+sky130_fd_sc_hd__dfxtp_1", t)[-1])
    return dict(delay_s=delay, area_um2=area, n_ff=ff, dir=str(d))

def ff_timing(c):
    """Clock-to-Q (worst of rise/fall, central slew/load table entry) and setup (worst of rise/fall, central entry) of dfxtp_1."""
    cell = c["sky130_fd_sc_hd__dfxtp_1"]
    tq = max(mid(b) for p, b in blocks(cell, "pin") if p == "Q" for _, tb in blocks(b, "timing") if 'related_pin : "CLK"' in tb for k in ("cell_rise", "cell_fall") for _, b in blocks(tb, k) )
    su = 0
    for p, b in blocks(cell, "pin"):
        if p == "D":
            for _, tb in blocks(b, "timing"):
                if "setup_rising" in tb:
                    su = max([su] + [mid(x, 0.1, 0.1) for k in ("rise_constraint", "fall_constraint") for _, x in blocks(tb, k)])
    return tq, su

def energy(lib, c, d, n=400):
    """Dynamic energy of one column per vector (J): iverilog zero-delay toggles of every net of the mapped netlist x (liberty internal energy of the driver + C_fanout V^2 / 2)."""
    v = float(re.search(r"nom_voltage : ([\d.]+)", (PDK / "lib" / f"sky130_fd_sc_hd__{lib}.lib").read_text())[1])
    net = (Path(d) / "col.v").read_text()
    # VCD of random vectors
    import random
    tb = ["module tb; reg clk=0; reg [63:0] x; reg [15:0] m,s; reg [6:0] ca; wire [9:0] y; hybrid_col u(clk,x,m,s,ca,y);", "integer i, sd; initial begin $dumpfile(\"%s/o.vcd\"); $dumpvars(1,u); m=%d; s=%d; sd=7;" % (d, random.Random(1).getrandbits(16), random.Random(2).getrandbits(16)),
          "for(i=0;i<%d;i=i+1) begin x={$random(sd),$random(sd),$random(sd)}; ca=$random(sd); #5 clk=1; #5 clk=0; end $finish; end endmodule" % n]
    (Path(d) / "tb.v").write_text("\n".join(tb))
    sc = PDK / "verilog/sky130_fd_sc_hd.v"
    r = subprocess.run(f"iverilog -g2012 -DFUNCTIONAL -DUNIT_DELAY=\\#1 -o {d}/a.out {d}/tb.v {d}/col.v {sc} {PDK}/verilog/primitives.v && cd {d} && vvp a.out", shell=True, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-400:] + r.stdout[-400:]
    tog, ids = {}, {}
    for ln in open(f"{d}/o.vcd"):
        if ln.startswith("$var"):
            _, _, w, i, nm, *rest = ln.split()
            ids.setdefault(i, (nm, int(w)))
        elif ln and ln[0] in "01":
            tog[ln[1:].strip()] = tog.get(ln[1:].strip(), 0) + 1
    byname = {}
    for i, (nm, w) in ids.items():
        if w == 1:
            byname[nm] = tog.get(i, 0)
    # netlist: instance lines "  sky130_fd_sc_hd__X name ( .A(n), ... );"
    fan, drv = {}, {}
    pin_c = {}
    for cell, body in c.items():
        for p, b in blocks(body, "pin"):
            m = re.search(r"\n\s*capacitance : ([\d.]+)", b)
            if m:
                pin_c[(cell, p)] = float(m[1]) * 1e-12
    ie = {}
    for cell, body in c.items():
        for p, b in blocks(body, "pin"):
            if "direction : \"output\"" in b:
                e = [abs(mid(x)) for _, pb in blocks(b, "internal_power") for k in ("rise_power", "fall_power") for _, x in blocks(pb, k)]
                if e:
                    ie[(cell, p)] = sum(e) / len(e) * 1e-12
    E = 0.0
    for m in re.finditer(r"(sky130_fd_sc_hd__\w+) \w+ \(\n(.*?)\);", net, re.S):
        pins = dict(re.findall(r"\.(\w+)\((.*?)\)", m[2]))
        for p, n_ in pins.items():
            n_ = n_.strip()
            if (m[1], p) in pin_c and "direction" :
                fan[n_] = fan.get(n_, 0.0) + pin_c[(m[1], p)]
    for m in re.finditer(r"(sky130_fd_sc_hd__\w+) \w+ \(\n(.*?)\);", net, re.S):
        pins = dict(re.findall(r"\.(\w+)\((.*?)\)", m[2]))
        for (cell, p), e in ie.items():
            if cell == m[1] and p in pins:
                n_ = pins[p].strip()
                t = byname.get(re.sub(r"[\\ ]", "", n_), 0)
                E += t * (e + 0.5 * fan.get(n_, 0.0) * v * v)
    nt = sum(byname.values())
    return dict(E_per_vector_J=E / n, nets_seen=len(byname), toggles=nt, vdd=v)

def main():
    out = {}
    for lib in LIBS:
        c = cells(lib)
        tq, su = ff_timing(c)
        r = {"clk_to_q_s": tq * 1e-9, "setup_s": su * 1e-9}
        for P in (0, 1):
            s = synth(P, lib)
            r[f"P{P}"] = {k: v for k, v in s.items() if k != "dir"}
            if lib == "tt_025C_1v80":
                r[f"P{P}"]["energy"] = energy(lib, c, s["dir"])
        out[lib] = r
        print(lib, {k: v for k, v in r.items()}, flush=True)
    c = cells("tt_025C_1v80")
    out["cell_areas_um2"] = {k: float(re.search(r"\n\s*area : ([\d.]+)", c["sky130_fd_sc_hd__" + k])[1]) for k in ("dlxtp_1", "nand2_1", "dfxtp_1", "inv_1", "inv_16", "mux2_1", "fa_1")}
    json.dump(out, open(HERE / "results/digital.json", "w"), indent=1)

if __name__ == "__main__":
    main()
