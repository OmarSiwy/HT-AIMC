"""Digital half of the split weight: exact sum over N rows of sign(w) x d 2^k, built from explicit ASAP7 FA / HA / AOI22 / DFF cells. Own NLDM timing (worst rise/fall, worst `when`, one slew per net), own bit-true check, yosys `stat` for the cell area.
usage: dig.py LIBDIR OUT.json       LIBDIR holds {SIMPLE,AO,INVBUF,SEQ}_{TT,SS}.lib (RVT nldm, unzipped)
Row: x and ~x (6 bit two's complement, registered) are broadcast; a cell is 6 AOI22 (x & dp | ~x & dn), one per row and digital bit. The one's complement and the sign-bit correction are constants of the stored weights, so they are one static word per column, not a row of logic.
Tree: Dadda 3:2 levels, a register on every live bit after every `lv` levels; the last two rows go to a ripple adder cut into `seg`-bit pieces with a register between pieces. FA and the flop invert, so polarity is tracked per bit and an inverter is placed only where an FA sees mixed polarity.
Clock = (clk-to-q + cells + setup) x 1.15 (wire detour, derate) + 10 ps skew and jitter; wire from placement ('geo': mean-of-inputs position, 2.16 um per row, 0.2 fF/um, repeaters beyond 20 um); flat 2 and 5 fF per net as sensitivity. History: the first version of this file assumed 5 fF a priori, then 2 fF was made the base after 5 fF was seen to be slow; the placement model replaced both."""
import json, math, os, random, re, subprocess, sys, tempfile
def block(t, i):
    d, j = 0, t.index('{', i)
    for k in range(j, len(t)):
        if t[k] == '{': d += 1
        elif t[k] == '}':
            d -= 1
            if not d: return t[j+1:k]
def num(s): return [float(x) for x in re.findall(r'[-\d.eE+]+', s)]
class Lib:
    def __init__(s, d, c, cells, fl='RVT'):
        s.c = {}
        for f in ('SIMPLE', 'AO', 'INVBUF', 'SEQ'):
            t = open(f'{d}/{f}_{c}.lib' if fl == 'RVT' else f'{d}/{f}_{fl}_{c}.lib').read()
            for n in cells:
                m = re.search(r'cell \(' + n + r'_ASAP7_75t_\w+\) *\{', t)
                if not m: continue
                b = block(t, m.start()); o = dict(area=float(re.search(r'area : ([\d.]+)', b).group(1)), pins={}, arcs={})
                for p in re.finditer(r'\bpin \((\w+)\) *\{', b):
                    pb = block(b, p.start()); cm = re.search(r'[^_]capacitance : ([\d.]+)', pb); o['pins'][p.group(1)] = float(cm.group(1)) if cm else 0.
                    for tm in re.finditer(r'\btiming \(\) *\{', pb):
                        tb = block(pb, tm.start()); rp = re.search(r'related_pin : "(\w+)"', tb).group(1); ty = (re.search(r'timing_type : "?(\w+)', tb) or [0, ''])[1]
                        for kind, name in (('d', 'cell_rise'), ('d', 'cell_fall'), ('s', 'rise_transition'), ('s', 'fall_transition'), ('setup', 'rise_constraint'), ('setup', 'fall_constraint')):
                            if kind == 'setup' and ty != 'setup_rising': continue
                            for tt in re.finditer(name + r' \([^)]*\) *\{', tb):
                                x = block(tb, tt.start())
                                if 'index_2' not in x: continue
                                i1 = num(re.search(r'index_1 \("([^"]*)"', x).group(1)); i2 = num(re.search(r'index_2 \("([^"]*)"', x).group(1))
                                v = [num(q) for q in re.findall(r'"([^"]*)"', x[x.index('values'):])]
                                o['arcs'].setdefault((p.group(1), rp, kind), []).append((i1, i2, v))
                s.c[n] = o
    def look(s, n, pin, rp, kind, x, y):
        best = 0
        for i1, i2, v in s.c[n]['arcs'].get((pin, rp, kind), []):
            a = min(max(next((k for k in range(len(i1)-1) if x <= i1[k+1]), len(i1)-2), 0), len(i1)-2); b = min(max(next((k for k in range(len(i2)-1) if y <= i2[k+1]), len(i2)-2), 0), len(i2)-2)
            fx, fy = min(max((x-i1[a])/(i1[a+1]-i1[a]), 0), 1), min(max((y-i2[b])/(i2[b+1]-i2[b]), 0), 1)
            best = max(best, (1-fx)*((1-fy)*v[a][b]+fy*v[a][b+1])+fx*((1-fy)*v[a+1][b]+fy*v[a+1][b+1]))
        return best
