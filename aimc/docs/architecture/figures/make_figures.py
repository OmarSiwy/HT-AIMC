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
import json
C = json.load(open(os.path.join(H, '..', '..', '..', 'experiments', 'asap7', 'compare7.json'))); V, DG = C['variants'], C['digital']; DBAR = max(d['B100'] for d in DG.values()); PICK = V['pair 64x2']['calibrated']
F4 = {k: x['fo4_s'] for k, x in json.load(open(os.path.join(H, '..', '..', '..', 'experiments', 'asap7', 'card7.json')))['data'].items()}
def winner():
    s = S(1180, 560); s.t(24, 34, 'c06_pair64: one block (128 rows x 4 columns, one column shown)', 20, w='600'); legend(s, 24, 62)
    s.box(24, 110, 170, 96, 'io', '6-bit word x', 'sign + 5-bit magnitude\none pass per word'); s.box(24, 290, 170, 110, 'io', 'Shared level bus', '31 levels + rest,\npre-distorted for the\nMOS capacitor')
    s.box(250, 180, 160, 110, 'analog', 'Row DAC', 'per row: 31 switches connect\nthe pair +|x|, -|x| to levels'); s.arr(194, 158, 250, 212); s.arr(194, 345, 250, 262)
    s.arr(410, 210, 478, 165); s.arr(410, 260, 478, 365); s.t(404, 128, 'rows 0..63:\nboth wires', 12, MUT); s.t(404, 378, 'rows 64..127:\nboth wires', 12, MUT)
    s.box(480, 100, 250, 130, 'analog', 'Line A: 64 rows', 'cell: |w| of 7 unit MOS capacitors\n(PMOS), weight bits in the cell,\nsign(x) XOR sign(w) picks the wire', bold=True)
    s.box(480, 300, 250, 130, 'analog', 'Line B: 64 rows', 'same cell, opposite polarity:\nthe line carries minus the sum', bold=True)
    s.box(780, 110, 130, 110, 'conv', 'Sample A', 'node c_h,\n8 interleaved'); s.box(780, 310, 130, 110, 'conv', 'Sample B', 'node c_h,\n8 interleaved'); s.arr(730, 165, 780, 165); s.arr(730, 365, 780, 365)
    s.box(950, 205, 206, 120, 'conv', '8-bit SAR', 'comparator sees A - B\n= sum of both lines;\nno dummy line', bold=True); s.arr(910, 165, 975, 205, '+', -4); s.arr(910, 365, 975, 325, '-', 14)
    s.box(950, 400, 206, 62, 'digital', 'Power-of-two range', 'shift by the block range'); s.arr(1053, 325, 1053, 400); s.box(950, 490, 206, 56, 'digital', 'Add 2 blocks', '256 rows -> one output'); s.arr(1053, 462, 1053, 490)
    s.t(24, 460, 'Two 64-row lines of opposite sign against each other, not one line against a dummy: the second input carries half of the\nanswer, and one converter serves 128 rows. The converter sees both lines\' noise but twice the rows of signal.', 13, MUT); s.save('c06_block.svg')
def evolution():
    s = S(1180, 400); s.t(24, 34, 'How the winner was reached: three architectural changes to a tall charge line', 20, w='600'); legend(s, 24, 62)
    P = (('c01 tall line', 'two 3-bit digits', '64-row line', 'dummy line', '2 passes', round(V['c01 64x1, 2 passes']['calibrated']['B100'])), ('c01p one pass', 'one 5-bit word', '64-row line', 'dummy line', '1 pass', round(V['c01p 64x1']['calibrated']['B100'])), ('c05 pair of 32', 'one 5-bit word', '32-row line A', '32-row line B', '1 pass', round(V['c05 32x2']['calibrated']['B100'])), ('c06 pair of 64', 'one 5-bit word', '64-row line A', '64-row line B', '1 pass', round(PICK['B100'])))
    for i, (n, x, a, b, p, v) in enumerate(P):
        X = 24+i*290; s.t(X, 100, n, 16, w='600'); s.box(X, 114, 92, 80, 'io', 'x', x, 13); s.box(X+112, 114, 84, 38, 'analog', a, size=11, bold=i == 3); s.box(X+112, 156, 84, 38, 'io' if i < 2 else 'analog', b, size=11, bold=i == 3, dash=i < 2); s.box(X+216, 128, 46, 52, 'conv', 'SAR', size=12); s.arr(X+92, 152, X+112, 152); s.arr(X+196, 132, X+216, 144); s.arr(X+196, 175, X+216, 164)
        s.t(X, 224, p, 13); s.t(X, 250, f'{v:,} TOPS in 100 mm2', 14, w='600')
    s.t(24, 300, 'Each tile is sized by the same rule (the hold ratio and interleave that give most TOPS in 100 mm2) to the same accuracy margin, on ASAP7 at typical.', 13, MUT); s.t(24, 324, 'One pass doubles the throughput. The pair removes the dummy line and doubles the rows per converter. Doubling the line length halves the converters again and the pair still passes.', 13, MUT); s.save('evolution.svg')
