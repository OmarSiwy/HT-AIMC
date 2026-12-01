"""Gate-level simulation with instance delays (liberty, at the loads of the placed netlist), iverilog inertial delays, VCD toggle counts.
Delays: one rise and one fall value per cell output (the worst input arc at the instance's slew), 1 ps resolution. Glitches narrower than the gate delay are removed (inertial)."""
import os, re, subprocess, math
import numpy as np
import sta as S

def vexpr(f):
    return f.replace('!', '~')

def netlist_verilog(nl, lib, sta, wconst, name='dut'):
    """wconst: {latch output net: 0/1}; latches become constants"""
    used = lambda b: 'n%d' % b if not isinstance(b, str) else f"1'b{b}"
    ports, decl, body = [], [], []
    for p, (d, bits) in nl.ports.items():
        ports.append(p)
        decl.append(f'  {"input" if d == "input" else "output"} {"[%d:0] " % (len(bits) - 1) if len(bits) > 1 else ""}{p};')
    nets = set(nl.driver) | {b for p, (d, bits) in nl.ports.items() for b in bits if not isinstance(b, str)} | set(b for b in nl.sinks if not isinstance(b, str))
    decl += [f'  wire n{b};' for b in sorted(nets) if b != nl.clk]
    for p, (d, bits) in nl.ports.items():
        for i, b in enumerate(bits):
            s = f'{p}[{i}]' if len(bits) > 1 else p
            if d == 'input':
                body.append(f'  assign {used(b)} = {s};' if b != nl.clk else f'  wire n{b} = {s};')
            else:
                body.append(f'  assign {s} = {used(b)};')
    for n, (t, con) in nl.cells.items():
        c = lib.cells[t]
        if c['seq'] and c['seq'][0] == 'latch':
            o = [p for p, pin in c['pins'].items() if pin['dir'] == 'output'][0]
            if con.get(o) in nl.sinks:
                body.append(f'  assign {used(con[o])} = 1\'b{wconst[con[o]]};')
            continue
        if c['seq']:
            for p, pin in c['pins'].items():
                if pin['dir'] == 'output' and p in con:
                    r, f = sta.out_d.get((n, p), (0.3, 0.3))
                    d = max(1, round(1000 * (r + f) / 2))
                    q = used(con[p])
                    body.append(f'  reg q{con[p]} = 0; always @(posedge n{nl.clk}) q{con[p]} <= #{d} {used(con[c["seq"][2]])}; assign {q} = q{con[p]};')
            continue
        for p, pin in c['pins'].items():
            if pin['dir'] == 'output' and p in con:
                r, f = sta.out_d.get((n, p), (0.05, 0.05))
                e = vexpr(pin['func'])
                e = re.sub(r'[A-Za-z_]\w*', lambda m: '(' + used(con[m.group(0)]) + ')', e)
                body.append(f'  assign #({max(1, round(1000 * r))},{max(1, round(1000 * f))}) {used(con[p])} = {e};')
    return f'module {name} ({", ".join(ports)});\n' + '\n'.join(decl + body) + '\nendmodule\n'

def run(nl, lib, sta, tag, x_ports, w_bits, wpin_of_latch, T_ps, warm, out_port='y'):
    """x_ports: list of {port: int} per clock; returns (y value per clock, toggles per clock per net over the last len-warm clocks)"""
    wconst = {}
    for n, (t, con) in nl.cells.items():
        if lib.cells[t]['seq'] and lib.cells[t]['seq'][0] == 'latch':
            i, b = wpin_of_latch(n)
            wconst[con['Q']] = w_bits[i][b]
    base = os.path.join(S.SCR, 'gs_' + tag)
    outw = len(nl.ports[out_port][1]) if out_port in nl.ports else 1
    tb = ['`timescale 1ps/1ps', netlist_verilog(nl, lib, sta, wconst)]
    pn = [p for p, (d, _) in nl.ports.items() if d == 'input' and p not in ('clk',)]
    decl = [f'reg [{max(1, len(nl.ports[p][1])) - 1}:0] {p};' for p in pn]
    outs = [p for p, (d, _) in nl.ports.items() if d == 'output']
    wo = [f'wire [{len(nl.ports[p][1]) - 1}:0] {p};' for p in outs]
    conn = ', '.join(f'.{p}({p})' for p in ['clk'] + pn + outs)
    half = T_ps // 2
    N = len(x_ports)
    memw = {p: len(nl.ports[p][1]) for p in pn}
    drive = [f'reg [{memw[p] - 1}:0] m_{p} [0:{N - 1}];' for p in pn]
    for p in pn:
        open(f'{base}_{p}.hex', 'w').write('\n'.join('%x' % v.get(p, 0) for v in x_ports) + '\n')
    ini = '\n'.join(f'$readmemh("{base}_{p}.hex", m_{p});' for p in pn)
    tb.append(f'''module tb; reg clk; integer k, fo; {" ".join(decl)} {" ".join(wo)} {" ".join(drive)}
 dut u({conn});
 initial begin clk = 0; {ini} fo = $fopen("{base}.out", "w");
  {"".join(f"{p} = m_{p}[0];" for p in pn)}
  for (k = 0; k < {N}; k = k + 1) begin
    #{half} clk = 1; #20 {"".join(f"{p} = m_{p}[k < {N - 1} ? k + 1 : k];" for p in pn)} 
    #{half - 20} clk = 0; $fdisplay(fo, "%b", {out_port});
    if (k == {warm}) begin $dumpfile("{base}.vcd"); $dumpvars(1, u); end
  end
  $fclose(fo); $finish; end
endmodule''')
    open(base + '.v', 'w').write('\n'.join(tb))
    subprocess.run(['iverilog', '-g2012', '-o', base + '.vvp', base + '.v'], check=True)
    subprocess.run(['vvp', '-n', base + '.vvp'], check=True, stdout=subprocess.DEVNULL)
    ys = []
    for l in open(base + '.out'):
        s = l.strip()
        ys.append(None if 'x' in s else int(s, 2) - (1 << len(s)) * (s[0] == '1'))
    # VCD toggles
    ids, cnt, t, hold = {}, {}, 0, {}
    import collections
    tog = collections.Counter()
    insig = {}
    cur = {}
    for l in open(base + '.vcd'):
        c = l[0]
        if c == '$':
            if l.startswith('$var'):
                f = l.split()
                ids[f[3]] = f[4]
        elif c in '01xz':
            i = l[1:].rstrip('\n')
            if cur.get(i) is not None and cur[i] != c and c in '01' and cur[i] in '01':
                tog[i] += 1
            cur[i] = c
    os.remove(base + '.vcd')
    nclk = N - warm - 1
    res = {}
    for i, v in ids.items():
        m = re.fullmatch(r'n(\d+)', v)
        if m:
            res[int(m.group(1))] = tog.get(i, 0) / nclk
    return ys, res, nclk
