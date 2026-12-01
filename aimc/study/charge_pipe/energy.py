"""Energy per clocked operation of the digital blocks from liberty (tt_025C_1v80): toggles of every driven net, bit by bit, x (driver internal energy + fanout pin C V^2/2),
plus clock-pin internal energy and clock-pin charge of every flop in every cycle. Zero delay: no glitches; no clock tree; no wires. -> results/energy.json
digital.py's energy() missed the clock pins of the flops and every net that is a vector in the netlist; its numbers are not used any more."""
import json, random, re, subprocess
from pathlib import Path
import digital as DG
LIB = "tt_025C_1v80"
C = DG.cells(LIB)
V = 1.8
PIN, OUT, CLK = {}, {}, {}
for cell, body in C.items():
    for p, b in DG.blocks(body, "pin"):
        m = re.search(r"\n\s*capacitance : ([\d.]+)", b)
        ip = [DG.mid(x) for _, pb in DG.blocks(b, "internal_power") for k in ("rise_power", "fall_power") for _, x in DG.blocks(pb, k)]
        if 'direction : "input"' in b and m:
            PIN[cell, p] = float(m[1]) * 1e-12
            if p == "CLK":
                CLK[cell] = sum(DG.mid(x) for _, pb in DG.blocks(b, "internal_power")[:1] for k in ("rise_power", "fall_power") for _, x in DG.blocks(pb, k)) * 1e-12
        if 'direction : "output"' in b:
            OUT[cell, p] = (sum(ip) / len(ip) if ip else 0.0) * 1e-12

def insts(net):
    for m in re.finditer(r"\n\s*(sky130_fd_sc_hd__\w+) (\S+) \(\n(.*?)\);", net, re.S):
        yield m[1], {p: n.strip().replace("\\", "").replace(" ", "") for p, n in re.findall(r"\.(\w+)\((.*?)\)(?:,|\n)", m[3])}

def toggles(vcd):
    """{bit name: transitions between 0 and 1} for the nets of module u; vectors are split."""
    ids, val, n = {}, {}, {}
    for l in open(vcd):
        w = l.split()
        if l.startswith("$var"):
            rng = re.match(r"\[(\d+):(\d+)\]", w[5]) if len(w) > 6 else None
            bit = re.match(r"\[(\d+)\]$", w[5]) if len(w) > 6 else None
            names = [f"{w[4]}[{i}]" for i in range(int(rng[1]), int(rng[2]) - 1, -1)] if rng else [w[4] + (bit[0] if bit else "")]
            ids.setdefault(w[3], []).append([x.replace("\\", "") for x in names])
        elif l[0] in "01xzb" and not l.startswith("$"):
            v, i = (w[0][1:], w[1]) if l[0] == "b" else (l[0], l[1:].strip())
            for names in ids.get(i, []):
                v2 = v.rjust(len(names), "0" if v[0] in "01" else v[0])
                for nm, b in zip(names, v2):
                    if val.get(nm) in ("0", "1") and b in "01" and b != val[nm]:
                        n[nm] = n.get(nm, 0) + 1
                    val[nm] = b
    return n, set(val)

def run(tag, netlist, top, tb, cycles):
    d = DG.SCR / f"en_{tag}"; d.mkdir(parents=True, exist_ok=True)
    (d / "tb.v").write_text(tb.replace("@VCD@", str(d / "o.vcd")))
    r = subprocess.run(f"iverilog -g2012 -DFUNCTIONAL -DUNIT_DELAY= -o {d}/a.out {d}/tb.v {netlist} {DG.PDK}/verilog/sky130_fd_sc_hd.v {DG.PDK}/verilog/primitives.v && vvp -n {d}/a.out", shell=True, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-400:]
    n, seen = toggles(d / "o.vcd")
    L = list(insts(Path(netlist).read_text()))
    fan = {}
    for c, p in L:
        for k, nt in p.items():
            fan[nt] = fan.get(nt, 0.0) + PIN.get((c, k), 0.0)
    E = clk = 0.0; missing = drv = 0; nff = 0
    for c, p in L:
        for k, nt in p.items():
            if (c, k) in OUT:
                drv += 1
                missing += nt not in seen
                E += n.get(nt, 0) * (OUT[c, k] + 0.5 * fan.get(nt, 0.0) * V * V)
        if c in CLK and "dfxtp" in c:
            nff += 1
            clk += CLK[c] + PIN[c, "CLK"] * V * V
    assert drv and missing == 0, (tag, drv, missing)                       # every driven net of the netlist is in the dump
    return dict(E_data_J=E / cycles, E_clk_J=clk, E_total_J=E / cycles + clk, flops=nff, nets=drv, cells=len(L))

def main():
    out = {"dfxtp_clk_J_per_cycle": CLK["sky130_fd_sc_hd__dfxtp_1"] + PIN["sky130_fd_sc_hd__dfxtp_1", "CLK"] * V * V}
    N = 400
    for P in (0, 1):
        tb = "module tb; reg clk=0; reg [63:0] x; reg [15:0] m,s; reg [6:0] ca; wire [9:0] y; hybrid_col u(clk,x,m,s,ca,y); integer i,sd; initial begin $dumpfile(\"@VCD@\"); sd=7; m=%d; s=%d; x=0; ca=0; repeat(12) begin #5 clk=1; #5 clk=0; end $dumpvars(1,u); for(i=0;i<%d;i=i+1) begin x={$random(sd),$random(sd)}; ca=$random(sd); #5 clk=1; #5 clk=0; end $finish; end endmodule" % (random.Random(1).getrandbits(16), random.Random(2).getrandbits(16), N)
        out[f"hybrid_P{P}"] = run(f"hy{P}", DG.SCR / f"{LIB}_P{P}/col.v", "hybrid_col", tb, N)
    for NB in (32, 16, 8, 4):
        p = DG.SCR / f"cc_{NB}_0/col.v"
        if not p.exists():
            continue
        tb = "module tb; reg clk=0; reg [%d:0] code; reg hi,neg,first; wire [26:0] y; ccsum u(clk,code,{%d{1'b0}},hi,neg,first,y); integer i,k,sd; initial begin $dumpfile(\"@VCD@\"); sd=7; code=0; hi=0; neg=0; first=1; repeat(20) begin #5 clk=1; #5 clk=0; end $dumpvars(1,u); for(i=0;i<%d;i=i+1) begin for(k=0;k<%d;k=k+1) code[8*k +: 8]=$random(sd)>>>26; hi=i[0]; neg=i[1]; first=(i%%4==0); #5 clk=1; #5 clk=0; end $finish; end endmodule" % (8 * NB - 1, 2 * NB, N, NB)
        out[f"ccsum_NB{NB}"] = run(f"cc{NB}", p, "ccsum", tb, N)
    json.dump(out, open(DG.HERE / "results/energy.json", "w"), indent=1)
    for k, v in out.items():
        print(k, v if not isinstance(v, dict) else {a: (f"{b * 1e12:.2f} pJ" if a[0] == "E" else b) for a, b in v.items()})

if __name__ == "__main__":
    main()