def families():
    R = (('Charge, tall line (c01, c05, c06)', [('x', 'io'), ('row DAC', 'analog'), ('64-128 rows\non lines', 'analog'), ('SAR', 'conv'), ('shift + add', 'digital')], 3, 'converter and sampling noise set the size of the capacitors'),
         ('Charge, hop chain (n01)', [('x', 'io'), ('16-32 rows,\ncharge', 'analog'), ('hop: line to\nconverter', 'analog'), ('SAR', 'conv'), ('add', 'digital')], 2, 'few rows per converter cost area; not sized on ASAP7'),
         ('Digital MSB + analog LSB (n04, n08)', [('x', 'io'), ('LSB charge', 'analog'), ('SAR', 'conv'), ('MSB adder tree', 'digital'), ('add', 'digital')], 3, 'untried on ASAP7, where the digital half is cheap'),
         ('Time domain (n03, a08)', [('x', 'io'), ('row delays\nx * w', 'analog'), ('edge race', 'analog'), ('TDC', 'conv'), ('add', 'digital')], 2, 'the next vector waits for the slowest edge; not sized'),
         ('Current crossbar (a01..)', [('x', 'io'), ('DAC', 'analog'), ('cell currents\nsum', 'analog'), ('TIA + SAR', 'conv'), ('add', 'digital')], -1, 'no resistive device in ASAP7; not sized'),
         ('Active analog sum chain', [('x', 'io'), ('64-row line', 'analog'), ('T/H stage x4', 'analog'), ('SAR', 'conv'), ('add', 'digital')], 2, 'every hold copies noise; the pair does it with no stage'),
         ('Digital, native 6 bit', [('x', 'io'), ('multiply', 'digital'), ('adder tree', 'digital'), ('register', 'digital'), ('output', 'digital')], 3, 'the bar: 25,500 TOPS in 100 mm2 at most'))
    s = S(1180, 110+len(R)*92); s.t(24, 34, 'The families side by side: where the signal goes, and the block that limits each (outlined)', 20, w='600'); legend(s, 24, 62)
    for i, (n, bl, lim, note) in enumerate(R):
        y = 88+i*92; s.t(24, y+38, n.replace(' (', '\n('), 13, w='600'); X = 220
        for j, (t, k) in enumerate(bl):
            s.box(X, y+8, 120, 64, k, t, size=12, bold=j == lim); X += 120
            if j < len(bl)-1: s.arr(X, y+40, X+16, y+40); X += 16
        s.t(X+16, y+42, note, 12, MUT)
    s.save('families.svg')
def bars():
    rows = [(n, d['calibrated']['B100'], d['calibrated']['A']) for n, d in V.items() if d['calibrated']]; rows.sort(key=lambda r: -r[1]); rows = rows[:9]+[(k, d['B100'], d['A']) for k, d in DG.items()]
    s = S(1180, 100+len(rows)*36+60); s.t(24, 34, 'TOPS in 100 mm2 on ASAP7, one sizing rule, same accuracy margin for every tile (typical corner)', 18, w='600'); s.t(24, 58, 'Blue: charge-cell tiles. Grey: digital. Number in brackets: TOPS at 256 x 256.', 13, MUT); x0, sc, y = 300, 660/45000, 88
    for n, v, a in rows:
        g = 'digital' in n or 'carry' in n or 'this repo' in n; s.t(x0-12, y+17, ('Digital, '+n.split(' (')[0].replace('this repo, plain', 'plain')) if g else n, 13, INK, 'end'); s.o.append(f'<rect x="{x0}" y="{y+3}" width="{v*sc:.0f}" height="20" rx="4" fill="{"#8a8a8a" if g else K["analog"][1]}"/>'); s.t(x0+v*sc+8, y+18, f'{v:,.0f}  ({a:.0f})', 12, MUT); y += 36
    s.line(x0+DBAR*sc, 84, x0+DBAR*sc, y, '#191919', 1.4, '5 4'); s.t(x0+DBAR*sc+6, 80, 'digital bar', 12, MUT); s.save('same_area.svg')
