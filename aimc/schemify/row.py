"""Row drive of the corrected Free tile: a 3-level driver per bit wire (VDD, 0, VDD/2) and one center-driven 16-column segment.
Driver: slvt PMOS to VDD, slvt NMOS to 0, slvt TG to the mid rail; each gate through a 2-stage taper-4 pre-driver from ideal logic.
Segment: 16 row_cell (free_cell with design.CMIN, switches x K), all w = +7 (A_i carries every cell: worst wire load; B_i only off-switch
diffusion), 5 bit-wire pairs as distributed M8 RC (one section per column). Vectors: x = +31, then -31 (both signs, every bit).
Run: python3 row.py, then schemify run row_<corner>.shbench."""
from gen import shcomp, shbench
import design as D
from cells import m, c, v, b, N, P, wctl, free_cell, CORNERS

def r(name, val, p, n): return ('core:res', name, {'value': val}, {'p': p, 'n': n})

# M8 wire [model]: ORFS asap7 setRC M8 = 8.45 ohm/um at 40 nm -> 0.338 ohm/sq; cap 0.104 fF/um at 40 nm, 0.2 fF/um at 240 nm (lead), linear in width
RSH, NCOL = 0.338, 16                       # NCOL columns per segment (design.SEGS = 256/NCOL)
CELL, KSW, CMIN, CH = 'row_cell', D.K, D.CMIN, D.CH   # bitcell variant, its switch scale, unit cap, hold cap
LEVELS = 3                                 # 3: rest at VDD/2, step +-VDD/2 (the correction). 2: alternative, rest at the complement of the next bit, step +-VDD, no mid rail
def wire(w_um): L = 69.4*NCOL/16; return RSH*L/w_um, (0.104 + 0.48*(w_um-0.04))*L*1e-15   # (R, C) per segment
W_UM = {4: 0.24, 3: 0.24, 2: 0.24, 1: 0.24, 0: 0.24}   # proposal: 240 nm for every wire
# Final-stage fins of the MSB driver (PMOS rail, NMOS rail, TG N, TG P); bit i scaled by its estimated load (below)
PM, NM, TNM, TPM = 180, 130, 180, 180
def c_line(): return CH + 31*217*CMIN + 46.7e-15   # column line: C_h + the other 31 rows' cells + line parasitic (proposal), to ground
TAG = ''                                   # suffix of driver cells and benches for sizing variants
TPH = 200e-12                              # each half-phase in the bench (long, so settling is measured, not imposed)
T0 = 30e-12                                # first edge


def scale(i):
    """bit i's load / MSB load: cells 16 x 7 x 2^i Cmin (+ ~40 % switch diffusion, assumed) + the wire"""
    cu = NCOL*7*CMIN*2.0; cw = wire(W_UM[i])[1]
    return (2**i*cu + cw)/(16*cu + wire(W_UM[4])[1])


def sizes(i):
    s = scale(i); return [max(2, round(x*s)) if x else 0 for x in (PM, NM, TNM, TPM)]


def inv(tag, fp, fn, a, y, vdd='VDD', vss='VSS'): return [m(P, 'P'+tag, fp, y, a, vdd, vdd), m(N, 'N'+tag, fn, y, a, vss, vss)]


def chain(tag, inp, out, load):
    """2 inverters, taper 4 into `load` fins of gate; same polarity in and out"""
    s2 = max(1, round(load/8)); s1 = max(1, round(load/32))
    return inv(tag+'1', s1, s1, inp, tag+'x') + inv(tag+'2', s2, s2, tag+'x', out)


def drv(i):
    """3-level driver of bit wire i. Inputs are gate polarity: GP low = W to VDD, GN high = W to 0, TN high / TP low = W to MID."""
    p, n, tn, tp = sizes(i)
    d = chain('gp', 'GP', 'g_p', p) + chain('gn', 'GN', 'g_n', n) + [m(P, 'MP', p, 'W', 'g_p', 'VDD', 'VDD'), m(N, 'MN', n, 'W', 'g_n', 'VSS', 'VSS')]
    if tn: d += chain('tn', 'TN', 't_n', tn) + chain('tp', 'TP', 't_p', tp) + [m(N, 'MTN', tn, 'W', 't_n', 'MID', 'VSS'), m(P, 'MTP', tp, 'W', 't_p', 'MID', 'VDD')]
    else: d += [c('CTN', '1a', 'TN', 'MID'), c('CTP', '1a', 'TP', 'MID')]   # 2-level: no TG; keeps the pins
    shcomp(f'row_drv{i}{TAG}', f'3-level row driver bit {i}: slvt {p}P/{n}N rails, TG {tn}N/{tp}P to mid, 2-stage pre-drivers', [('GP', 'in'), ('GN', 'in'), ('TN', 'in'), ('TP', 'in'), ('W', 'out'), ('VDD', 'inout'), ('MID', 'inout'), ('VSS', 'inout')], d, category='digital')
    return sum(f for (_, _, par, _) in d for f in [par['nfin']])


