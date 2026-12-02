"""The Free tile of the external proposal (docs: aimc/docs, 'ASAP7 Analog IMC Tile Design'), block by block, as Schemify cells, plus the benches that test its claims.
Sizes are the proposal's own (its tables and decks). Run: python3 cells.py, then schemify run <bench>.shbench."""
import math
from gen import shcomp, shbench
import design as D

N, P = 'asap7:nmos_slvt', 'asap7:pmos_slvt'
NL, PL = 'asap7:nmos_lvt', 'asap7:pmos_lvt'
def m(sym, name, fins, d, g, s, b): return (sym, name, {'nfin': fins}, {'d': d, 'g': g, 's': s, 'b': b})
def c(name, val, p, n): return ('core:cap', name, {'value': val}, {'p': p, 'n': n})
def v(name, val, p, n='0'): return ('core:vsource', name, {'value': val}, {'p': p, 'n': n})
def b(name, func, p, n='0'): return ('core:bsource', name, {'src': 'V', 'func': func}, {'p': p, 'n': n})

# Corners of the proposal: (model section, temperature, VDD, line common mode)
CORNERS = D.CORNERS


def dtfb(name, k=1.0, cint='210f'):
    """Double-tail feed-backward comparator (Bheemisetti et al., JSSC 2025, Fig. 6(a), as the proposal sizes it): fine comparator, Free tile. k scales stage 1."""
    f = lambda x: max(1, round(x*k))
    devs = [m(N, 'N1', f(650), 'o1n', 'INP', 'tail', 'VSS'), m(N, 'N2', f(650), 'o1p', 'INN', 'tail', 'VSS'), m(N, 'NT', f(1625), 'tail', 'CLK', 'VSS', 'VSS'),
            m(P, 'PL1', f(260), 'o1n', 'o1p', 'pg', 'VDD'), m(P, 'PL2', f(260), 'o1p', 'o1n', 'pg', 'VDD'), m(P, 'PR1', f(780), 'o1n', 'CLK', 'VDD', 'VDD'), m(P, 'PR2', f(780), 'o1p', 'CLK', 'VDD', 'VDD'),
            m(P, 'PG', f(520), 'pg', 'fb', 'VDD', 'VDD'), c('CI1', cint, 'o1p', 'VSS'), c('CI2', cint, 'o1n', 'VSS'),
            m(P, 'PI1', 100, 'OUTP', 'o1n', 'VDD', 'VDD'), m(P, 'PI2', 100, 'OUTN', 'o1p', 'VDD', 'VDD'), m(P, 'PX1', 80, 'OUTP', 'OUTN', 't2', 'VDD'), m(P, 'PX2', 80, 'OUTN', 'OUTP', 't2', 'VDD'),
            # CHANGE to the proposal: stage-2 clocked tail (as in Schinkel's double tail). Without it the cross PMOS fight the reset NMOS in reset and the latch decides before the clock.
            m(P, 'PT2', 200, 't2', 'clkb', 'VDD', 'VDD'), m(P, 'PCB', 24, 'clkb', 'CLK', 'VDD', 'VDD'), m(N, 'NCB', 16, 'clkb', 'CLK', 'VSS', 'VSS'),
            m(N, 'NX1', 100, 'OUTP', 'OUTN', 'VSS', 'VSS'), m(N, 'NX2', 100, 'OUTN', 'OUTP', 'VSS', 'VSS'), m(N, 'NR1', 60, 'OUTP', 'o1n', 'VSS', 'VSS'), m(N, 'NR2', 60, 'OUTN', 'o1p', 'VSS', 'VSS'),
            # fb = OR(outp, outn): NOR2 + inverter (the proposal's deck used an ideal source here)
            m(P, 'PO1', 4, 'x', 'OUTP', 'VDD', 'VDD'), m(P, 'PO2', 4, 'nor', 'OUTN', 'x', 'VDD'), m(N, 'NO1', 2, 'nor', 'OUTP', 'VSS', 'VSS'), m(N, 'NO2', 2, 'nor', 'OUTN', 'VSS', 'VSS'),
            m(P, 'PO3', 6, 'fb', 'nor', 'VDD', 'VDD'), m(N, 'NO3', 4, 'fb', 'nor', 'VSS', 'VSS')]
    shcomp(name, 'double-tail feed-backward comparator, fine (proposal Block 4), stage-1 scale %g' % k, [('CLK', 'in'), ('INP', 'in'), ('INN', 'in'), ('OUTP', 'out'), ('OUTN', 'out'), ('VDD', 'inout'), ('VSS', 'inout')], devs)


