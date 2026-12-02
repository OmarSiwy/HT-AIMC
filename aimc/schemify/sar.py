"""Converter of the corrected Free tile: 7-cycle nonbinary partial loop-unrolled asynchronous SAR (proposal Block 4 and 5), transistor level.
C1 (1b) -> C2 (2b, 3 dual-input comparators, thresholds -32/0/+32 LSB) -> C3 (2b, -9/0/+9) -> fine A, B, A, B (1b each).
CDAC: 10 % of C_h as MOM, 258 units of 0.5 LSB per side (120 | 3 x 32 | 3 x 9 | 8, 4, 2, 1), thermometer for the 2b stages, monotonic switching:
every bottom plate rests at VDD and the side the comparator points to drops to 0, driven straight from the comparator output (fine bits through a set latch).
Run: python3 sar.py (writes cells and benches; check() runs the redundancy proof)."""
import math, sys
from gen import shcomp as _shcomp, shbench
CELLS = {}


def shcomp(name, doc, pins, devs, category='analog'):
    CELLS[name] = devs; _shcomp(name, doc, pins, devs, category)


def tally(name, k=1, t=None):
    """fins per device flavour and capacitance per kind (C_int MOS caps 'CI', CDAC MOM 'CD_') of a cell, sub-cells expanded"""
    t = {} if t is None else t
    for sym, n, par, con in CELLS[name]:
        if sym.startswith('./'): tally(sym[2:], k, t)
        elif sym.startswith('asap7:'): t[sym[6:]] = t.get(sym[6:], 0) + k*par['nfin']
        elif sym == 'core:cap': key = 'C_int (MOS)' if n.startswith('CI') else 'CDAC (MOM)'; t[key] = t.get(key, 0) + k*float(par['value'][:-1])*1e-15
    return t


def area():
    t = tally('sar_ch'); fins = sum(v for q, v in t.items() if not q.startswith('C'))
    a = fins*0.00146*1.3 + t['C_int (MOS)']/(D.MOS_DENS*1e-15) + t['CDAC (MOM)']/(D.MOM_DENS*1e-15)
    print({q: (f'{v*1e15:.1f} fF' if q.startswith('C') else v) for q, v in t.items()}, f'fins {fins}, area {a:.1f} um2 (CDAC MOM counted; it sits over C_h in the proposal)')
    for cl in ('sar_fine', 'sar_c1', 'sar_c2', 'sar_c3'): print(cl, tally(cl))
from cells import m, c, v, b, N, P, NL, PL
import design as D

FCDAC = 0.10                                  # CDAC share of C_h (proposal)
UNITS = 258                                   # 0.5-LSB units per side
CU = FCDAC*D.CH/UNITS                         # unit cap
LSB_PER_VDD = 2*CU/D.CH                       # LSB = VDD * this (nominal: total node cap = C_h)
CGFIN = 34.6e-15/650                          # comparator input gate cap per fin (proposal: 34.6 fF for 650 fins)
COARSE = {'c1': (48, 0, 48, False), 'c2': (80, 20e-15, 56, True), 'c3': (180, 80e-15, 72, True)}   # proposal Block 4 coarse: N_in, C_int, N_latch, dual pair (Free)
T = 1.0e-9                                    # conversion period in the benches: 150 ps sample + 830 ps window

# ---------------------------------------------------------------- redundancy (exhaustive, exact integer arithmetic in 1/64 LSB)
STAGES = [((0,), (120,)), ((-64, 0, 64), (32, 32, 32)), ((-18, 0, 18), (9, 9, 9)), ((0,), (8,)), ((0,), (4,)), ((0,), (2,)), ((0,), (1,))]   # thresholds, caps in 0.5 LSB
W = [60, 16, 16, 16, 4.5, 4.5, 4.5, 4, 2, 1, 0.5]   # LSB weight of each decision (+1 if INP > INN + threshold)