def arrange(d):
    """gen.body places device k at row k//8; a row_cell symbol is 520 tall, so cells sit 3 rows apart or their pin labels merge nets"""
    cells = [x for x in d if x[0] == './'+CELL]; rest = [x for x in d if x[0] != './'+CELL]; o = []
    assert len(cells) % 8 == 0 and len(rest) >= 2*len(cells)
    while cells: o += cells[:8] + rest[:16]; del cells[:8], rest[:16]
    return o + rest


def pwl(levels, vdd):
    """levels per phase (phase 0 from t=0, phase k>=1 from T0+(k-1)TPH), 5 ps edges"""
    pts = [(0, levels[0])]
    for k, lv in enumerate(levels[1:]):
        t = T0+k*TPH; pts += [(t, pts[-1][1]), (t+5e-12, lv)]
    return 'pwl(' + ' '.join(f'{t*1e12:.1f}p {x*vdd:g}' for t, x in pts) + ')'


# wire state per phase: 0 reset, 1 eval x=+31, 2 reset, 3 eval x=-31, 4 reset. 3-level: resets to mid. 2-level: a reset pre-sets the complement
# of the next eval (here no move: a reset that moves is the same transition as an eval, same driver and load)
def states(): return (['m', 'u', 'm', 'd', 'm'], ['m', 'd', 'm', 'u', 'm']) if LEVELS == 3 else (['d', 'u', 'u', 'd', 'd'], ['u', 'd', 'd', 'u', 'u'])


def gates(st): return {'GP': [0 if s == 'u' else 1 for s in st], 'GN': [1 if s == 'd' else 0 for s in st], 'TN': [1 if s == 'm' else 0 for s in st], 'TP': [0 if s == 'm' else 1 for s in st]}


