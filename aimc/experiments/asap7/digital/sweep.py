"""Digital native 6-bit column on ASAP7 (RVT, TT 0.7 V 25 C liberty): pipeline depth sweep with yosys + abc. usage: sweep.py LIBDIR OUT.json   (LIBDIR: the unzipped nldm files SIMPLE, INVBUF, AO, OA, SEQ)
Every design is functionally identical: 64 rows, sign-magnitude 6-bit x times 4-bit w, adder tree to one 15-bit sum. Reported: cell area, worst register-to-register logic delay (abc stime, no wires). Clock = delay + clk-to-q + setup + skew, all three read as ASSUMED constants."""
import json, os, re, subprocess, sys, tempfile
L, OUT = sys.argv[1:3]; K = 64
def rtl(mult_regs, csa, lvl):
    o = ['module col(input clk, input [%d:0] xm, input [%d:0] xs, input [%d:0] wm, input [%d:0] ws, output [15:0] y);' % (5*K-1, K-1, 3*K-1, K-1), 'reg [%d:0] xmr; reg [%d:0] xsr; always @(posedge clk) begin xmr<=xm; xsr<=xs; end' % (5*K-1, K-1)]
    cur = []
    for i in range(K):
        a, b = f'xmr[{5*i}+:5]', f'wm[{3*i}+:3]'
        pps = [f'{{{{{3-k}{{1\'b0}}}}, ({a} & {{5{{{b}[{k}]}}}}), {k}\'b0}}' if k else f'{{3\'b0, ({a} & {{5{{{b}[0]}}}})}}' for k in range(3)]
        sg = f'(xsr[{i}]^ws[{i}])'
        if mult_regs == 0: o.append(f'wire [7:0] p{i} = {a} * {b}; reg signed [8:0] r{i}; always @(posedge clk) r{i} <= {sg} ? -$signed({{1\'b0,p{i}}}) : $signed({{1\'b0,p{i}}});')
        elif mult_regs == 1: o.append(f'reg [7:0] p{i}; reg s{i}; always @(posedge clk) begin p{i} <= {a} * {b}; s{i} <= {sg}; end reg signed [8:0] r{i}; always @(posedge clk) r{i} <= s{i} ? -$signed({{1\'b0,p{i}}}) : $signed({{1\'b0,p{i}}});')
        else: o.append(f'reg [7:0] a{i}, b{i}, c{i}; reg s{i}; always @(posedge clk) begin a{i} <= {{3\'b0,{a}&{{5{{{b}[0]}}}}}}; b{i} <= {{2\'b0,{a}&{{5{{{b}[1]}}}},1\'b0}}; c{i} <= {{1\'b0,{a}&{{5{{{b}[2]}}}},2\'b0}}; s{i}<={sg}; end reg [7:0] u{i}; reg [7:0] v{i}; reg t{i}; always @(posedge clk) begin u{i} <= a{i}+b{i}; v{i} <= c{i}; t{i} <= s{i}; end reg signed [8:0] r{i}; always @(posedge clk) r{i} <= t{i} ? -$signed({{1\'b0,(u{i}+v{i})}}) : $signed({{1\'b0,(u{i}+v{i})}});')
        cur.append(f'r{i}')
    n, w, j = K, 9, 0
    while n > 1:
        nx = []
        for k in range(n//2):
            nm = f't{j}_{k}'; w2 = w+1; reg = (j+1) % lvl == 0
            o.append((f'reg signed [{w2-1}:0] {nm}; always @(posedge clk) {nm} <= {cur[2*k]} + {cur[2*k+1]};' if reg else f'wire signed [{w2-1}:0] {nm} = {cur[2*k]} + {cur[2*k+1]};')); nx.append(nm)
        cur, n, w, j = nx, n//2, w+1, j+1
    return '\n'.join(o)+f'\nassign y = {cur[0]}; endmodule\n'
def run(mr, lvl, D):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/c.v', 'w').write(rtl(mr, 0, lvl)); libs = ' '.join(f'-liberty {L}/{k}.lib' for k in ('SIMPLE', 'INVBUF', 'AO', 'OA'))
        ys = f'read_verilog {d}/c.v\nsynth -top col -flatten\ndfflibmap -liberty {L}/SEQ.lib\nabc {libs} -D {D} -script +strash;ifraig;scorr;dc2;dch,-f;map,-B,0.9,-D,{D};topo;buffer,-c;topo;upsize,-D,{D};dnsize,-D,{D};stime,-p\nstat -liberty {L}/SIMPLE.lib -liberty {L}/INVBUF.lib -liberty {L}/AO.lib -liberty {L}/OA.lib -liberty {L}/SEQ.lib\n'
        open(d+'/y.ys', 'w').write(ys); t = subprocess.run(['yosys', d+'/y.ys'], capture_output=True, text=True, timeout=540); t = t.stdout+t.stderr
    de = re.findall(r'Delay =\s*([\d.]+) ps', t); ar = re.findall(r'Chip area for module .*: ([\d.]+)', t); ff = re.findall(r'DFFHQNx\d_ASAP7_75t_R\s+(\d+)', t); assert de and ar, t[-800:]
    return dict(mult_regs=mr, regs_every=lvl, delay_ps=float(de[-1]), cells_um2=float(ar[-1]), flops=sum(map(int, ff)))
if __name__ == '__main__':
    from concurrent.futures import ThreadPoolExecutor
    jobs = [(mr, lvl, D) for mr in (0, 1, 2) for lvl in (1, 2) for D in (90, 200)]
    with ThreadPoolExecutor(4) as ex: res = list(ex.map(lambda j: run(*j), jobs))
    best = {}
    for r in res:
        per = r['cells_um2']/64/0.70*1.05+4*0.2916*0.6/0.70*1.05; a = per*65536/1e6; clk = r['delay_ps']+45; clk *= 1.10; r.update(clk_ps=clk, area_mm2=a, A=131.072/clk*1e3, B100=131.072/clk*1e3/a*100); print(r['mult_regs'], r['regs_every'], f"delay {r['delay_ps']:.0f} ps clock {clk:.0f} ps cells {r['cells_um2']:.0f} um2 area {a:.2f} mm2 A {r['A']:.0f} B {r['B100']:.0f}", flush=True)
    json.dump(res, open(OUT, 'w'), indent=1)