def corners():
    rows = (('typical', 'TT/27/0.7', PICK['sweep_B100']['base']), ('slow, -40 C, 0.63 V', 'SS/-40/0.63', PICK['sweep_B100']['slow corner SS/-40/0.63']), ('fast, 125 C, 0.77 V', 'FF/125/0.77', PICK['sweep_B100']['fast corner FF/125/0.77']), ('capacitor density halved', 'TT/27/0.7', PICK['sweep_B100']['density 22']), ('comparator gamma 2', 'TT/27/0.7', PICK['sweep_B100']['gamma 2']), ('swing window 0.20 V', 'TT/27/0.7', PICK['sweep_B100']['W 0.20 V']), ('swing window 0.35 V', 'TT/27/0.7', PICK['sweep_B100']['W 0.35 V']), ('all three at once', 'TT/27/0.7', PICK['sweep_B100']['density 22, gamma 2, W 0.20']))
    s = S(1080, 130+len(rows)*40); s.t(24, 34, 'c06 against the strongest digital tile, where the assumptions move (TOPS in 100 mm2)', 18, w='600'); s.t(24, 58, 'Dot: c06. Line end: the digital bar at the same corner (25,500 scaled by gate delay).', 13, MUT); x0, sc, y = 260, 720/75000, 96
    for n, c, v in rows:
        d = DBAR*F4['TT/27/0.7']/F4[c]; s.t(x0-12, y+5, n, 13, INK, 'end'); s.line(x0+min(v, d)*sc, y, x0+max(v, d)*sc, y, '#8a8a8a', 2); s.o.append(f'<circle cx="{x0+v*sc:.0f}" cy="{y}" r="7" fill="{K["analog"][1] if v >= d else K["warn"][1]}"/>'); s.line(x0+d*sc, y-8, x0+d*sc, y+8, '#8a8a8a', 2); s.t(x0+v*sc+12, y+5, f'{v:,.0f}', 12); y += 40
    s.save('corners.svg')
def noise():
    d = PICK; s = S(1000, 330); s.t(24, 34, 'Noise of one conversion in product units (c06, 125 C, all known noises)', 18, w='600'); import math
    cl, ch = d['C_line_fF']*1e-15, d['C_h_fF']*1e-15; k = 1.380649e-23*398.15; sl, ss = math.sqrt(k/cl), math.sqrt(k*(cl-ch)/(ch*cl)); u = d['unit_uV']*1e-6; sc_ = (('line kT/C (two lines)', math.sqrt(2)*sl/u), ('sampling switches (two nodes)', math.sqrt(2)*ss/u), ('comparator', d['sig_cmp_uV']*1e-6/u)); tot = math.sqrt(sum(v*v for _, v in sc_)); rows = sc_+(('total (root sum of squares)', tot),); x0, sc, y = 320, 250, 84
    for n, v in rows: s.t(x0-12, y+16, n, 13, MUT, 'end'); s.o.append(f'<rect x="{x0}" y="{y+3}" width="{v*sc:.0f}" height="18" rx="4" fill="{K["analog"][1] if n[0] != "t" else INK}"/>'); s.t(x0+v*sc+8, y+17, f'{v:.2f}', 13); y += 36
    s.line(x0+2.0*sc, 78, x0+2.0*sc, y, K['warn'][1], 1.6, '6 4'); s.t(x0+2.0*sc+6, 76, 'size limit: 2.0', 12, K['warn'][1]); s.t(24, y+30, 'Every sampled node costs kT/C: two lines and two nodes here. Capacitance is sized to fit under the limit, not the other way round.', 13); s.save('noise_budget.svg')
def knobs():
    A = (('Input word', ('bit-serial', 'two digits, 2 passes', 'one pass, 31 levels', 'time code'), 2), ('Multiply element', ('resistor / current', 'metal capacitor', 'MOS capacitor', 'delay', 'gate (digital)'), 2), ('Where partial sums meet', ('on one tall line', 'charge hop', 'at the converter input', 'in digital adders'), 2), ('Rows per line', ('16', '32', '64', '128'), 2), ('Lines per conversion', ('1 (dummy)', '2', '4 (two cores)', '8 (four cores)'), 1), ('Converters per line', ('1', '2 interleaved', '4', '8'), 3), ('Hold ratio C_h / C_line', ('0.05', '0.1', '0.15', '0.2', '0.3'), 3), ('Output range', ('real-valued per tile', 'power of two', 'one fixed value'), 1))
    s = S(1180, 90+len(A)*58+40); s.t(24, 34, 'The design space: c06 is one path through eight independent choices', 20, w='600'); s.t(24, 60, 'Outlined: c06. Everything else is a neighbour you can size with experiments/asap7/compare7.py.', 13, MUT)
    for i, (n, opts, pick) in enumerate(A):
        y = 84+i*58; s.t(24, y+28, n, 14, w='600'); X = 240
        for j, o in enumerate(opts): w = max(96, len(o)*7.4+24); s.box(X, y+6, w, 38, 'analog' if j == pick else 'io', o, size=12, bold=j == pick); X += w+10
    s.save('knobs.svg')
if __name__ == '__main__':
  for f in (winner, evolution, families, bars, corners, noise, knobs): f()
  print('wrote', sorted(x for x in os.listdir(H) if x.endswith('.svg')))