def bench(corner):
    lib, T, vdd, vcm = CORNERS[corner]; h = vdd/2; A_ST, B_ST = states(); step = h if LEVELS == 3 else vdd; tgt = {'u': vdd, 'd': 0, 'm': h}
    d = [v('VDD', vdd, 'vdd'), v('VMID', h, 'mid'), v('VDDC', vdd, 'vddc'), m(N, 'MOSDI', 1, '0', '0', '0', '0')]
    for side, st in (('a', A_ST), ('b', B_ST)):
        for g, lv in gates(st).items(): d.append(v(f'V{side}{g}', pwl(lv, vdd), f'{side}{g.lower()}'))
    ic = []
    for i in range(5):
        R, Cw = wire(W_UM[i]); rc, cc = R/NCOL, Cw/NCOL
        for side in 'ab':
            w = f'{side}{i}'
            d.append((f'./row_drv{i}{TAG}', f'XD{w}', {}, {'GP': f'{side}gp', 'GN': f'{side}gn', 'TN': f'{side}tn', 'TP': f'{side}tp', 'W': f'{w}c', 'VDD': 'vdd', 'MID': 'mid', 'VSS': '0'}))
            for half in 'lr':     # center node, then 8 columns each way; one RC section per column pitch
                prev = f'{w}c'
                for k in range(NCOL//2):
                    nd = f'{w}{half}{k}'; d += [r(f'R{nd}', f'{rc*(0.5 if k == 0 else 1):.4g}', prev, nd), c(f'C{nd}', f'{cc*1e15:.4g}f', nd, '0')]; prev = nd; ic.append(f'v({nd})={tgt[(A_ST if side == "a" else B_ST)[0]]}')
            ic.append(f'v({w}c)={tgt[(A_ST if side == "a" else B_ST)[0]]}')
    for col in range(NCOL):
        half, k = ('l', NCOL//2-1-col) if col < NCOL//2 else ('r', col-NCOL//2)
        con = {**{q: (x if x == '0' else 'vddc') for q, x in wctl(7).items()}, 'LINE': f'l{col}', 'VDD': 'vddc', 'VSS': '0'}
        for i in range(5): con[f'A{i}'] = f'a{i}{half}{k}'; con[f'B{i}'] = f'b{i}{half}{k}'
        d += [('./'+CELL, f'X{col}', {}, con), c(f'CL{col}', f'{c_line()*1e15:.1f}f', f'l{col}', '0')]; ic.append(f'v(l{col})={vcm}')
    # FO4 reference: slvt inverters 1, 4, 16, 64, 256 fins (P = N); FO4 = delay of the 16-fin stage
    for k, f in enumerate((1, 4, 16, 64, 256)): d += inv(f'F{k}', f, f, 'agp' if k == 0 else f'f{k-1}', f'f{k}', 'vdd', '0')
    # far ends (first and last column) are symmetric; take the right one. Error in units of the VDD/2 step, gated to its phase.
    far = lambda w: f'v({w}r{NCOL//2-1})'
    o = {}; ph = {1: 'eval_up', 2: 'rst_from_up', 3: 'eval_dn', 4: 'rst_from_dn'} if LEVELS == 3 else {1: 'eval_up', 2: 'hold', 3: 'eval_dn', 4: 'hold2'}
    for k, nm in ph.items():
        t0 = T0+(k-1)*TPH; tm = t0+2.5e-12
        errs = [f'abs({far(f"{s}{i}")}-{tgt[st[k]]})' for s, st in (('a', A_ST), ('b', B_ST)) for i in range(5)]
        mx = errs[0]
        for e in errs[1:]: mx = f'max({mx},{e})'
        d += [b(f'BE{k}', f'time<{t0*1e12:.1f}p?1:{mx}/{step}', f'e{k}'), b(f'BM{k}', f'time<{t0*1e12:.1f}p?1:abs(' + '+'.join(f'{7*2**i}*({far(f"a{i}")}-{tgt[A_ST[k]]})' for i in range(5)) + f')/{step}', f'mem{k}'),
              b(f'BA{k}', f'time<{t0*1e12:.1f}p?1:abs({far("a4")}-{tgt[A_ST[k]]})/{step}', f'ea{k}')]
        ts = f'(cross(v(e{k}), 0.0074, -1, 1) - {tm*1e12:.1f}p)'
        if 'hold' not in nm: o[f't_{nm}'] = (ts, 's'); o[f't_{nm}_A4'] = (f'cross(v(ea{k}), 0.0074, -1, 1) - {tm*1e12:.1f}p', 's')
        e0, e1 = f'{t0*1e12:.1f}p', f'{(t0+TPH)*1e12:.1f}p'
        o[f'E_vdd_{nm}'] = (f'at(integ(-i(vdd)*{vdd}), {e1}) - at(integ(-i(vdd)*{vdd}), {e0})', 'J')
        o[f'E_mid_{nm}'] = (f'at(integ(-i(vmid)*{h}), {e1}) - at(integ(-i(vmid)*{h}), {e0})', 'J')
        o[f'Q_mid_{nm}'] = (f'at(integ(-i(vmid)), {e1}) - at(integ(-i(vmid)), {e0})', 'C')
        if k in (2, 4) and LEVELS == 3:
            o[f'mem_units_{nm}'] = (f'at(v(mem{k}), {tm*1e12:.1f}p + {ts})', '')
            o[f't_mem1_{nm}'] = (f'cross(v(mem{k}), 1, -1, 1) - {tm*1e12:.1f}p', 's')
    o['Ipk_mid'] = ('ymax(abs(i(vmid)))', 'A'); o['Ipk_vdd'] = ('ymax(abs(i(vdd)))', 'A')
    o['E_vddc_total'] = (f'at(integ(-i(vddc)*{vdd}), {(T0+4*TPH)*1e12:.1f}p)', 'J')
    o['fo4_fall'] = (f'cross(v(f2), {h}, -1, 1) - cross(v(f1), {h}, 1, 1)', 's'); o['fo4_rise'] = (f'cross(v(f2), {h}, 1, 1) - cross(v(f1), {h}, -1, 1)', 's')
    shbench(f'row_{corner}{TAG}', f'row segment at {corner}: 16 cols, center-driven, w = +7 all, x = +31 then -31; settling (0.74 %) at the far end, memory, energy, mid-rail current', arrange(d),
            {corner: (lib, T)}, o, [f'.temp {T}', '.options reltol=1e-6 vntol=1e-9 abstol=1e-15 method=gear maxord=2', '.ic ' + ' '.join(ic), f'.tran 0.2p {(T0+4*TPH)*1e12:.0f}p'], corner_default=corner)


if __name__ == '__main__':
    free_cell(CELL, cmin=CMIN, ksw=KSW)
    fins = sum(drv(i) for i in range(5))
    for k in CORNERS: bench(k)
    print('driver fins per segment (A+B, incl. pre-drivers):', 2*fins, ' per row:', 2*fins*D.SEGS, [sizes(i) for i in range(5)])