def worst(x, errs, k=0, S=64):
    """max |x - code| over every decision a comparator within errs[k] (1/64 LSB) of its threshold may take"""
    if k == 7: return abs(x)
    th, caps = STAGES[k]; opts = [[]]
    for t in th:
        d = x - t*S//2; opts = [o+[s] for o in opts for s in ([1] if d > errs[k] else [-1] if d < -errs[k] else [1, -1])]
    return max(worst(x - sum(s*cp*S//2 for s, cp in zip(o, caps)), errs, k+1) for o in opts)


def ok(errs, lim=128, S=64): return max(worst(x, errs) for x in range(-lim*S, lim*S+1)) <= S//2


def check():
    E = lambda *a: [round(e*64) for e in a] + [0]*(7-len(a))
    for k, e in enumerate((9.5, 5.5, 3.5)):
        a = [0, 0, 0]; a[k] = e; assert ok(E(*a)); a[k] = e+1/64; assert not ok(E(*a))
    assert ok(E(9.5, 5.5, 3.5)) and ok(E(), 129) and not ok(E(), 130) and not ok([0, 0, 0, 1, 0, 0, 0])
    print('redundancy: C1 +-9.5, C2 +-5.5, C3 +-3.5 LSB exact (alone and together), range +-129 LSB, fine cycles none')


# ---------------------------------------------------------------- cells
def cmp(name, nin, cint, nlatch=100, dual=False):
    """DTFB comparator of cells.dtfb (same devices, same stage-2 clocked tail), FB (= OR of outputs, the ready) as a pin; nin scales stage 1 (650 = the fine one),
    nlatch scales stage 2 (100 = the fine one); dual adds a reference pair (REFP, REFN) of nin fins on the same loads and doubles the tail."""
    k, s = nin/650, nlatch/100; f = lambda x, a: max(1, round(x*a))
    # CHANGE 3 (ours): the feed-backward OR sized for its load (PG and PS gates), fan-out ~4 per stage; the proposal's 6/4-fin inverter cannot move 520 x K fins
    # of PG (FB took > 150 ps). It is built as one inverter per output + NAND2 so OUTP and OUTN see the same load: a NOR2 sized up loads them unequally
    # (series PMOS stack) and gave an offset above 80 uV.
    h = max(3, round((f(520, k) + f(200, s))/12)); g = max(2, round(h/2))
    d = [m(N, 'N1', f(650, k), 'o1n', 'INP', 'tail', 'VSS'), m(N, 'N2', f(650, k), 'o1p', 'INN', 'tail', 'VSS'), m(N, 'NT', f(1625, k)*(2 if dual else 1), 'tail', 'CLK', 'VSS', 'VSS'),
         m(P, 'PL1', f(260, k), 'o1n', 'o1p', 'pg', 'VDD'), m(P, 'PL2', f(260, k), 'o1p', 'o1n', 'pg', 'VDD'), m(P, 'PR1', f(780, k), 'o1n', 'CLK', 'VDD', 'VDD'), m(P, 'PR2', f(780, k), 'o1p', 'CLK', 'VDD', 'VDD'),
         m(P, 'PG', f(520, k), 'pg', 'FB', 'VDD', 'VDD'),
         m(P, 'PI1', f(100, s), 'OUTP', 'o1n', 'ps', 'VDD'), m(P, 'PI2', f(100, s), 'OUTN', 'o1p', 'ps', 'VDD'),
         # CHANGE 2 (ours): stage-2 input PMOS supplied through PS, cut by the ready. Without it both o1 nodes fall to 0 after the decision, both PI conduct,
         # and the losing output rests at 0.15-0.28 V against NX: the CDAC driver and the logic it feeds then sit half on for the rest of the conversion.
         m(P, 'PS', f(200, s), 'ps', 'FB', 'VDD', 'VDD'), m(P, 'PX1', f(80, s), 'OUTP', 'OUTN', 't2', 'VDD'), m(P, 'PX2', f(80, s), 'OUTN', 'OUTP', 't2', 'VDD'),
         m(P, 'PT2', f(200, s), 't2', 'clkb', 'VDD', 'VDD'), m(P, 'PCB', 24, 'clkb', 'CLK', 'VDD', 'VDD'), m(N, 'NCB', 16, 'clkb', 'CLK', 'VSS', 'VSS'),
         m(N, 'NX1', f(100, s), 'OUTP', 'OUTN', 'VSS', 'VSS'), m(N, 'NX2', f(100, s), 'OUTN', 'OUTP', 'VSS', 'VSS'), m(N, 'NR1', f(60, s), 'OUTP', 'o1n', 'VSS', 'VSS'), m(N, 'NR2', f(60, s), 'OUTN', 'o1p', 'VSS', 'VSS'),
         m(P, 'PO1', g, 'opb', 'OUTP', 'VDD', 'VDD'), m(N, 'NO1', g, 'opb', 'OUTP', 'VSS', 'VSS'), m(P, 'PO2', g, 'onb', 'OUTN', 'VDD', 'VDD'), m(N, 'NO2', g, 'onb', 'OUTN', 'VSS', 'VSS'),
         m(P, 'PO3', h, 'FB', 'opb', 'VDD', 'VDD'), m(P, 'PO4', h, 'FB', 'onb', 'VDD', 'VDD'), m(N, 'NO3', 2*h, 'FB', 'opb', 'x', 'VSS'), m(N, 'NO4', 2*h, 'x', 'onb', 'VSS', 'VSS')]
    if cint: d += [c('CI1', f'{cint*1e15:.4g}f', 'o1p', 'VSS'), c('CI2', f'{cint*1e15:.4g}f', 'o1n', 'VSS')]
    if dual: d += [m(N, 'N1R', f(650, k), 'o1n', 'REFP', 'tail', 'VSS'), m(N, 'N2R', f(650, k), 'o1p', 'REFN', 'tail', 'VSS')]
    pins = [('CLK', 'in'), ('INP', 'in'), ('INN', 'in')] + ([('REFP', 'in'), ('REFN', 'in')] if dual else []) + [('OUTP', 'out'), ('OUTN', 'out'), ('FB', 'out'), ('VDD', 'inout'), ('VSS', 'inout')]
    CLKLOAD[name] = sum(par['nfin'] for sym, n, par, con in d if con.get('g') == 'CLK')
    shcomp(name, f'DTFB comparator for the SAR: stage 1 N_in {nin}, C_int {cint*1e15:.3g} fF, latch {nlatch}' + (', dual input pair' if dual else ''), pins, d)
    return d


CLKLOAD = {}   # comparator -> gate fins on its CLK


def gates():
    """logic (Nslvt/Pslvt, 2 fins per device) and CDAC drivers (Nlvt/Plvt, f fins each)"""
    io = [('VDD', 'inout'), ('VSS', 'inout')]
    inv_cell(2)
    shcomp('sar_nand2', 'NAND2 slvt', [('A', 'in'), ('B', 'in'), ('Y', 'out')] + io, [m(P, 'PA', 2, 'Y', 'A', 'VDD', 'VDD'), m(P, 'PB', 2, 'Y', 'B', 'VDD', 'VDD'), m(N, 'NA', 2, 'Y', 'A', 'x', 'VSS'), m(N, 'NB', 2, 'x', 'B', 'VSS', 'VSS')], 'digital')
    shcomp('sar_nor2', 'NOR2 slvt', [('A', 'in'), ('B', 'in'), ('Y', 'out')] + io, [m(P, 'PA', 2, 'x', 'A', 'VDD', 'VDD'), m(P, 'PB', 2, 'Y', 'B', 'x', 'VDD'), m(N, 'NA', 2, 'Y', 'A', 'VSS', 'VSS'), m(N, 'NB', 2, 'Y', 'B', 'VSS', 'VSS')], 'digital')
    shcomp('sar_nand3', 'NAND3 slvt', [('A', 'in'), ('B', 'in'), ('C', 'in'), ('Y', 'out')] + io, [m(P, 'PA', 2, 'Y', 'A', 'VDD', 'VDD'), m(P, 'PB', 2, 'Y', 'B', 'VDD', 'VDD'), m(P, 'PC', 2, 'Y', 'C', 'VDD', 'VDD'),
                                                                                       m(N, 'NA', 2, 'Y', 'A', 'n1', 'VSS'), m(N, 'NB', 2, 'n1', 'B', 'n2', 'VSS'), m(N, 'NC', 2, 'n2', 'C', 'VSS', 'VSS')], 'digital')
    for f in sorted(set(DRV.values())):
        shcomp(f'sar_drv{f}', f'CDAC bottom-plate driver, Nlvt/Plvt {f} fins', [('A', 'in'), ('Y', 'out')] + io, [m(PL, 'P', f, 'Y', 'A', 'VDD', 'VDD'), m(NL, 'N', f, 'Y', 'A', 'VSS', 'VSS')], 'digital')


def inv_cell(f):
    """inverter, f fins N and P, slvt"""
    if f'sar_inv{f}' not in INVS: INVS.add(f'sar_inv{f}'); shcomp(f'sar_inv{f}', f'inverter {f}/{f} slvt', [('A', 'in'), ('Y', 'out'), ('VDD', 'inout'), ('VSS', 'inout')], [m(P, 'P', f, 'Y', 'A', 'VDD', 'VDD'), m(N, 'N', f, 'Y', 'A', 'VSS', 'VSS')], 'digital')
    return f'inv{f}'


INVS = set()
FO = 4                                                 # clock buffer taper
DRV = {120: 32, 32: 9, 9: 3, 8: 4, 4: 2, 2: 2, 1: 2}   # driver fins per cap (units): R_on C about equal across bits, the fine bits a little stronger
ADDDLY = 0                                             # extra inverter pairs (x2 inverters) between a coarse stage's ready and the next clock (CDAC settling)


def channel():
    """one SAR channel on the hold nodes HP/HN (C_h of the hold block not included: the bench adds the rest of C_h)"""
    sc = lambda name, nets: ('./sar_'+name, f'X{len(d)}', {}, {**nets, 'VDD': 'VDD', 'VSS': 'VSS'})
    inv = lambda a, y, f=2: sc(inv_cell(f), {'A': a, 'Y': y})
    d = []
    # comparators
    d.append(('./sar_c1', 'XC1', {}, {'CLK': 'ck1', 'INP': 'HP', 'INN': 'HN', 'OUTP': 'c1p', 'OUTN': 'c1n', 'FB': 'f1', 'VDD': 'VDD', 'VSS': 'VSS'}))
    for st, (hi, mi, lo) in (('2', ('R2H', 'R2M', 'R2L')), ('3', ('R3H', 'R3M', 'R3L'))):
        for t, (rp, rn) in zip('abc', ((lo, hi), (mi, mi), (hi, lo))):   # a: threshold +, b: 0, c: -  (decision INP - INN > -(REFP - REFN))
            d.append((f'./sar_c{st}', f'XC{st}{t}', {}, {'CLK': f'clk{st}', 'INP': 'HP', 'INN': 'HN', 'REFP': rp, 'REFN': rn, 'OUTP': f'c{st}{t}p', 'OUTN': f'c{st}{t}n', 'FB': f'f{st}{t}', 'VDD': 'VDD', 'VSS': 'VSS'}))
    d += [('./sar_fine', 'XFA', {}, {'CLK': 'cka', 'INP': 'HP', 'INN': 'HN', 'OUTP': 'ap', 'OUTN': 'an', 'FB': 'fa', 'VDD': 'VDD', 'VSS': 'VSS'}),
          ('./sar_fine', 'XFB', {}, {'CLK': 'ckb', 'INP': 'HP', 'INN': 'HN', 'OUTP': 'bp', 'OUTN': 'bn', 'FB': 'fbb', 'VDD': 'VDD', 'VSS': 'VSS'})]

    def buf(a, y, load, invert, extra=0):
        """clock buffer: tapered inverters (fan-out FO) from a 2-fin gate to `load` gate fins, plus `extra` inverter pairs of delay"""
        sz, f = [], load/(2*FO)
        while f > 3: sz.insert(0, round(f)); f /= FO
        sz = [2]*(2*extra + (len(sz) % 2 != invert)) + sz
        for i, z in enumerate(sz): d.append(inv(a, y if i == len(sz)-1 else f'{y}_{i}', z)); a = f'{y}_{i}'
    # async ready chain of the coarse stages: C1 ready -> clk2; all three C2 ready -> clk3; all three C3 ready -> fine
    buf('CONV', 'ck1', CLKLOAD['sar_c1'], False)
    buf('f1', 'clk2', 3*CLKLOAD['sar_c2'], False, ADDDLY)
    d += [sc('nand3', {'A': 'f2a', 'B': 'f2b', 'C': 'f2c', 'Y': 'nr2'})]; buf('nr2', 'clk3', 3*CLKLOAD['sar_c3'], True, ADDDLY)
    d += [sc('nand3', {'A': 'f3a', 'B': 'f3b', 'C': 'f3c', 'Y': 'nr3'})]
    # fine sequencing: T_k = (bit k-1 done) and not (bit k done); clkA = T4 + T6, clkB = T5 + T7; bit k latches its comparator's output while T_k
    prev = 'nr3'
    for k in (4, 5, 6, 7):
        x = 'a' if k in (4, 6) else 'b'
        d += [sc('nor2', {'A': prev, 'B': f'd{k}', 'Y': f't{k}'}),
              sc('nand2', {'A': f'{x}p', 'B': f't{k}', 'Y': f'sp{k}'}), sc('nand2', {'A': f'{x}n', 'B': f't{k}', 'Y': f'sn{k}'}),
              sc('nand2', {'A': f'sp{k}', 'B': f'qpb{k}', 'Y': f'qp{k}'}), sc('nand2', {'A': 'CONV', 'B': f'qp{k}', 'Y': f'qpb{k}'}),
              sc('nand2', {'A': f'sn{k}', 'B': f'qnb{k}', 'Y': f'qn{k}'}), sc('nand2', {'A': 'CONV', 'B': f'qn{k}', 'Y': f'qnb{k}'}),
              sc('nand2', {'A': f'qpb{k}', 'B': f'qnb{k}', 'Y': f'd{k}'}), inv(f'd{k}', f'nd{k}')]
        prev = f'nd{k}'
    d += [sc('nor2', {'A': 't4', 'B': 't6', 'Y': 'ncka'}), sc('nor2', {'A': 't5', 'B': 't7', 'Y': 'nckb'})]
    buf('ncka', 'cka', CLKLOAD['sar_fine'], True); buf('nckb', 'ckb', CLKLOAD['sar_fine'], True)
    # CDAC: per side, bottom plate at VDD until the side's decision drops it
    caps = [('c1', 120)] + [(f'c2{t}', 32) for t in 'abc'] + [(f'c3{t}', 9) for t in 'abc'] + [(f'q{k}', u) for k, u in ((4, 8), (5, 4), (6, 2), (7, 1))]
    for src, u in caps:
        for sd, hn in (('p', 'HP'), ('n', 'HN')):
            d += [sc(f'drv{DRV[u]}', {'A': f'{src}{sd}', 'Y': f'bp_{src}{sd}'}), c(f'CD_{src}{sd}', f'{u*CU*1e15:.5g}f', hn, f'bp_{src}{sd}')]
    pins = [('CONV', 'in'), ('R2H', 'in'), ('R2M', 'in'), ('R2L', 'in'), ('R3H', 'in'), ('R3M', 'in'), ('R3L', 'in'), ('HP', 'inout'), ('HN', 'inout'), ('VDD', 'inout'), ('VSS', 'inout')]
    d = [(s, f'XG{i}' if n[1:].isdigit() else n, par, con) for i, (s, n, par, con) in enumerate(d)]
    shcomp('sar_ch', '7-cycle partial loop-unrolled async SAR channel (Free tile): comparators, CDAC (10 % of C_h), ready logic', pins, d)
    return d


def build():
    cmp('sar_fine', 650*D.KCMP, D.CINT)
    for k, (n, ci, nl, du) in COARSE.items(): cmp('sar_'+k, n*D.K, ci*D.K, nl, du)
    gates()
    return channel()


# ---------------------------------------------------------------- benches
OPT = '.options reltol=1e-6 vntol=1e-9 abstol=1e-15 method=gear maxord=2'


def cin_side():
    """comparator input gate fins per hold node: 2 fine + C1 + 3 C2 + 3 C3 (signal pair only)"""
    return 2*650*D.KCMP + sum((3 if du else 1)*n*D.K for n, ci, nl, du in COARSE.values())


CHREM = D.CH - FCDAC*D.CH - CGFIN*cin_side()   # rest of C_h as an ideal linear cap (hold block's MOS + MOM), so the node totals C_h


def conv_bench(corner, levels, tag='', chrem=None):
    lib, Tc, vdd, vcm = D.CORNERS[corner]; lsb = vdd*LSB_PER_VDD; n = len(levels); chrem = CHREM if chrem is None else chrem
    pw = ' '.join(f'{k*T+2e-12:.4g} {x*lsb:.6g} {(k+1)*T-1e-12:.4g} {x*lsb:.6g}' for k, x in enumerate(levels))
    d = [v('VDD', vdd, 'vdd'), v('VSMP', f'pulse(0 {vdd} 10p 5p 5p 140p {T:.4g})', 'smp'), v('VCONV', f'pulse(0 {vdd} 170p 5p 5p {T-190e-12:.4g} {T:.4g})', 'conv'),
         v('VIN', f'pwl({pw})', 'vd'),
         ('core:bsource', 'BSP', {'src': 'I', 'func': f'0.5*(v(hp)-{vcm}-v(vd)/2)*v(smp)/{vdd}'}, {'p': 'hp', 'n': '0'}),       # ideal sampler (the hold block's switch is not in this bench)
         ('core:bsource', 'BSN', {'src': 'I', 'func': f'0.5*(v(hn)-{vcm}+v(vd)/2)*v(smp)/{vdd}'}, {'p': 'hn', 'n': '0'}),
         c('CHP', f'{chrem*1e15:.5g}f', 'hp', '0'), c('CHN', f'{chrem*1e15:.5g}f', 'hn', '0'),
         # REF-DAC of the 2b stages [assumed ideal]: threshold offsets around the hold nodes' own common mode (the comparators' common-mode kick moves it by ~100 mV,
         # far more than the CDAC's 35 mV, so fixed references would turn into threshold gain errors near the redundancy)
         *[b(f'BR{st}{x}', f'(v(hp)+v(hn))/2{off:+.6g}', f'r{st}{x.lower()}') for st, o in (('2', 16*lsb), ('3', 4.5*lsb)) for x, off in (('H', o), ('M', 0), ('L', -o))],
         ('./sar_ch', 'X1', {}, {'CONV': 'conv', 'R2H': 'r2h', 'R2M': 'r2m', 'R2L': 'r2l', 'R3H': 'r3h', 'R3M': 'r3m', 'R3L': 'r3l', 'HP': 'hp', 'HN': 'hn', 'VDD': 'vdd', 'VSS': '0'}),
         # energy accumulator: v(eacc) in fJ = integral of the power from VDD (the ideal references are not counted) (1 fF integrating cap)
         ('core:bsource', 'BE', {'src': 'I', 'func': f'-(i(vdd)*{vdd})'}, {'p': '0', 'n': 'eacc'}),
         c('CE', '1f', 'eacc', '0'), ('core:res', 'RE', {'value': '1e15'}, {'p': 'eacc', 'n': '0'}),
         m(N, 'MOSDI', 1, '0', '0', '0', '0')]
    o, h = {}, vdd/2
    S = lambda net, t: f'sign(at(v(x1.{net}), {t:.5g}) - {h})'
    cr = lambda net, n, e=1: f'cross(v({"" if net == "conv" else "x1."}{net}), {h}, {e}, {n})'
    for k, x in enumerate(levels):
        te = (k+1)*T - 15e-12; t0 = k*T
        code = '+'.join(f'{w}*{S(net, te)}' for w, net in zip(W, ['c1p', 'c2ap', 'c2bp', 'c2cp', 'c3ap', 'c3bp', 'c3cp', 'qp4', 'qp5', 'qp6', 'qp7']))
        o[f'code{k}'] = (code, ''); o[f'err{k}'] = (f'{x} - ({code})', '')
        o[f'res{k}'] = (f'at(v(hp)-v(hn), {te:.5g})/{lsb:.6g} - ({x} - ({code}))', '')          # end residue minus the ideal one (CDAC gain, kickback, settling), LSB
        o[f'tconv{k}'] = (f'{cr("d7", k+1)} - {cr("conv", k+1)}', 's')
        o[f'E{k}'] = (f'(at(v(eacc), {(k+1)*T:.5g}) - at(v(eacc), {t0+1e-12:.5g}))*1e-15', 'J')
        o[f'b1_{k}'] = (f'{cr("ck1", k+1)} - {cr("conv", k+1)}', 's'); o[f't1_{k}'] = (f'{cr("f1", k+1)} - {cr("ck1", k+1)}', 's')
        o[f'h1_{k}'] = (f'{cr("clk2", k+1)} - {cr("f1", k+1)}', 's')
        o[f't2_{k}'] = (f'{cr("nr2", k+1, -1)} - {cr("clk2", k+1)}', 's'); o[f'h2_{k}'] = (f'{cr("clk3", k+1)} - {cr("nr2", k+1, -1)}', 's')
        o[f't3_{k}'] = (f'{cr("nr3", k+1, -1)} - {cr("clk3", k+1)}', 's'); o[f'h3_{k}'] = (f'{cr("cka", 2*k+1)} - {cr("nr3", k+1, -1)}', 's')
        for j, (ck, fb, n) in enumerate((('cka', 'fa', 2*k+1), ('ckb', 'fbb', 2*k+1), ('cka', 'fa', 2*k+2), ('ckb', 'fbb', 2*k+2))):
            o[f't{4+j}_{k}'] = (f'{cr(fb, n)} - {cr(ck, n)}', 's')                                     # fine decision: clock -> ready
            o[f'rst{4+j}_{k}'] = (f'{cr(fb, n, -1)} - {cr(ck, n, -1)}', 's')                           # fine reset: clock fall -> ready fall
            if j < 3: o[f'h{5+j}_{k}'] = (f'{cr(("ckb", "cka", "ckb")[j], (2*k+1, 2*k+2, 2*k+2)[j])} - {cr(fb, n)}', 's')   # fine handoff: ready -> next comparator's clock
    save = ' '.join(['v(hp)', 'v(hn)', 'v(conv)', 'v(eacc)', 'v(vd)'] + [f'v(x1.{q})' for q in 'ck1 f1 clk2 nr2 clk3 nr3 cka ckb fa fbb d7 c1p c2ap c2bp c2cp c3ap c3bp c3cp qp4 qp5 qp6 qp7'.split()])
    shbench(f'sar_conv_{corner}{tag}', f'SAR channel at {corner}: {n} conversions of {levels} LSB (LSB = {lsb*1e6:.1f} uV), codes, time, energy', d, {corner: (lib, Tc)}, o,
            [f'.temp {Tc}', OPT, f'.ic v(hp)={vcm} v(hn)={vcm} v(eacc)=0'] + ([f'.save {save}'] if tag != '_smoke' else []) + [f'.tran 0.5p {n*T:.4g}'], corner_default=corner)


def cmp_bench(corner, cell, vdiff=80e-6, sgn=1):
    """one comparator alone on C_h per side: decision and reset time, energy per decision (VDD + clock source), kickback on C_h, stage-1 integration time"""
    lib, Tc, vdd, vcm = D.CORNERS[corner]; vd = sgn*vdiff; dual = cell in ('sar_c2', 'sar_c3')
    con = {'CLK': 'clk', 'INP': 'inp', 'INN': 'inn', 'OUTP': 'outp', 'OUTN': 'outn', 'FB': 'fb', 'VDD': 'vdd', 'VSS': '0', **({'REFP': 'ref', 'REFN': 'ref'} if dual else {})}
    d = [v('VDD', vdd, 'vdd'), v('VCK', f'pulse(0 {vdd} 50p 5p 5p 150p 400p)', 'clk'), c('CHP', f'{D.CH*1e15:.4g}f', 'inp', '0'), c('CHN', f'{D.CH*1e15:.4g}f', 'inn', '0'),
         ('./'+cell, 'X1', {}, con), b('BK', 'v(inp)-v(inn)', 'kd'), b('BC', '(v(x1.o1p)+v(x1.o1n))/2', 'o1cm'), b('BD', 'v(outp)-v(outn)', 'od'), m(N, 'MOSDI', 1, '0', '0', '0', '0')] + ([v('VREF', vcm, 'ref')] if dual else [])
    o = {'t_dec': ('cross(v(fb), %g, 1, 1) - 52.5p' % (vdd/2), 's'), 't_int': ('cross(v(o1cm), %g, -1, 1) - 52.5p' % (0.62*vdd), 's'),
         't_rst_out': ('cross(v(fb), %g, -1, 1) - 202.5p' % (vdd/2), 's'), 't_rst_o1': ('cross(v(o1cm), %g, 1, 1) - 202.5p' % (0.9*vdd), 's'),
         'decision': ('sign(at(v(od), 190p))', ''), 'loser_level': ('at(min(v(outp), v(outn)), 190p)', 'V'),
         'kick_at_dec': (f'at(v(kd), cross(v(fb), {vdd/2}, 1, 1)) - {vd}', 'V'), 'kick_max': (f'ymax(abs(v(kd) - {vd}))', 'V'), 'kick_left': (f'at(v(kd), 440p) - {vd}', 'V'),
         'E_vdd': (f'-at(integ(i(vdd)), 449p)*{vdd}', 'J'), 'E_clk': ('-at(integ(i(vck)*v(clk)), 449p)', 'J')}
    shbench(f'sar_cmp_{cell[4:]}_{corner}' + ('_neg' if sgn < 0 else ''), f'{cell} alone at {corner}: {vd*1e6:g} uV on C_h, one decision and reset', d, {corner: (lib, Tc)}, o,
            [f'.temp {Tc}', OPT, f'.ic v(inp)={vcm+vd/2} v(inn)={vcm-vd/2} v(outp)=0 v(outn)=0 v(fb)=0 v(x1.o1p)={vdd} v(x1.o1n)={vdd}', '.tran 0.2p 450p'], corner_default=corner)


def noise_bench(corner, vo1=0.81):
    """stage 1 of the fine comparator held at its integration operating point (tail on, o1 nodes at vo1*VDD by ideal sources, PG on, reset off);
    noiseless CCVS read the differential output current: gain = gm of one input device, inoise = input-referred density"""
    lib, Tc, vdd, vcm = D.CORNERS[corner]; k = D.KCMP; f = lambda x: round(x*k)
    d = [v('VDD', vdd, 'vdd'), v('VIN', 'dc 0 ac 1', 'vd'), b('BP', f'{vcm}+v(vd)/2', 'inp'), b('BN', f'{vcm}-v(vd)/2', 'inn'),
         m(N, 'N1', f(650), 'o1n', 'inp', 'tail', '0'), m(N, 'N2', f(650), 'o1p', 'inn', 'tail', '0'), m(N, 'NT', f(1625), 'tail', 'vdd', '0', '0'),
         m(P, 'PL1', f(260), 'o1n', 'o1p', 'pg', 'vdd'), m(P, 'PL2', f(260), 'o1p', 'o1n', 'pg', 'vdd'), m(P, 'PR1', f(780), 'o1n', 'vdd', 'vdd', 'vdd'), m(P, 'PR2', f(780), 'o1p', 'vdd', 'vdd', 'vdd'),
         m(P, 'PG', f(520), 'pg', '0', 'vdd', 'vdd'), v('VO1P', vo1*vdd, 'o1p'), v('VO1N', vo1*vdd, 'o1n'),
         ('core:ccvs', 'HOP', {'vnam': 'VO1P', 'value': '1'}, {'p': 'np', 'n': 'nn'}), ('core:ccvs', 'HON', {'vnam': 'VO1N', 'value': '-1'}, {'p': 'nn', 'n': '0'})]   # v(np) = i(VO1P) - i(VO1N)
    # the runner keeps the integrated-noise plot only: integrate over 1..2 GHz, where the density is white (checked 10 MHz..100 GHz: flat within 1 % above 100 MHz)
    o = {'S_in': ('ymax(v(inoise_total))^2/1e9', 'V^2/Hz'), 'gm1': ('ymax(v(onoise_total))/ymax(v(inoise_total))', 'S'),
         'gamma_eff': (f'ymax(v(inoise_total))^2/1e9*ymax(v(onoise_total))/ymax(v(inoise_total))/(8*1.380649e-23*{Tc+273.15})', '')}
    shbench(f'sar_noise_{corner}', f'fine comparator stage 1 at its integration point (o1 = {vo1} VDD) at {corner}: input-referred noise density and gm', d, {corner: (lib, Tc)}, o,
            [f'.temp {Tc}', '.noise np VIN lin 5 1e9 2e9'], corner_default=corner)


LEVELS = [0.3, -0.3, 2.6, -1.7, 9.2, -8.8, 31.8, -32.3, 32.4, -31.6, 60.2, -59.7, 91.6, -100.4, 127.4, -127.6]   # both signs, near C1/C2/C3 thresholds, full scale

if __name__ == '__main__':
    if 'check' in sys.argv: check()
    build()
    area()
    for k in D.CORNERS: conv_bench(k, LEVELS[:8], '_a'); conv_bench(k, LEVELS[8:], '_b')
    conv_bench('tt27', [31.8, -60.2], tag='_smoke')
    for k in D.CORNERS:
        noise_bench(k)
        for cell in ('sar_fine', 'sar_c1', 'sar_c2', 'sar_c3'): cmp_bench(k, cell); cmp_bench(k, cell, sgn=-1)
    print(f'LSB = {LSB_PER_VDD*1e6:.1f} uV/V x VDD ({LSB_PER_VDD*0.7*1e6:.1f} uV at TT), CU = {CU*1e18:.1f} aF, CHREM = {CHREM*1e15:.1f} fF, comparator input fins/side {cin_side():.0f}')