CELLS = ('FAx1', 'HAxp5', 'AOI22xp5', 'INVx1', 'DFFHQNx1', 'BUFx2')
def lib(d, c='TT', fl='RVT'): return Lib(d, c, CELLS, fl)
class Net:
    """netlist under construction: cells are (type, {pin: net}, {pin: net}); net = (name); bit = (net, polarity, weight position)."""
    def __init__(s): s.cells, s.n = [], 0
    def new(s): s.n += 1; return f'n{s.n}'
    def inv(s, n): y = s.new(); s.cells.append(('INVx1', {'A': n}, {'Y': y})); return y
    def ff(s, n): y = s.new(); s.cells.append(('DFFHQNx1', {'D': n, 'CLK': 'clk'}, {'QN': y})); return y
    def add3(s, a, b, c):
        p = [a, b, c]; pol = 1 if sum(x[1] for x in p) >= 2 else 0
        n = [x[0] if x[1] == pol else s.inv(x[0]) for x in p]; sn, cn = s.new(), s.new()
        s.cells.append(('FAx1', dict(A=n[0], B=n[1], CI=n[2]), dict(SN=sn, CON=cn))); return (sn, 1-pol), (cn, 1-pol)
    def add2(s, a, b):
        pol = a[1]; n = [a[0], b[0] if b[1] == pol else s.inv(b[0])]
        if pol: sn, cn = s.new(), s.new(); s.cells.append(('HAxp5', dict(A=n[0], B=n[1]), dict(SN=sn, CON=cn))); return (sn, 0), (cn, 0)
        raise ValueError
