"""Draws every figure of docs/architecture as plain SVG (standard library only). Run: python3 make_figures.py. Numbers are the ones cited in the .md files."""
import os
from html import escape
H = os.path.dirname(os.path.abspath(__file__))
INK, MUT, LINE, BG = '#191919', '#666666', '#c9c9c9', '#ffffff'
K = dict(analog=('#e3effc', '#257de0'), conv=('#fdeadf', '#f47230'), digital=('#dcf6f0', '#00a583'), io=('#f1f1f1', '#8a8a8a'), warn=('#fde4e4', '#d63a3b'))
class S:
    def __init__(s, w, h): s.w, s.h, s.o = w, h, []
    def t(s, x, y, txt, size=14, color=INK, anchor='start', w='400'):
        for i, l in enumerate(str(txt).split('\n')): s.o.append(f'<text x="{x}" y="{y+i*size*1.32:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{w}">{escape(l)}</text>')
    def box(s, x, y, w, h, kind, title, body='', size=14, bold=False, dash=False):
        f, e = K[kind]; s.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{f}" stroke="{e}" stroke-width="{2.6 if bold else 1.4}"{" stroke-dasharray=\"6 4\"" if dash else ""}/>')
        n = len(title.split('\n')); bl = len(body.split('\n')) if body else 0; tot = n*size*1.32 + (bl*(size-2)*1.32 if bl else 0); y0 = y + (h-tot)/2 + size
        s.t(x+w/2, y0, title, size, INK, 'middle', '600')
        if body: s.t(x+w/2, y0+n*size*1.32, body, size-2, MUT, 'middle')
    def arr(s, x1, y1, x2, y2, label='', dy=-7, color='#555555', w=1.6):
        s.o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{w}" marker-end="url(#a)"/>')
        if label: s.t((x1+x2)/2, (y1+y2)/2+dy, label, 12, MUT, 'middle')
    def line(s, x1, y1, x2, y2, c=LINE, w=1, dash=''): s.o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}"{f" stroke-dasharray=\"{dash}\"" if dash else ""}/>')
    def save(s, name):
        open(os.path.join(H, name), 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" width="{s.w}" height="{s.h}" font-family="Helvetica, Arial, sans-serif"><defs><marker id="a" markerWidth="9" markerHeight="9" refX="7.5" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#555555"/></marker></defs><rect width="{s.w}" height="{s.h}" fill="{BG}"/>' + '\n'.join(s.o) + '</svg>\n')
def legend(s, x, y):
    for k, l in (('io', 'input / storage'), ('analog', 'analog array'), ('conv', 'converter'), ('digital', 'digital')):
        f, e = K[k]; s.o.append(f'<rect x="{x}" y="{y-11}" width="16" height="13" rx="3" fill="{f}" stroke="{e}"/>'); s.t(x+22, y, l, 12, MUT); x += 40+len(l)*7
def c05():
    s = S(1180, 600); s.t(24, 34, 'c05_pair32: one block (64 rows x 4 columns shown as one column)', 20, w='600'); legend(s, 24, 62)
    s.box(24, 110, 170, 96, 'io', '6-bit word x', 'sign + 5-bit magnitude\none pass per word'); s.box(24, 290, 170, 110, 'io', 'Shared level bus', '31 levels + rest,\npre-distorted for the\ncell capacitor')
    s.box(250, 180, 160, 110, 'analog', 'Row DAC', 'per row: 31 switches connect\nthe pair +|x|, -|x| to levels'); s.arr(194, 158, 250, 212); s.arr(194, 345, 250, 262)
    s.arr(410, 210, 478, 165); s.arr(410, 260, 478, 365); s.t(404, 128, 'rows 0..31:\nboth wires', 12, MUT, 'start'); s.t(404, 378, 'rows 32..63:\nboth wires', 12, MUT, 'start')
    s.box(480, 100, 250, 130, 'analog', 'Line A: rows 0..31', 'cell: |w| of 7 unit capacitors,\nweight bits in the cell,\nsign(x) XOR sign(w) picks the wire', bold=True)
    s.box(480, 300, 250, 130, 'analog', 'Line B: rows 32..63', 'same cell, opposite polarity:\nthe line carries minus the sum', bold=True)
    s.box(780, 110, 130, 110, 'conv', 'Sample A', 'node c_h,\n8 interleaved'); s.box(780, 310, 130, 110, 'conv', 'Sample B', 'node c_h,\n8 interleaved'); s.arr(730, 165, 780, 165); s.arr(730, 365, 780, 365)
    s.box(950, 205, 206, 120, 'conv', '8-bit SAR', 'comparator sees A - B\n= sum of both lines;\nno dummy line', bold=True); s.arr(910, 165, 975, 205, '+', -4); s.arr(910, 365, 975, 325, '-', 14)
    s.box(950, 400, 206, 62, 'digital', 'Power-of-two range', 'shift by the block range'); s.arr(1053, 325, 1053, 400); s.box(950, 500, 206, 62, 'digital', 'Add 4 blocks', '256 rows -> one output'); s.arr(1053, 462, 1053, 500)
    s.t(24, 480, 'Why two short lines instead of one tall line against a dummy', 14, w='600')
    s.t(24, 504, '1  A 32-row line has half the capacitance, so every product unit moves it about twice as far (268 against 160 uV on sky130, same 8-step unit).\n2  The dummy line only added noise. Here the second input carries signal.\n3  The kT/C of the two sampling switches is unchanged in volts, so in product units it halves. That is what lets the tile pass.', 13, MUT)
    s.save('c05_block.svg')
def evolution():
    s = S(1180, 430); s.t(24, 34, 'How c05 was reached: three changes to c01, each answering one measured limit', 20, w='600'); legend(s, 24, 62)
    P = (('c01', 'two 3-bit digits,\none after the other', '64-row line', 'dummy line', '2 passes per word', 'Fails: 23.8 dB\n(needs 26.1)', 'sampling noise alone\nis 310 uV against a\n160 uV product unit'),
         ('+ one pass', 'one 5-bit magnitude,\n31 levels', '64-row line', 'dummy line', '1 pass per word', 'Fails: about 24 dB', 'twice the throughput,\nsame noise problem'),
         ('+ paired lines = c05', 'one 5-bit magnitude,\n31 levels', '32-row line A', '32-row line B', '1 pass per word', 'Passes: 27.4 dB', 'unit doubled, no\ndummy, same converters'))
    for i, (n, x, a, b, p, r, why) in enumerate(P):
        X = 24+i*388; s.t(X, 100, n, 16, w='600'); s.box(X, 114, 120, 86, 'io', 'x', x, 14); s.box(X+150, 114, 96, 40, 'analog', a, size=12, bold=i == 2); s.box(X+150, 160, 96, 40, 'analog' if i == 2 else 'io', b, size=12, bold=i == 2, dash=i < 2); s.box(X+276, 128, 84, 58, 'conv', 'SAR'); s.arr(X+120, 157, X+150, 157); s.arr(X+246, 134, X+276, 146); s.arr(X+246, 180, X+276, 168)
        s.t(X, 236, p, 14, w='600'); s.t(X, 262, r, 14, K['warn'][1] if 'Fails' in r else '#00785f', w='600'); s.t(X, 262+(38 if '\n' in r else 22), why, 13, MUT)
        if i < 2: s.arr(X+364, 157, X+384, 157, w=2.2)
    s.t(24, 388, 'Worst layer of the network at 125 C with every known noise counted (item 32). c01 and one pass: orchestrator and sota-wave models, 96 x 2. c05: study/sota/pair.py, 192 x 4.', 12, MUT); s.save('evolution.svg')
def families():
    R = (('Charge, hop chain (n01)', [('x', 'io'), ('16-32 rows,\ncharge', 'analog'), ('hop: line to\nconverter', 'analog'), ('SAR', 'conv'), ('add', 'digital')], 2, 'hop, gaps and reset set the interval;\nfew rows per converter cost area: 46'),
         ('Charge, tall line (c01, c05)', [('x', 'io'), ('row DAC', 'analog'), ('32-64 rows,\none line', 'analog'), ('SAR', 'conv'), ('shift + add', 'digital')], 3, 'sampling noise at the converter;\nsolved by two short lines (c05)'),
         ('Digital MSB + analog LSB (n04, n08)', [('x', 'io'), ('LSB charge', 'analog'), ('SAR', 'conv'), ('MSB adder tree', 'digital'), ('add', 'digital')], 3, 'the digital part is 53-67 % of the tile:\n11-18 TOPS in 100 mm2'),
         ('Time domain (n03)', [('x', 'io'), ('row delays\nx * w', 'analog'), ('edge race', 'analog'), ('TDC', 'conv'), ('add', 'digital')], 2, 'range grows as sqrt(rows): long interval;\n18 TOPS in 100 mm2'),
         ('Current crossbar (a01..)', [('x', 'io'), ('DAC', 'analog'), ('cell currents\nsum', 'analog'), ('TIA + SAR', 'conv'), ('add', 'digital')], -1, 'no verified number: family stopped;\nno RRAM or PCM in sky130'),
         ('Active analog sum chain (document)', [('x', 'io'), ('64-row line', 'analog'), ('T/H stage x4', 'analog'), ('SAR', 'conv'), ('add', 'digital')], 2, 'stage follows only 0.54-0.82 V;\ncannot be built at this line level'),
         ('Digital, native 6 bit', [('x', 'io'), ('multiply', 'digital'), ('adder tree', 'digital'), ('register', 'digital'), ('output', 'digital')], 3, 'one full adder plus register per stage;\nclock power and area; 42 TOPS in 100 mm2'))
    s = S(1180, 110+len(R)*92); s.t(24, 34, 'The families side by side: where the signal goes, and the block that limits each (outlined)', 20, w='600'); legend(s, 24, 62)
    for i, (n, bl, lim, note) in enumerate(R):
        y = 88+i*92; s.t(24, y+38, n.replace(' (', '\n('), 13, w='600'); X = 220
        for j, (t, k) in enumerate(bl):
            s.box(X, y+8, 120, 64, k, t, size=12, bold=j == lim); X += 120
            if j < len(bl)-1: s.arr(X, y+40, X+16, y+40); X += 16
        s.t(X+16, y+34, note, 12, MUT)
    s.save('families.svg')
def noise():
    s = S(1000, 430); s.t(24, 34, 'Noise of one conversion, in units of the smallest product (sky130, 125 C, hn40 comparator)', 18, w='600'); s.t(24, 58, 'RMS parts, not additive; the last bar is their root sum of squares. Values are independent (orchestrator model).', 13, MUT)
    D = (('c01: 64-row line against a dummy, unit 160 uV', (('line kT/C', 85/160), ('sampling switches', 310/160), ('comparator', 198/160), ('total', 377/160))), ('c05: two 32-row lines, one pass, unit 268 uV', (('line kT/C', 116/268), ('sampling switches', 301/268), ('comparator', 198/268), ('total', 379/268))))
    x0, sc, y = 320, 220, 92
    for name, rows in D:
        s.t(24, y+6, name, 14, w='600'); y += 18
        for n, v in rows:
            s.t(x0-12, y+16, n, 13, MUT, 'end'); s.o.append(f'<rect x="{x0}" y="{y+3}" width="{v*sc:.0f}" height="18" rx="4" fill="{K["analog"][1] if n != "total" else INK}"/>'); s.t(x0+v*sc+8, y+17, f'{v:.2f}', 13); y += 30
        y += 24
    X = x0+1.64*sc; s.line(X, 84, X, y-20, K['warn'][1], 1.6, '6 4'); s.t(X+6, 82, 'allowed about 1.64', 12, K['warn'][1]); None
    s.t(24, y+4, 'The volts barely change; the product unit nearly doubles, so every noise shrinks in the only unit that matters to the network.', 13); s.save('noise_budget.svg')
def bars():
    s = S(1280, 520); s.t(24, 34, 'TOPS in 100 mm2 on sky130, 256 x 256, 6-bit inputs, 4-bit weights (typical, 27 C)', 18, w='600'); s.t(24, 58, 'Filled: passes accuracy with every noise known here. Outline only: fails once sampling noise is counted. Dashed outline: not verified.', 13, MUT)
    D = (('c05, stronger drivers', 294, 'p', 'combination of two results'), ('c05, cheaper drivers', 280, 'p', 'combination'), ('R2: 4 x 32 lines', 280, 'd', 'thin margin, model only'), ('R1: paired lines, 2 passes', 203, 'p', ''), ('one pass, 64-row line', 290, 'f', '24.1 dB or less'), ('c01', 205, 'f', '24 dB'), ('n01, 32 rows', 46.4, 'p', 'noise calculated'), ('Digital, native 6 bit', 42.0, 'g', 'the bar'), ('n08', 18.4, 'p', ''), ('n03', 18.0, 'p', '48 sequences only'), ('n04', 10.9, 'p', ''))
    x0, sc, y = 260, 2.35, 88
    for n, v, st, note in D:
        c = '#8a8a8a' if st == 'g' else K['analog'][1]; fill = c if st in 'pg' else BG; s.t(x0-12, y+17, n, 13, INK, 'end'); s.o.append(f'<rect x="{x0}" y="{y+3}" width="{v*sc:.0f}" height="20" rx="4" fill="{fill}" stroke="{c}" stroke-width="1.6"{" stroke-dasharray=\"5 3\"" if st == "d" else ""}/>'); s.t(x0+v*sc+8, y+18, f'{v:g}' + (f'   {note}' if note else ''), 12, MUT); y += 36
    s.line(x0, 80, x0, y); s.line(x0+42*sc, 80, x0+42*sc, y, '#8a8a8a', 1.4, '5 4'); s.t(24, y+22, 'A 10 % lead over the digital bar is what the plan asks for. See 04-alternatives.md for which of these numbers are simulated, derived or reproduced.', 12, MUT); s.save('same_area_sky130.svg')
def asap7():
    s = S(1000, 300); s.t(24, 34, 'ASAP7 estimate: TOPS in 100 mm2 at 256 x 256 (typical), range over the assumptions', 18, w='600'); s.t(24, 58, 'Log scale. Neither is a layout. Where the ranges overlap, nothing here says which tile wins.', 13, MUT)
    import math
    X = lambda v: 260+(math.log10(v)-3.8)/(4.7-3.8)*680
    for v in (10000, 20000, 40000): s.line(X(v), 84, X(v), 214); s.t(X(v), 232, f'{v//1000}k', 12, MUT, 'middle')
    for i, (n, lo, mid, hi, k) in enumerate((('c05 (one pass, paired lines)', 11000, 22700, 41000, 'analog'), ('Digital, synthesised, no wires', 14500, 19200, 26000, 'io'))):
        y = 118+i*58; c = K[k][1]; s.t(24, y+5, n, 13); s.line(X(lo), y, X(hi), y, c, 5); s.o.append(f'<circle cx="{X(mid):.0f}" cy="{y}" r="8" fill="{c}" stroke="{BG}" stroke-width="2"/>'); s.t(X(mid), y-14, f'{mid/1000:g}k', 12, INK, 'middle')
    s.t(24, 274, 'The c05 range comes from tile7.py (swing window, comparator gamma, capacitor density, issue interval); the digital one from the clock assumed (0.25 to 0.45 ns).', 12, MUT); s.save('asap7_range.svg')
def knobs():
    A = (('Input word', ('bit-serial', 'two digits, 2 passes', 'one pass, 31 levels', 'time code'), 2), ('Multiply element', ('resistor / current', 'capacitor (MIM)', 'capacitor (MOS)', 'delay', 'gate (digital)'), 1), ('Where partial sums meet', ('on one tall line', 'charge hop', 'at the converter input', 'in digital adders'), 2), ('Rows per line', ('16', '32', '64', '128'), 1), ('Rows per conversion', ('16', '32', '64', '128', '256'), 2), ('Converter reference', ('dummy line', 'second signal line', 'fixed reference', 'digital level shift'), 1), ('Converters per line', ('1', '2 interleaved', '4', '8'), 3), ('Output range', ('real-valued per tile', 'power of two', 'one fixed value'), 1))
    s = S(1180, 90+len(A)*58+70); s.t(24, 34, 'The design space: c05 is one path through eight independent choices', 20, w='600'); s.t(24, 60, 'Outlined = c05 as modelled on sky130 (on ASAP7 the cell capacitor is MOS). Grey choices are tried, ruled out or untried: see 05-combine.md for which.', 13, MUT)
    for i, (n, opts, pick) in enumerate(A):
        y = 84+i*58; s.t(24, y+28, n, 14, w='600'); X = 240
        for j, o in enumerate(opts): w = max(96, len(o)*7.4+24); s.box(X, y+6, w, 38, 'analog' if j == pick else 'io', o, size=12, bold=j == pick); X += w+10
    s.save('knobs.svg')
if __name__ == '__main__':
  for f in (c05, evolution, families, noise, bars, asap7, knobs): f()
  print('wrote', sorted(x for x in os.listdir(H) if x.endswith('.svg')))