def cmp_bench(corner, vdiff_uV=80, cell='dtfb_fine', ch='280f', sgn=1, tag=''):
    lib, T, vdd, vcm = CORNERS[corner]
    d = [v('VDD', vdd, 'vdd'), v('VCK', f'pulse(0 {vdd} 50p 5p 5p 150p 300p)', 'clk'),
         c('CHP', ch, 'inp', '0'), c('CHN', ch, 'inn', '0'),
         ('./'+cell, 'X1', {}, {'CLK': 'clk', 'INP': 'inp', 'INN': 'inn', 'OUTP': 'outp', 'OUTN': 'outn', 'VDD': 'vdd', 'VSS': '0'}),
         b('BD', 'abs(v(outp)-v(outn))', 'dd'), b('BK', 'v(inp)-v(inn)', 'kd'),
         m(N, 'MOSDI', 1, '0', '0', '0', '0')]
    vd = vdiff_uV*1e-6
    shbench(f'cmp_{corner}{tag}', f'fine DTFB comparator at {corner}: decision time at {vdiff_uV} uV on {ch} hold caps, and kickback (proposal Test 1B)', d,
            {corner: (lib, T)}, {'t_dec': (f'cross(v(dd), {vdd/2}) - 52.5p', 's'), 'kick_max': (f'ymax(abs(v(kd) - {vd}))', 'V'), 'out_diff_end': ('at(v(dd), 190p)', 'V'), 'outp_minus_outn': ('at(v(outp)-v(outn), 190p)', 'V'), 'kick_left_next': (f'at(v(kd), 349p) - {sgn*vd}', 'V'), 'kick_at_decision': (f'at(v(kd), 52.5p + cross(v(dd), {vdd/2}) - 52.5p) - {sgn*vd}', 'V')},
            [f'.temp {T}', '.options reltol=1e-6 vntol=1e-9 abstol=1e-15 method=gear maxord=2', f'.ic v(inp)={vcm+sgn*vd/2} v(inn)={vcm-sgn*vd/2} v(x1.o1n)={vdd} v(x1.o1p)={vdd} v(outp)=0 v(outn)=0 v(x1.fb)=0 v(x1.nor)={vdd} v(x1.pg)={vdd} v(x1.clkb)={vdd} v(x1.t2)=0', '.tran 0.2p 360p uic'], corner_default=corner)


if __name__ == '__main__':
    dtfb('dtfb_fine')
    for k in CORNERS: cmp_bench(k); cmp_bench(k, sgn=-1, tag='_neg'); cmp_bench(k, vdiff_uV=20, tag='_20u'); cmp_bench(k, vdiff_uV=2, tag='_2u')
    print('written')


def free_cell(name='free_cell', cmin=77.42e-18, ksw=1.0):
    """The proposal's Free bitcell exactly as written: 15 MOM sub-caps C_ij = 2^(i+j) Cmin (i: x bit 0..4, j: weight bit 0..2), top plates on LINE.
    Each bottom plate goes to A_i (TG, on when w_j and s_w = 0), to B_i (TG, w_j and s_w = 1) or to VSS (NMOS, w_j = 0). Weight decode is static: pins CA_j/CAB_j, CB_j/CBB_j, CZ_j."""
    d = []
    for i in range(5):
        for j in range(3):
            k = 2**(i+j); fn = max(1, round(40*ksw*k/64)); fz = max(1, round(20*ksw*k/64)); bp = f'bp{i}{j}'
            d += [('core:cap', f'C{i}{j}', {'value': f'{k*cmin*1e18:.2f}a'}, {'p': 'LINE', 'n': bp}),
                  m(NL, f'NA{i}{j}', fn, bp, f'CA{j}', f'A{i}', 'VSS'), m(PL, f'PA{i}{j}', fn, bp, f'CAB{j}', f'A{i}', 'VDD'),
                  m(NL, f'NB{i}{j}', fn, bp, f'CB{j}', f'B{i}', 'VSS'), m(PL, f'PB{i}{j}', fn, bp, f'CBB{j}', f'B{i}', 'VDD'),
                  m(NL, f'NZ{i}{j}', fz, bp, f'CZ{j}', 'VSS', 'VSS')]
    pins = [(f'A{i}', 'in') for i in range(5)] + [(f'B{i}', 'in') for i in range(5)] + [(f'{p}{j}', 'in') for p in ('CA', 'CAB', 'CB', 'CBB', 'CZ') for j in range(3)] + [('LINE', 'inout'), ('VDD', 'inout'), ('VSS', 'inout')]
    shcomp(name, 'Free tile bitcell as the proposal describes it: 15 binary MOM sub-caps, 3-way bottom-plate switches', pins, d)