def dadda(h):
    d = [2]
    while d[-1] < h: d.append(d[-1]*3//2)
    return d[:-1][::-1] if d[-1] >= h else d[::-1]
def build(N, bits, lv, seg, wx=6):
    """column: N rows, digital weight bits at positions `bits` (powers of two), output modulo 2^W."""
    nt = Net(); W = wx+max(bits)+math.ceil(math.log2(N))+1; col = [[] for _ in range(W)]; inp, regs, pipe = [], 0, 0
    for r in range(N):
        for k in bits:
            for j in range(wx):
                y = nt.new(); nt.cells.append(('AOI22xp5', dict(A1=f'x{r}_{j}', A2=f'dp{r}_{k}', B1=f'xb{r}_{j}', B2=f'dn{r}_{k}'), dict(Y=y))); col[j+k].append((y, 1, (r, k, j)))
    col = [[(a, int(t[2] == wx-1)) for a, _, t in c] for c in col]     # AOI output is the complement (polarity 0); the sign bit is WANTED complemented (weight -32 b = 32(1-b) - 32), so it counts as true
    targets = dadda(max(len(c) for c in col)); since = 0
    for t in targets:
        nxt = [[] for _ in range(W)]; cin = [[] for _ in range(W+1)]       # carries made in this level: they count in the height of the next column, but are consumed only in the next level
        for w in range(W):
            c = sorted(col[w], key=lambda b: b[1]); out = []
            while len(c)+len(out)+len(cin[w]) > t:
                over = len(c)+len(out)+len(cin[w])-t
                if over == 1:
                    i, j = c.pop(0), c.pop(0)
                    if i[1] == 0: i = (nt.inv(i[0]), 1)
                    if j[1] == 0: j = (nt.inv(j[0]), 1)
                    sm, ca = nt.add2(i, j)
                else: sm, ca = nt.add3(c.pop(0), c.pop(0), c.pop(0))
                out.append(sm); cin[w+1].append(ca)
            nxt[w] = c+out+cin[w]
        col = nxt; since += 1
        if since == (lv if not isinstance(lv, (list, tuple)) else lv[min(regs, len(lv)-1)]):
            col = [[(nt.ff(b[0]), 1-b[1]) for b in c] for c in col]; since = 0; regs += 1
    # final ripple in pieces of `seg`, register between pieces (high parts and done sums delayed)
    col = [[(nt.ff(b[0]), 1-b[1]) for b in c] for c in col] if since else col; regs += bool(since)
    outb = [None]*W; carry = None; w = 0
    while w < W:
        for j in range(w, min(w+seg, W)):
            ops = [b for b in col[j]] + ([carry] if carry else [])
            if len(ops) == 0: outb[j] = None; carry = None; continue
            if len(ops) == 1: outb[j] = ops[0]; carry = None
            elif len(ops) == 2:
                a, b = ops
                if a[1] == 0: a = (nt.inv(a[0]), 1)
                if b[1] == 0: b = (nt.inv(b[0]), 1)
                outb[j], carry = nt.add2(a, b)
            else: outb[j], carry = nt.add3(*ops)
        w += seg
        if w < W:
            outb = [b and (nt.ff(b[0]), 1-b[1]) for b in outb]; carry = carry and (nt.ff(carry[0]), 1-carry[1]); col = [[]]*0+[[(nt.ff(b[0]), 1-b[1]) for b in c] if j >= w else [] for j, c in enumerate(col)]; regs += 1
    outb = [b and (nt.ff(b[0]), 1-b[1]) for b in outb]; regs += 1
    return nt, outb, W, regs
def place(nt, pitch):
    """position (um) along the column of every net: AOI outputs at their row, every other cell at the mean of its inputs. -> per-net wire length = farthest sink + 2 um local."""
    pos, snk = {}, {}
    for t, i, o in nt.cells:
        if t == 'AOI22xp5': p = int(i['A1'][1:].split('_')[0])*pitch
        else:
            q = [pos[n] for n in i.values() if n in pos]; p = sum(q)/len(q) if q else 0.
        for n in i.values():
            if n in pos: snk[n] = max(snk.get(n, 0.), abs(pos[n]-p))
        for n in o.values(): pos[n] = p
    return {n: snk.get(n, 0.)+2. for n in pos}
WIRE_FF_UM, REP_PS_UM, REP_AT = 0.2, 0.5, 20.0      # ASSUMED: 0.2 fF/um; nets longer than 20 um are repeatered at 0.5 ps/um, the driver seeing 20 um
def sta(nt, L, wire, der=1.15, skew=10.):
    """wire: fF per net (number) or dict net -> length um."""
    load = {}
    for t, i, o in nt.cells:
        for p, n in i.items(): load[n] = load.get(n, 0)+L.c[t]['pins'].get(p, 0)
    geo = isinstance(wire, dict); wl = lambda n: wire.get(n, 2.) if geo else 0.
    C = lambda n: load.get(n, 0)+(min(wl(n), REP_AT)*WIRE_FF_UM if geo else wire); X = lambda n: max(0., wl(n)-REP_AT)*REP_PS_UM
    ar, sl = {}, {}; worst = 0
    for t, i, o in nt.cells:                                # topological order
        if t == 'DFFHQNx1':
            d = i['D']
            if d in ar: worst = max(worst, ar[d]+L.look(t, 'D', 'CLK', 'setup', sl.get(d, 20), 20))
            n = o['QN']; c = C(n); ar[n] = L.look(t, 'QN', 'CLK', 'd', 20, c)+X(n); sl[n] = L.look(t, 'QN', 'CLK', 's', 20, c); continue
        done = {}
        for p in sorted(o):                                 # CON before SN
            n = o[p]; c = C(n); a = s = 0.
            for ip, inn in i.items():
                if t == 'AOI22xp5' and ip in ('A2', 'B2'): continue      # dp, dn are static
                x0, s0 = ar.get(inn, 40.), sl.get(inn, 25.); d = L.look(t, p, ip, 'd', s0, c); assert d > 0, (t, p, ip); a, s = max(a, x0+d), max(s, L.look(t, p, ip, 's', s0, c))
            if p == 'SN' and (('SN', 'CON', 'd') in L.c[t]['arcs']): a0, s0 = done['CON']; a, s = max(a, a0+L.look(t, 'SN', 'CON', 'd', s0, c)), max(s, L.look(t, 'SN', 'CON', 's', s0, c))
            done[p] = (a, s); ar[n], sl[n] = a+X(n), s
    return worst*der+skew
def stat(nt):
    k = {}
    for t, *_ in nt.cells: k[t] = k.get(t, 0)+1
    return k
def simulate(nt, outb, vec, N, bits, wx=6):
    """bit-true check: full evaluation, flops transparent-inverting (a fixed-latency pipeline holds one input)."""
    val = {}
    for (n, v) in vec.items(): val[n] = v
    M = (1 << 64)-1
    for t, i, o in nt.cells:
        if t == 'AOI22xp5': val[o['Y']] = ~((val[i['A1']] & val[i['A2']]) | (val[i['B1']] & val[i['B2']])) & M
        elif t == 'INVx1': val[o['Y']] = ~val[i['A']] & M
        elif t == 'DFFHQNx1': val[o['QN']] = ~val[i['D']] & M
        elif t == 'FAx1': a, b, c = val[i['A']], val[i['B']], val[i['CI']]; val[o['SN']] = ~(a ^ b ^ c) & M; val[o['CON']] = ~((a & b) | (b & c) | (a & c)) & M
        elif t == 'HAxp5': a, b = val[i['A']], val[i['B']]; val[o['SN']] = ~(a ^ b) & M; val[o['CON']] = ~(a & b) & M
    return [None if b is None else (val[b[0]] ^ (0 if b[1] else M)) for b in outb]
def check(nt, outb, N, bits, W, wx=6, trials=3):
    """tree output + static constant of the weights == exact signed sum, modulo 2^W, on 64 random x words per random weight set."""
    rng = random.Random(1); M = (1 << 64)-1
    for t in range(trials):
        xs = [[rng.choice((-31, 31)) if t == 2 else rng.randint(-31, 31) for _ in range(64)] for _ in range(N)]; m = [rng.choice((-7, 7)) if t == 2 else rng.randint(-7, 7) for _ in range(N)]; vec = {}; const = 0
        for r in range(N):
            for j in range(wx): vec[f'x{r}_{j}'] = sum(((xs[r][v] >> j) & 1) << v for v in range(64)); vec[f'xb{r}_{j}'] = ~vec[f'x{r}_{j}'] & M
            for k in bits:
                d = (abs(m[r]) >> k) & 1; vec[f'dp{r}_{k}'] = M*(d and m[r] > 0); vec[f'dn{r}_{k}'] = M*(d and m[r] < 0); const += (d and m[r] < 0)*2**k - 32*2**k
        o = simulate(nt, outb, vec, N, bits)
        for v in range(64):
            raw = sum(((o[j] >> v) & 1) << j for j in range(W) if o[j] is not None); ex = sum((xs[r][v] if m[r] > 0 else -xs[r][v])*(((abs(m[r]) >> k) & 1) << k) for r in range(N) for k in bits)
            assert (raw+const-ex) % (1 << W) == 0, (raw, const, ex)
    return True
def yosys_area(nt, L, ydir, yo):
    with tempfile.TemporaryDirectory() as d:
        ports = sorted({n for t, i, o in nt.cells for n in i.values() if n[0] in 'xd' or n == 'clk'}); outs = [n for n in {o2 for _, _, o in nt.cells for o2 in o.values()} - {n for _, i, _ in nt.cells for n in i.values()}]
        s = 'module t(' + ','.join(ports+outs) + ');\n' + ''.join(f'input {n};\n' for n in ports)+''.join(f'output {n};\n' for n in outs)
        for q, (t, i, o) in enumerate(nt.cells): s += f'{t}_ASAP7_75t_R u{q}(' + ','.join(f'.{p}({n})' for p, n in {**i, **o}.items()) + ');\n'
        open(d+'/t.v', 'w').write(s+'endmodule\n')
        libs = [f'{ydir}/{k}_TT.lib' for k in ('SIMPLE', 'AO', 'INVBUF', 'SEQ')]
        open(d+'/y.ys', 'w').write(''.join(f'read_liberty -ignore_miss_func -lib {l}\n' for l in libs)+f'read_verilog {d}/t.v\nhierarchy -check -top t\nstat '+' '.join(f'-liberty {l}' for l in libs)+'\n')
        r = subprocess.run([yo, d+'/y.ys'], capture_output=True, text=True, timeout=540).stdout; m = re.findall(r'Chip area for module .*: ([\d.]+)', r); assert m, r[-500:]; return float(m[-1])
def activity(nt, N, bits, wx=6, hist=(0.139, 0.262, 0.213, 0.157, 0.102, 0.062, 0.033, 0.031), rms=10.4, nvec=64, seed=5, lens=None):
    """Zero-delay toggle counts per vector, inputs drawn like the network's codes (Gaussian, rms 10.4 = measured, clipped) and weights by the measured |m| histogram. Returns per-cell-type {FA input changes, DFF output toggles, AOI output toggles} per MVM for the whole column. No glitches (reported separately as a factor)."""
    rng = random.Random(seed); M = (1 << nvec)-1; vec = {}
    for r in range(N):
        xs = [max(-31, min(31, round(rng.gauss(0, rms)))) for _ in range(nvec)]
        for j in range(wx): vec[f'x{r}_{j}'] = sum(((xs[v] >> j) & 1) << v for v in range(nvec)); vec[f'xb{r}_{j}'] = ~vec[f'x{r}_{j}'] & M
        m = rng.choices(range(8), hist)[0]*rng.choice((-1, 1))
        for k in bits: d = (abs(m) >> k) & 1; vec[f'dp{r}_{k}'] = M*(d and m > 0); vec[f'dn{r}_{k}'] = M*(d and m < 0)
    val = dict(vec); pc = lambda v: bin(v & (M >> 1)).count('1'); tog = lambda n: pc(val[n] ^ (val[n] >> 1)); out = dict(FA=0, FA_any=0, DFF=0, AOI=0, ffs=0)
    for t, i, o in nt.cells:
        if t == 'AOI22xp5': val[o['Y']] = ~((val[i['A1']] & val[i['A2']]) | (val[i['B1']] & val[i['B2']])) & M; out['AOI'] += tog(o['Y'])
        elif t == 'INVx1': val[o['Y']] = ~val[i['A']] & M
        elif t == 'DFFHQNx1': val[o['QN']] = ~val[i['D']] & M; out['DFF'] += tog(o['QN']); out['ffs'] += 1
        elif t == 'FAx1':
            a, b, c = val[i['A']], val[i['B']], val[i['CI']]; val[o['SN']] = ~(a ^ b ^ c) & M; val[o['CON']] = ~((a & b) | (b & c) | (a & c)) & M
            ch = (a ^ (a >> 1)) | (b ^ (b >> 1)) | (c ^ (c >> 1)); out['FA'] += pc(ch)
        elif t == 'HAxp5': a, b = val[i['A']], val[i['B']]; val[o['SN']] = ~(a ^ b) & M; val[o['CON']] = ~(a & b) & M; out['FA'] += 0.5*pc((a ^ (a >> 1)) | (b ^ (b >> 1)))
    out['wire_um'] = sum(tog(n)*wl for n, wl in lens.items() if n in val) if lens else 0.
    return {k: v/(nvec-1) if k != 'ffs' else v for k, v in out.items()}
EN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'asap7', 'digital', 'energy.json')))
def energy_per_row(nt, N, bits, glitch=1.5, aoi_fJ=0.35, clk=1.35, lens=None):
    """J per row of column per MVM: FA changes x simulated 0.865 fJ x glitch, DFF hold + toggle x 1.35 clock tree (compare7's factor), AOI22 0.35 fJ per output toggle [assumed, glitch counted too]."""
    a = activity(nt, N, bits, lens=lens); e = a['wire_um']*WIRE_FF_UM*0.5*0.49*glitch + a['FA']*EN['fa_per_change_fJ']*glitch + (a['ffs']*EN['dff_hold_fJ']+a['DFF']*(EN['dff_toggle_fJ']-EN['dff_hold_fJ']))*clk + a['AOI']*aoi_fJ*glitch; return e*1e-15/N, a
