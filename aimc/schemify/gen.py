"""Writes Schemify cells (.shcomp) and benches (.shbench) from a short netlist description.
Every device is placed on a grid; nets are made by a label on each pin (the way the asap7 example does it), ports by name.
usage: python3 gen.py   (writes every cell and bench defined in cells.py)"""
import os

H = os.path.dirname(os.path.abspath(__file__))
PINS = {  # symbol pin offsets
    'nmos': {'d': (20, -30), 'g': (-20, 0), 's': (20, 30), 'b': (20, 0)},
    'pmos': {'d': (20, 30), 'g': (-20, 0), 's': (20, -30), 'b': (20, 0)},
    'two': {'p': (0, -30), 'n': (0, 30)},
    'vcvs': {'p': (0, -30), 'n': (0, 30), 'cp': (-40, -20), 'cn': (-40, 20)},
}
SUB = {}  # name -> {pin: (x, y)} of cells written so far


def kind(sym):
    if sym.startswith('asap7:'): return 'nmos' if 'nmos' in sym else 'pmos'
    if sym in ('core:vcvs',): return 'vcvs'
    if sym.startswith('core:'): return 'two'
    return 'sub'


class Ids:
    def __init__(s): s.n = 0

    def __call__(s, cls):
        s.n += 1
        v, o = s.n, ''
        while v: v, r = divmod(v, 32); o = '0123456789abcdefghjkmnpqrstvwxyz'[r]+o      # Crockford base32
        return cls+o.rjust(5, '0')


def body(devs, ids, cols=10, dx=200, dy=200, x0=0, y0=0):
    """devs: (symbol, name, params, {pin: net}) -> inst and label records"""
    L, lab = [], []
    for k, (sym, name, par, con) in enumerate(devs):
        x, y = x0+(k % cols)*dx, y0+(k//cols)*dy
        L += [f'inst {ids("0")} {sym}', f'  at {x} {y} R0', f'  name {name}'] + [f'  {a} {v if not isinstance(v, str) or " " not in v else chr(34)+v+chr(34)}' for a, v in par.items()]
        pins = SUB[sym.split('/')[-1]] if kind(sym) == 'sub' else PINS[kind(sym)]
        assert set(con) == set(pins), (name, sorted(con), sorted(pins))
        for p, net in con.items():
            px, py = pins[p]; lab.append(f'label {ids("1")} {x+px} {y+py} R0 {net}')
    return L+[''], lab


def shcomp(name, doc, pins, devs, category='analog'):
    """pins: [(name, dir)] in symbol order; inputs on the left, the rest on the right"""
    ids = Ids(); left = [p for p in pins if p[1] == 'in']; right = [p for p in pins if p[1] != 'in']; h = 20*max(len(left), len(right))+20
    pos = {}
    for i, (p, d) in enumerate(left): pos[p] = (-80, -h//2+20+20*i)
    for i, (p, d) in enumerate(right): pos[p] = (80, -h//2+20+20*i)
    SUB[name] = pos
    o = ['schemify 1 shcomp', f'  doc "{doc}"', f'  category {category}', '']
    o += [f'pin {p} {d} {pos[p][0]} {pos[p][1]}' for p, d in pins] + ['', 'impl sch schematic', '', f'rect -60 {-h//2} 60 {h//2}']
    o += [f'line {-80 if pos[p][0] < 0 else 60} {pos[p][1]} {-60 if pos[p][0] < 0 else 80} {pos[p][1]}' for p, _ in pins]
    o += [f'stext {-55 if pos[p][0] < 0 else 5} {pos[p][1]-6} R0 {p}' + '\n  size 0.1' for p, _ in pins] + ['stext -40 ' + str(-h//2-14) + ' R0 {name}', '']
    insts, labs = body(devs, ids)
    o += insts + labs + [''] + [f'port {ids("2")} -400 {-400+40*i} R0 {p}' for i, (p, _) in enumerate(pins)]
    open(os.path.join(H, name+'.shcomp'), 'w').write('\n'.join(o)+'\n')


def shbench(name, doc, devs, corners, outputs, code, corner_default='tt'):
    """corners: {name: (lib section, temperature)}; outputs: {name: (expr, unit)}; code: spice lines"""
    ids = Ids(); o = ['schemify 1 shbench', f'  doc "{doc}"', f'  corner {corner_default}', '']
    insts, labs = body(devs, ids, cols=8, dx=300)
    o += insts + labs + ['']
    for c, (lib, t) in corners.items(): o += [f'corner {c}', f'  lib ${{PDK_MODELS}} {lib}']
    o += ['']
    for k, (e, u) in outputs.items(): o += [f'output {k} {chr(34)+e+chr(34) if " " in e else e}'] + ([f'  unit {u}'] if u else [])
    o += ['', 'code tran spice'] + ['  | '+l for l in code]
    open(os.path.join(H, name+'.shbench'), 'w').write('\n'.join(o)+'\n')