def wctl(w):
    """static decode nets of one weight -7..7 for free_cell"""
    s, a = int(w < 0), abs(w); o = {}
    for j in range(3):
        on = (a >> j) & 1
        o[f'CA{j}'] = 'vdd' if on and not s else '0'; o[f'CAB{j}'] = '0' if on and not s else 'vdd'
        o[f'CB{j}'] = 'vdd' if on and s else '0'; o[f'CBB{j}'] = '0' if on and s else 'vdd'; o[f'CZ{j}'] = '0' if on else 'vdd'
    return o


def sign_bench(tag, cells, corner='tt27', mid=False):
    """cells: [(x, w)] on ONE line. Row wires as the proposal drives them: reset all 0; evaluate: bit x_i of |x| drives A_i (x >= 0) or B_i (x < 0) to VDD.
    The line is reset to V_cm, then floats. Reports the line step and the ideal signed sum in the proposal's unit."""
    lib, T, vdd, vcm = CORNERS[corner]; d = [v('VDD', vdd, 'vdd'), v('VCM', vcm, 'vcm'), v('VEV', f'pulse(0 {vdd} 100p 10p 10p 1n 2n)', 'ev'), v('VRS', f'pulse({vdd} 0 80p 5p 5p 1n 2n)', 'rst'),
                                          m(NL, 'MRST', 40, 'line', 'rst', 'vcm', '0'), c('CPAR', '46.7f', 'line', '0'), m(N, 'MOSDI', 1, '0', '0', '0', '0'),
          v('VMID', vdd/2, 'mid'), v('VUP', f'pulse({vdd/2} {vdd} 100p 10p 10p 1n 2n)', 'up'), v('VDN', f'pulse({vdd/2} 0 100p 10p 10p 1n 2n)', 'dn')]
    for r, (x, w) in enumerate(cells):
        con = {**wctl(w), 'LINE': 'line', 'VDD': 'vdd', 'VSS': '0'}
        for i in range(5):
            bit = (abs(x) >> i) & 1
            if not mid: con[f'A{i}'] = 'ev' if bit and x >= 0 else '0'; con[f'B{i}'] = 'ev' if bit and x < 0 else '0'
            else: con[f'A{i}'] = ('up' if x >= 0 else 'dn') if bit else 'mid'; con[f'B{i}'] = ('dn' if x >= 0 else 'up') if bit else 'mid'
        d.append(('./free_cell', f'X{r}', {}, con))
    ideal = sum(x*w for x, w in cells); pos = sum(x*w for x, w in cells if x*w > 0)
    shbench(f'sign_{tag}' + ('_mid' if mid else ''), f'Free bitcell: line step for cells (x, w) = {cells}; ideal signed sum {ideal}, sum of positive products only {pos}', d, {corner: (lib, T)},
            {'dv_line': ('at(v(line), 900p) - at(v(line), 95p)', 'V'), 'dv_per_product_unit': (f'(at(v(line), 900p) - at(v(line), 95p)) / {ideal if ideal else 1}', 'V')},
            [f'.temp {T}', '.options reltol=1e-5', '.tran 1p 1n'], corner_default=corner)
    return ideal, pos


if __name__ == '__main__':
    free_cell()
    for tag, cl in (('pos_only', [(5, 3), (5, 3)]), ('cancel', [(5, 3), (-5, 3)]), ('neg_only', [(-5, 3), (-5, 3)]), ('neg_w', [(5, -3), (5, -3)]), ('mixed', [(31, 7), (-17, 5), (9, -6), (-3, -2)])):
        print(tag, sign_bench(tag, cl), sign_bench(tag, cl, mid=True))