EXTRA_UM2 = 0.11      # per cell and copy: row broadcast repeaters (12 wires, 16 cells per repeater) and the row-line registers every 64 columns [derived]
PITCH = 2.16          # um per row in the column direction (8 cell rows of 0.27 um), ASSUMED; the column width follows from the area
def options(D, out, Ns=(256,)):
    """per digital bit count, levels per register, ripple segment, flavour and wire model ('geo' = placement; numbers = fF per net): period ps, um2 per row (one copy), J per row per MVM. Saved after every point; a rerun continues."""
    T = json.load(open(out)) if os.path.exists(out) else []; done = {(t['N'], t['nbits'], t['lv'], t['seg']) for t in T}; libs = {f: lib(D, 'TT', f) for f in ('RVT', 'LVT')}; R = libs['RVT']
    for N in Ns:
        for bits in ((2,), (1, 2), (0, 1, 2)):
            for lv in (1, 2, 3):
                for seg in (1, 2):
                    if (N, len(bits), lv, seg) in done: continue
                    nt, o, W, rg = build(N, bits, lv, seg); check(nt, o, N, bits, W, trials=3); st = stat(nt); L_ = place(nt, PITCH); lens = sorted(L_.values())
                    a = sum(R.c[t]['area']*c for t, c in st.items())/N + 2*0.05832*len(bits) + EXTRA_UM2
                    eg, act = energy_per_row(nt, N, bits, lens=L_); e0, _ = energy_per_row(nt, N, bits)
                    for f, l in libs.items():
                        for w in ('geo', 2., 5.): T.append(dict(N=N, nbits=len(bits), lv=lv, seg=seg, flavour=f, wire_fF=w, period_ps=sta(nt, l, L_ if w == 'geo' else w), um2_per_row=a, J_per_row=eg if w == 'geo' else e0+act['wire_um']*0, dff_per_row=st['DFFHQNx1']/N, fa_per_row=st['FAx1']/N, mean_um=sum(lens)/len(lens), p95_um=lens[int(.95*len(lens))], max_um=lens[-1]))
                    json.dump(T, open(out, 'w')); print(N, bits, lv, seg, round(a, 2), {(t['flavour'], t['wire_fF']): round(t['period_ps']) for t in T[-6:]}, f'{eg*1e15:.1f} fJ/row (wire {(eg-e0)*1e15:.1f}) net um mean {sum(lens)/len(lens):.0f} p95 {lens[int(.95*len(lens))]:.0f} max {lens[-1]:.0f}', flush=True)
    return T
if __name__ == '__main__' and len(sys.argv) >= 3:
    options(sys.argv[1], sys.argv[2], tuple(int(x) for x in sys.argv[3].split(',')) if len(sys.argv) > 3 else (256,))
