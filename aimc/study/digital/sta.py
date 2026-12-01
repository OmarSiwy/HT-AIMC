"""Liberty reader, wire-load, static timing, zero-tool placement estimate and power for mapped yosys netlists. No kit constants typed here:
everything is read from the liberty files, the kit card (wires) and the kit's openlane config (drive/load defaults)."""
import os, re, sys, math, pickle, hashlib, collections
import numpy as np

SCR = os.environ.get('P2_SCRATCH', '/tmp/claude-1000/-home-omare-Documents-Projects-Research-HT-AIMC/0a750a55-d20a-474a-8388-47784607e323/scratchpad/p2_digital')

# ------------------------------------------------------------------ liberty
def parse_group(s, pos):
    """recursive liberty parser: s[pos] just after '{'; returns dict(attrs, groups), index after '}'"""
    attrs, groups = {}, []
    tok = re.compile(r'\s*(?:(\w+)\s*\(([^)]*)\)\s*\{|(\w+)\s*:\s*([^;]*);|(\w+)\s*\(([^)]*)\)\s*;|\})', re.S)
    while True:
        m = tok.match(s, pos)
        assert m, s[pos:pos + 80]
        pos = m.end()
        if m.group(1):
            g, pos = parse_group(s, pos)
            groups.append((m.group(1), m.group(2).strip().strip('"'), g))
        elif m.group(3):
            attrs[m.group(3)] = m.group(4).strip().strip('"')
        elif m.group(5):
            attrs.setdefault(m.group(5), m.group(6))
        else:
            return dict(a=attrs, g=groups), pos

def _arr(t):
    return np.array([float(x) for x in re.split(r'[\s,]+', t.replace('\\', ' ').replace('"', ' ').strip())])

def _tab(g):
    """lu_table group -> (x, y or None, values)"""
    a = g['a']
    v = _arr(a['values'])
    x = _arr(a['index_1'])
    if 'index_2' in a:
        y = _arr(a['index_2'])
        return (x, y, v.reshape(len(x), len(y)))
    return (x, None, v)

class Lib:
    """Cells of one liberty file: area, leakage, pin caps, timing arcs, power tables (all in ns, pF, nW, pJ)."""
    def __init__(self, path):
        key = hashlib.sha1((path + open(__file__).read()[:200]).encode()).hexdigest()[:12]
        pk = os.path.join(SCR, f'lib_{key}.pkl')
        self.path = path
        self.name = os.path.basename(path)[:-4]
        if os.path.exists(pk):
            self.__dict__.update(pickle.load(open(pk, 'rb')))
            return
        s = open(path).read()
        self.v = float(re.search(r'voltage\s*:\s*([\d.]+)', s).group(1))
        self.t = float(re.search(r'temperature\s*:\s*([-\d.]+)', s).group(1))
        self.cells = {}
        for m in re.finditer(r'\n\s*cell\s*\("([^"]+)"\)\s*\{', s):
            name = m.group(1)
            g, _ = parse_group(s, m.end())
            c = dict(area=float(g['a']['area']), leak=float(g['a'].get('cell_leakage_power', 0)), pins={}, seq=None)
            for k, n, sub in g['g']:
                if k in ('ff', 'latch'):
                    c['seq'] = (k, sub['a'].get('clocked_on') or sub['a'].get('enable'), sub['a'].get('next_state') or sub['a'].get('data_in'))
                if k != 'pin':
                    continue
                p = dict(dir=sub['a'].get('direction'), cap=float(sub['a'].get('capacitance', 0)), func=sub['a'].get('function'),
                         rcap=float(sub['a'].get('rise_capacitance', 0)), fcap=float(sub['a'].get('fall_capacitance', 0)),
                         maxc=float(sub['a'].get('max_capacitance', 1e9)), arcs=[], pw=[])
                for k2, n2, s2 in sub['g']:
                    if k2 == 'timing':
                        e = dict(rel=s2['a'].get('related_pin'), sense=s2['a'].get('timing_sense'), type=s2['a'].get('timing_type', 'combinational'), t={})
                        for k3, n3, s3 in s2['g']:
                            if 'values' in s3['a'] and 'index_1' in s3['a']:
                                e['t'][k3] = _tab(s3)
                        p['arcs'].append(e)
                    if k2 == 'internal_power':
                        e = dict(rel=s2['a'].get('related_pin'), when=s2['a'].get('when'), t={})
                        for k3, n3, s3 in s2['g']:
                            if 'values' in s3['a'] and 'index_1' in s3['a']:
                                e['t'][k3] = _tab(s3)
                        p['pw'].append(e)
                c['pins'][n] = p
            self.cells[name] = c
        pickle.dump({k: getattr(self, k) for k in ('v', 't', 'cells')}, open(pk, 'wb'))

def lut(tab, x, y=None):
    """bilinear lookup with linear extrapolation outside the table (liberty convention)"""
    xs, ys, v = tab
    i = min(max(int(np.searchsorted(xs, x)) - 1, 0), len(xs) - 2)
    fx = (x - xs[i]) / (xs[i + 1] - xs[i])
    if ys is None:
        return float(v[i] + fx * (v[i + 1] - v[i]))
    j = min(max(int(np.searchsorted(ys, y)) - 1, 0), len(ys) - 2)
    fy = (y - ys[j]) / (ys[j + 1] - ys[j])
    a = v[i, j] + fy * (v[i, j + 1] - v[i, j])
    b = v[i + 1, j] + fy * (v[i + 1, j + 1] - v[i + 1, j])
    return float(a + fx * (b - a))

# fast lookup: tables cached as python lists
from bisect import bisect_right
_cache = {}
def flut(tab, x, y):
    k = id(tab)
    t = _cache.get(k)
    if t is None:
        xs, ys, v = tab
        t = _cache[k] = (list(map(float, xs)), list(map(float, ys)) if ys is not None else None, [list(map(float, r)) for r in v] if ys is not None else list(map(float, v)), tab)
    xs, ys, v, _ = t
    i = bisect_right(xs, x) - 1
    i = 0 if i < 0 else (len(xs) - 2 if i > len(xs) - 2 else i)
    fx = (x - xs[i]) / (xs[i + 1] - xs[i])
    if ys is None:
        return v[i] + fx * (v[i + 1] - v[i])
    j = bisect_right(ys, y) - 1
    j = 0 if j < 0 else (len(ys) - 2 if j > len(ys) - 2 else j)
    fy = (y - ys[j]) / (ys[j + 1] - ys[j])
    r0, r1 = v[i], v[i + 1]
    a = r0[j] + fy * (r0[j + 1] - r0[j])
    b = r1[j] + fy * (r1[j + 1] - r1[j])
    return a + fx * (b - a)

# ------------------------------------------------------------------ mapped netlist
class Netlist:
    """yosys write_json of a flat mapped module. Constants are bits '0'/'1'."""
    def __init__(self, js, top, lib, xfield=0):
        m = js['modules'][top]
        self.lib, self.top = lib, top
        self.cells = {n: (c['type'], {p: b[0] for p, b in c['connections'].items() if len(b)}) for n, c in m['cells'].items() if c['type'] != '$scopeinfo'}
        self.ports = {p: (q['direction'], q['bits']) for p, q in m['ports'].items()}
        self.netname = {}
        for n, q in m['netnames'].items():
            for i, b in enumerate(q['bits']):
                self.netname.setdefault(b, f'{n}[{i}]' if len(q['bits']) > 1 else n)
        self.driver, self.sinks = {}, collections.defaultdict(list)
        for n, (t, con) in self.cells.items():
            pins = lib.cells[t]['pins']
            for p, b in con.items():
                if pins[p]['dir'] == 'output':
                    self.driver[b] = (n, p)
                else:
                    self.sinks[b].append((n, p))
        self.area = sum(lib.cells[t]['area'] for t, _ in self.cells.values())
        self.seq = [n for n, (t, _) in self.cells.items() if lib.cells[t]['seq']]
        self.clk = self.ports['clk'][1][0] if 'clk' in self.ports else None
        self.xfield = xfield

    def order(self):
        """combinational cells in topological order"""
        lib, indeg, q = self.lib, {}, collections.deque()
        for n, (t, con) in self.cells.items():
            if lib.cells[t]['seq']:
                continue
            k = sum(1 for p, b in con.items() if lib.cells[t]['pins'][p]['dir'] != 'output' and b in self.driver and not lib.cells[self.cells[self.driver[b][0]][0]]['seq'])
            indeg[n] = k
            if k == 0:
                q.append(n)
        out = []
        while q:
            n = q.popleft()
            out.append(n)
            t, con = self.cells[n]
            for p, b in con.items():
                if lib.cells[t]['pins'][p]['dir'] == 'output':
                    for s, _ in self.sinks.get(b, ()):
                        if s in indeg:
                            indeg[s] -= 1
                            if indeg[s] == 0:
                                q.append(s)
        assert len(out) == len(indeg), 'combinational loop'
        return out

# ------------------------------------------------------------------ placement estimate
def place(nl, density, rng_seed=1):
    """Recursive quadratic bisection (GORDIAN-style: Kleinhans et al., IEEE TCAD 10(3) 1991, doi 10.1109/43.67789): solve the clique-model
    quadratic wirelength, split cells at the median area, re-anchor, repeat to 4 cells per bin. Square core, cell area / density. Fixed ports on the left
    (inputs, along y by index) and right edge (outputs). Returns position per cell, HPWL per net (um). Not a legalised placement."""
    import scipy.sparse as sp
    import scipy.sparse.linalg as sla
    names = list(nl.cells)
    idx = {n: i for i, n in enumerate(names)}
    n = len(names)
    A = np.array([nl.lib.cells[nl.cells[c][0]]['area'] for c in names])
    side = math.sqrt(A.sum() / density)
    rng = np.random.default_rng(rng_seed)
    fixed = {}
    pin_ports = [(p, b) for p, (d, bits) in nl.ports.items() for b in bits if p != 'clk']
    inp = [(p, b) for p, b in pin_ports if nl.ports[p][0] == 'input' and not isinstance(b, str)]
    outp = [(p, b) for p, b in pin_ports if nl.ports[p][0] == 'output' and not isinstance(b, str)]
    # x inputs come from tile wires above the rows: row i sits at Morton (Z-order) position i of a grid over the core, so neighbours in the tree are neighbours in the plane
    xb = nl.ports['x'][1] if 'x' in nl.ports else []
    if nl.xfield and len(xb):
        K = len(xb) // nl.xfield
        g = 1 << math.ceil(math.log2(max(K, 1)) / 2)
        for k, b in enumerate(xb):
            i = k // nl.xfield
            gx = sum(((i >> (2 * t)) & 1) << t for t in range(10)); gy = sum(((i >> (2 * t + 1)) & 1) << t for t in range(10))
            ny = max(1, math.ceil(K / g))
            fixed[b] = (side * (gx + 0.5) / g, side * (gy + 0.5) / ny)
    for k, (p, b) in enumerate(outp):
        fixed[('o', b)] = (side, side * (k + 0.5) / len(outp))
    skip = {nl.clk} | {b for p in ('wl', 'wd') if p in nl.ports for b in nl.ports[p][1]}
    nets = []
    for b in sorted((b for b in set(nl.driver) | set(nl.sinks) if not isinstance(b, str))):   # sorted: string hashing is randomised per process
        if b in skip:
            continue
        mem = [idx[s] for s, _ in nl.sinks.get(b, ())]
        if b in nl.driver:
            mem.append(idx[nl.driver[b][0]])
        fx = [fixed[b]] if b in fixed else []
        if ('o', b) in fixed:
            fx.append(fixed[('o', b)])
        nets.append((b, sorted(set(mem)), fx))
    I, J, W = [], [], []
    diag = np.full(n, 1e-6)
    bx, by = np.zeros(n), np.zeros(n)
    for b, mem, fx in nets:
        k = len(mem) + len(fx)
        if k < 2 or k > 200:
            continue
        w = 2.0 / k
        for a in range(len(mem)):
            for c in range(a + 1, len(mem)):
                I.append(mem[a]); J.append(mem[c]); W.append(w)
            for (px, py) in fx:
                diag[mem[a]] += w
                bx[mem[a]] += w * px
                by[mem[a]] += w * py
    I, J, W = np.array(I), np.array(J), np.array(W)
    Q = sp.coo_matrix((np.r_[-W, -W], (np.r_[I, J], np.r_[J, I])), shape=(n, n)).tocsr()
    d0 = -np.asarray(Q.sum(1)).ravel() + diag
    # anchor iteration: bins halve each level, anchor weight grows
    x = y = None
    box = np.tile(np.array([0, side, 0, side], float), (n, 1))
    cut = 0
    for lev in range(0, max(1, int(math.log2(n / 4.0))) + 1):
        aw = 0 if lev == 0 else 0.02 * 2 ** lev
        cx, cy = (box[:, 0] + box[:, 1]) / 2, (box[:, 2] + box[:, 3]) / 2
        D = sp.diags(d0 + aw)
        M = (Q + D).tocsr()
        pre = sp.diags(1.0 / (d0 + aw))
        x, _ = sla.cg(M, bx + aw * cx, x0=x, rtol=1e-4, maxiter=300, M=pre)
        y, _ = sla.cg(M, by + aw * cy, x0=y, rtol=1e-4, maxiter=300, M=pre)
        # split every bin at the area median of the longer side
        keys = np.unique(box, axis=0)
        newbox = box.copy()
        lab = np.unique(box, axis=0, return_inverse=True)[1].ravel()
        order = np.argsort(lab, kind='stable')
        starts = np.r_[0, np.cumsum(np.bincount(lab))]
        for g in range(len(keys)):
            ids = order[starts[g]:starts[g + 1]]
            x0, x1, y0, y1 = keys[g]
            if len(ids) < 2:
                continue
            horiz = (x1 - x0) >= (y1 - y0)
            o = ids[np.argsort((x if horiz else y)[ids] + 1e-9 * rng.random(len(ids)))]
            ca = np.cumsum(A[o])
            k = int(np.clip(np.searchsorted(ca, ca[-1] / 2), 1, len(o) - 1))
            f = ca[k - 1] / ca[-1]
            if horiz:
                newbox[o[:k]] = [x0, x0 + f * (x1 - x0), y0, y1]
                newbox[o[k:]] = [x0 + f * (x1 - x0), x1, y0, y1]
            else:
                newbox[o[:k]] = [x0, x1, y0, y0 + f * (y1 - y0)]
                newbox[o[k:]] = [x0, x1, y0 + f * (y1 - y0), y1]
        box = newbox
    X, Y = (box[:, 0] + box[:, 1]) / 2, (box[:, 2] + box[:, 3]) / 2
    st = dict(names=names, n=n, nets=[(b, mem, fx) for b, mem, fx in nets], side=side, X=X, Y=Y)
    L = refine(st, {}, seed=rng_seed, moves=3000, t0=0.5)
    return L, side, st

def _so():
    import ctypes, subprocess
    here = os.path.dirname(os.path.abspath(__file__))
    src = open(os.path.join(here, 'anneal.c')).read()
    so = os.path.join(SCR, 'anneal_' + hashlib.sha1(src.encode()).hexdigest()[:10] + '.so')
    if not os.path.exists(so):
        subprocess.run(['gcc', '-O3', '-march=native', '-shared', '-fPIC', '-o', so + '.tmp', os.path.join(here, 'anneal.c'), '-lm'], check=True)
        os.replace(so + '.tmp', so)
    return ctypes.CDLL(so)

def refine(st, weight, seed=1, moves=300, t0=0.05):
    """anneal the placement of `st` (positions are replaced); weight: net -> weight (default 1). Returns net -> half-perimeter length (um)."""
    import ctypes
    n, side = st['n'], st['side']
    nx = math.ceil(math.sqrt(n)); ny = math.ceil(n / nx)
    pitch = side / nx
    oy = np.argsort(st['Y'], kind='stable')                         # rows of nx cells by Y, each sorted by X
    sx, sy = np.zeros(n), np.zeros(n)
    for r in range(0, n, nx):
        row = oy[r:r + nx]
        sx[row[np.argsort(st['X'][row], kind='stable')]] = np.arange(len(row))
        sy[row] = r // nx
    fx, fy = [], []
    nptr, pins, w = [0], [], []
    for b, mem, f in st['nets']:
        for m in mem:
            pins.append(m)
        for p in f:
            fx.append(p[0]); fy.append(p[1]); pins.append(-len(fx))
        nptr.append(len(pins)); w.append(weight.get(b, 1.0))
    cells = [[] for _ in range(n)]
    for i in range(len(nptr) - 1):
        if 2 <= nptr[i + 1] - nptr[i] <= 64:
            for q in range(nptr[i], nptr[i + 1]):
                if pins[q] >= 0:
                    cells[pins[q]].append(i)
    cptr = np.cumsum([0] + [len(c) for c in cells]).astype(np.int32)
    cn = np.array([i for c in cells for i in c] or [0], dtype=np.int32)
    i32 = ctypes.POINTER(ctypes.c_int); dbl = ctypes.POINTER(ctypes.c_double)
    ptr = np.array(nptr, np.int32); pn = np.array(pins, np.int32); ww = np.array(w)
    fxa, fya = np.array(fx or [0.0]), np.array(fy or [0.0])
    slots = np.zeros(nx * ny, np.int32); hp = np.zeros(len(w))
    lib = _so()
    lib.anneal(n, nx, ny, ctypes.c_double(pitch), sx.ctypes.data_as(dbl), sy.ctypes.data_as(dbl), len(w), ptr.ctypes.data_as(i32), pn.ctypes.data_as(i32),
               ww.ctypes.data_as(dbl), fxa.ctypes.data_as(dbl), fya.ctypes.data_as(dbl), cptr.ctypes.data_as(i32), cn.ctypes.data_as(i32),
               ctypes.c_longlong(moves * n), slots.ctypes.data_as(i32), hp.ctypes.data_as(dbl), ctypes.c_ulonglong(seed), ctypes.c_double(t0))
    st['X'], st['Y'] = sx, sy
    return {st['nets'][i][0]: float(hp[i]) for i in range(len(w))}

# ------------------------------------------------------------------ static timing
class STA:
    """One corner. NLDM tables, worst-edge propagation, lumped net C (pins + wire), Elmore wire delay 0.69 R/2 C.
    Register to register: max over D pins of arrival + setup. Input ports get `port_arr` (ns) and `port_slew`."""
    def __init__(self, nl, lib, L, c_um_pf, r_um_kohm, clk_slew, port_arr=0.0, port_slew=0.05, static=(), out_load=0.005, xo_wire=0.0, ends=None):
        self.nl, self.lib = nl, lib
        cap = {}
        for b in set(nl.driver) | set(nl.sinks):
            if isinstance(b, str) or b == nl.clk:
                continue
            c = sum(lib.cells[nl.cells[s][0]]['pins'][p]['cap'] for s, p in nl.sinks.get(b, ()))
            cap[b] = c + c_um_pf * L.get(b, 0.0)
        for p, (d, bits) in nl.ports.items():
            if d == 'output':
                for b in bits:
                    if b in cap:
                        cap[b] += (ends['load'] if ends else xo_wire if p == 'xo' else out_load)
        self.cap = cap
        oports = {b for p, (d, bits) in nl.ports.items() if d == 'output' for b in bits if not isinstance(b, str)}
        rw = {b: 0.69e-3 * 0.5 * (r_um_kohm * 1e3 * L.get(b, 0.0)) * 1e-0 * cap[b] for b in cap}   # ohm * pF = ps -> ns
        self.arr, self.slew, self.frm = {}, {}, {}
        stat = {b for p, (d, bits) in nl.ports.items() if p in static for b in bits}
        for p, (d, bits) in nl.ports.items():
            if d == 'input' and p != 'clk':
                for b in bits:
                    self.arr[b] = [-1e9, -1e9] if b in stat else [port_arr, port_arr]
                    self.slew[b] = [port_slew, port_slew]
        self.out_d, self.out_s = {}, {}
        self.pd = {}                                                  # cell -> {(input net, output net): worst-edge delay}
        for n in nl.seq:
            t, con = nl.cells[n]
            c = lib.cells[t]
            ck = c['seq'][1]
            for p, pin in c['pins'].items():
                if pin['dir'] != 'output' or p not in con:
                    continue
                b = con[p]
                if c['seq'][0] == 'latch':                            # weight storage: static during compute
                    self.arr[b], self.slew[b] = [-1e9, -1e9], [0.05, 0.05]
                    continue
                r = f = 0.0
                sr = sf = 0.0
                for a in pin['arcs']:
                    if a['rel'] == ck and a['type'] in ('rising_edge',):
                        r = max(r, flut(a['t']['cell_rise'], clk_slew, cap[b]))
                        f = max(f, flut(a['t']['cell_fall'], clk_slew, cap[b]))
                        sr = max(sr, flut(a['t']['rise_transition'], clk_slew, cap[b]))
                        sf = max(sf, flut(a['t']['fall_transition'], clk_slew, cap[b]))
                self.arr[b] = [r + rw.get(b, 0), f + rw.get(b, 0)]
                self.slew[b] = [sr, sf]
                self.out_d[n, p] = (r, f)
        for n in nl.order():
            t, con = nl.cells[n]
            c = lib.cells[t]
            pd = self.pd[n] = {}
            for p, pin in c['pins'].items():
                if pin['dir'] != 'output' or p not in con:
                    continue
                b = con[p]
                cl = cap.get(b, 0.0)
                R = F = -1e9
                SR = SF = 0.0
                fr = ff = None
                dr = df = 0.0
                for a in pin['arcs']:
                    ib = con.get(a['rel'])
                    if ib is None or isinstance(ib, str) or ib not in self.arr:
                        continue
                    ar, af = self.arr[ib]
                    sr, sf = self.slew[ib]
                    tt = a['t']
                    if 'cell_rise' not in tt or 'cell_fall' not in tt:
                        continue
                    sense = a['sense']
                    if sense in ('positive_unate', 'non_unate', None):
                        d = flut(tt['cell_rise'], sr, cl)
                        dr = max(dr, d)
                        SR = max(SR, flut(tt['rise_transition'], sr, cl))
                        if ar + d > R:
                            R, fr = ar + d, (ib, 0)
                        d = flut(tt['cell_fall'], sf, cl)
                        df = max(df, d)
                        SF = max(SF, flut(tt['fall_transition'], sf, cl))
                        if af + d > F:
                            F, ff = af + d, (ib, 1)
                    if sense in ('negative_unate', 'non_unate', None):
                        d = flut(tt['cell_rise'], sf, cl)
                        dr = max(dr, d)
                        SR = max(SR, flut(tt['rise_transition'], sf, cl))
                        if af + d > R:
                            R, fr = af + d, (ib, 1)
                        d = flut(tt['cell_fall'], sr, cl)
                        df = max(df, d)
                        SF = max(SF, flut(tt['fall_transition'], sr, cl))
                        if ar + d > F:
                            F, ff = ar + d, (ib, 0)
                self.arr[b] = [R + rw.get(b, 0), F + rw.get(b, 0)]
                self.slew[b] = [SR, SF]
                for a in pin['arcs']:
                    ib = con.get(a['rel'])
                    if ib in self.arr and self.arr[ib][0] > -1e8:
                        pd[(ib, b)] = max(dr, df)
                self.frm[b] = (n, fr, ff)
                self.out_d[n, p] = (dr, df)
        # endpoints
        self.worst, self.end = -1e9, None
        self.su = {}
        for n in nl.seq:
            t, con = nl.cells[n]
            c = lib.cells[t]
            for p, pin in c['pins'].items():
                if pin['dir'] == 'output' or p == c['seq'][1] or p not in con:
                    continue
                b = con[p]
                if isinstance(b, str) or b not in self.arr:
                    continue
                su = [0.0, 0.0]
                for a in pin['arcs']:
                    if a['type'] == 'setup_rising':
                        for e, k in ((0, 'rise_constraint'), (1, 'fall_constraint')):
                            if k in a['t']:
                                su[e] = flut(a['t'][k], clk_slew, self.slew[b][e])   # index_1 clock slew, index_2 data slew
                self.su[b] = max(self.su.get(b, -1.0), max(su))
                for e in (0, 1):
                    v = self.arr[b][e] + su[e]
                    if v > self.worst:
                        self.worst, self.end = v, (n, p, b, e)

        # ends mode (added after the first two reports): every output port is the D pin of a register in the neighbouring block, behind `wire_rc` ns of wire
        if ends:
            s0 = [a['t'] for a in lib.cells['sky130_fd_sc_hd__dfxtp_1']['pins']['D']['arcs'] if a['type'] == 'setup_rising'][0]
            for b in oports:
                if b not in self.arr or max(self.arr[b]) < -1e8:
                    continue
                for e, k in ((0, 'rise_constraint'), (1, 'fall_constraint')):
                    su = flut(s0[k], clk_slew, self.slew[b][e]) + ends['wire_rc']
                    self.su[b] = max(self.su.get(b, -1.0), su)
                    if self.arr[b][e] + su > self.worst:
                        self.worst, self.end = self.arr[b][e] + su, ('port', 'D', b, e)

    def path(self, n=None):
        """list of (cell type, output net name) from start to end point"""
        if self.end is None:
            return []
        b, e = self.end[2], self.end[3]
        out = []
        while b in self.frm:
            c, fr, ff = self.frm[b]
            out.append((self.nl.cells[c][0].split('__')[1], round(self.arr[b][e], 3), round(self.cap[b] * 1e3, 1)))
            nb = fr if e == 0 else ff
            if nb is None:
                break
            b, e = nb
        out.append(('start', round(self.arr[b][e], 3), self.nl.netname.get(b, str(b))))
        return out[::-1]

    def slacks(self, T):
        """worst-edge slack per net against a period T (single value per net; heuristic for sizing)"""
        nl = self.nl
        req = {}
        for b, s in self.su.items():
            req[b] = min(req.get(b, 1e9), T - s)
        for p, (d, bits) in nl.ports.items():
            if d == 'output':
                for b in bits:
                    req[b] = min(req.get(b, 1e9), T)
        for n in reversed(nl.order_cache):
            for (ib, b), d in self.pd.get(n, {}).items():
                if b in req:
                    req[ib] = min(req.get(ib, 1e9), req[b] - d)
        return {b: req[b] - max(self.arr[b]) for b in req if b in self.arr and max(self.arr[b]) > -1e8}

# ------------------------------------------------------------------ power
class Power:
    """Energy per clock for one corner (fJ): internal (liberty tables), switching (1/2 C V^2 per toggle), clock pins and leakage.
    `tog`: net -> toggles per clock (rise + fall). Tables give pJ per edge; rise and fall counted equally."""
    def __init__(self, nl, lib, sta, tog, clk_slew):
        V = lib.v
        eint = esw = eclk = eff = epin = 0.0
        leak = 0.0
        for n, (t, con) in nl.cells.items():
            c = lib.cells[t]
            leak += c['leak']
            ck = c['seq'][1] if c['seq'] else None
            for p, pin in c['pins'].items():
                b = con.get(p)
                if pin['dir'] == 'output' and b is not None:
                    tg = tog.get(b, 0.0)
                    cl = sta.cap.get(b, 0.0)
                    if tg:
                        sl = sum(sta.slew.get(b, (0.05, 0.05))) / 2
                        es = []
                        for e in pin['pw']:
                            if not all(k in e['t'] for k in ('rise_power', 'fall_power')):
                                continue
                            rel = con.get(e['rel'])
                            s_in = clk_slew if rel == nl.clk else (sum(sta.slew[rel]) / 2 if rel in sta.slew else 0.05)
                            es.append((flut(e['t']['rise_power'], s_in, cl) + flut(e['t']['fall_power'], s_in, cl)) / 2)
                        if es:
                            e_ = tg * sum(es) / len(es)
                            eint += e_
                            if c['seq']:
                                eff += e_
                        esw += tg * 0.5 * cl * V * V
                elif pin['pw'] and b is not None:
                    e_edge = [(flut(e['t']['rise_power'], clk_slew, None) + flut(e['t']['fall_power'], clk_slew, None)) for e in pin['pw'] if all(k in e['t'] for k in ('rise_power', 'fall_power'))]
                    if not e_edge:
                        continue
                    e_edge = sum(e_edge) / len(e_edge)        # average over when-conditions
                    if p == ck:
                        eclk += e_edge                        # one rise + one fall per clock
                    else:
                        epin += tog.get(b, 0.0) * e_edge / 2
        self.eint, self.esw, self.eclk, self.epin, self.eff = (1e3 * z for z in (eint, esw, eclk, epin, eff))   # fJ
        self.leak_nw = leak
        self.total = self.eint + self.esw + self.eclk + self.epin

def _variants(lib, cell, ex):
    base, _, k = cell.rpartition('_')
    return sorted((int(n.rpartition('_')[2]), n) for n in lib.cells if n.rpartition('_')[0] == base and n not in ex and n.rpartition('_')[2].isdigit())

def port_timing(lib, c_um, w_um, cap_pin, r_um, reg='sky130_fd_sc_hd__dfxtp_2', buf='sky130_fd_sc_hd__buf_4', clk_slew=0.1):
    """arrival and slew at a column's x pins: the previous column's register, then its forwarding buffer driving one column width of wire plus the pin load"""
    cl = cap_pin + c_um * w_um
    p = [a for a in lib.cells[reg]['pins']['Q']['arcs'] if a['type'] == 'rising_edge'][0]['t']
    c1 = 2 * lib.cells[buf]['pins']['A']['cap'] + 0.004
    d = max(flut(p['cell_rise'], clk_slew, c1), flut(p['cell_fall'], clk_slew, c1))
    s = max(flut(p['rise_transition'], clk_slew, c1), flut(p['fall_transition'], clk_slew, c1))
    b = [a for a in lib.cells[buf]['pins']['X']['arcs']][0]['t']
    d += max(flut(b['cell_rise'], s, cl), flut(b['cell_fall'], s, cl))
    s2 = max(flut(b['rise_transition'], s, cl), flut(b['fall_transition'], s, cl))
    return d + 0.69 * 0.5 * r_um * w_um * cl, s2               # kohm * pF = ns

def nl_area(nl, lib):
    return sum(lib.cells[t]['area'] for t, _ in nl.cells.values())

def resize(nl, lib, L, c_um, r_um, ex, T, passes=12, clk_slew=0.1, port_arr=0.0, port_slew=0.1, verbose=False, xo_wire=0.0, ends=None):
    """Greedy drive-strength sizing on the placed netlist (mutates nl.cells types). Upsizes a cell when its own delay gain at the present load and slew
    exceeds the worst slow-down of its input drivers; downsizes cells with a slack of more than 25 % of the period. Keeps the best state."""
    vcache = {}
    nl.order_cache = nl.order()
    best, bt = None, 1e9
    def delay(cell, ip, op, sl, cl):
        w = 0.0
        for a in lib.cells[cell]['pins'][op]['arcs']:
            if a['rel'] == ip and 'cell_rise' in a['t'] and 'cell_fall' in a['t']:
                w = max(w, flut(a['t']['cell_rise'], sl, cl), flut(a['t']['cell_fall'], sl, cl))
        return w
    frac = 0.12
    for it in range(passes):
        a = STA(nl, lib, L, c_um, r_um, clk_slew, port_arr, port_slew, xo_wire=xo_wire, ends=ends)
        if verbose:
            print('   resize', it, round(a.worst, 3), round(nl_area(nl, lib)), round(frac, 3), flush=True)
        if a.worst < bt - 2e-4:
            bt, best = a.worst, {n: t for n, (t, _) in nl.cells.items()}
        else:                                                 # worse: go back to the best state, smaller step
            for n, t in best.items():
                nl.cells[n] = (t, nl.cells[n][1])
            frac /= 2
            if frac < 0.002:
                break
            a = STA(nl, lib, L, c_um, r_um, clk_slew, port_arr, port_slew, xo_wire=xo_wire, ends=ends)
        if T and a.worst <= T:                                # period target reached: area recovery works against T
            bt, best = a.worst, {n: t for n, (t, _) in nl.cells.items()}
            break
        sl = a.slacks(a.worst)
        changed = 0
        for n, (t, con) in list(nl.cells.items()):
            c = lib.cells[t]
            if c['seq'] and c['seq'][0] == 'latch':
                continue
            outs = [(p, con[p]) for p, pin in c['pins'].items() if pin['dir'] == 'output' and p in con]
            if not outs:
                continue
            s = min((sl.get(b, 1e9) for _, b in outs), default=1e9)
            v = vcache.setdefault(t, _variants(lib, t, ex))
            szs = [x for x, _ in v]
            here = int(t.rpartition('_')[2])
            if here not in szs:
                continue
            k = szs.index(here)
            up = v[k + 1][1] if k + 1 < len(v) else None
            if s < frac * a.worst and up:
                gain, worst = 1e9, 0.0
                for p, b in outs:
                    for ip, pin in c['pins'].items():
                        if pin['dir'] == 'output' or ip not in con or not any(a_['rel'] == ip and 'cell_rise' in a_['t'] for a_ in c['pins'][p]['arcs']):
                            continue
                        ib = con[ip]
                        if ib == nl.clk:
                            g = delay(t, ip, p, clk_slew, a.cap.get(b, 0)) - delay(up, ip, p, clk_slew, a.cap.get(b, 0))
                        elif ib in a.slew:
                            ss = max(a.slew[ib])
                            g = delay(t, ip, p, ss, a.cap.get(b, 0)) - delay(up, ip, p, ss, a.cap.get(b, 0))
                        else:
                            continue
                        gain = min(gain, g)
                for ip, pin in c['pins'].items():
                    if pin['dir'] == 'output' or ip not in con or con[ip] == nl.clk:
                        continue
                    dc = lib.cells[up]['pins'][ip]['cap'] - pin['cap']
                    ib = con[ip]
                    if ib in nl.driver and sl.get(ib, 1e9) < 0.15 * a.worst:
                        dn, dp = nl.driver[ib]
                        dt, dcon = nl.cells[dn]
                        if lib.cells[dt]['seq'] and lib.cells[dt]['seq'][0] == 'latch':
                            continue
                        for ip2, pin2 in lib.cells[dt]['pins'].items():
                            if pin2['dir'] != 'output' and dcon.get(ip2) in a.slew:
                                ss = max(a.slew[dcon[ip2]])
                                worst = max(worst, delay(dt, ip2, dp, ss, a.cap[ib] + dc) - delay(dt, ip2, dp, ss, a.cap[ib]))
                            elif pin2['dir'] != 'output' and dcon.get(ip2) == nl.clk:
                                worst = max(worst, delay(dt, ip2, dp, clk_slew, a.cap[ib] + dc) - delay(dt, ip2, dp, clk_slew, a.cap[ib]))
                if gain > worst and gain > 0:
                    nl.cells[n] = (up, con)
                    changed += 1
        if not changed:
            break
    if best is None:
        best = {n: t for n, (t, _) in nl.cells.items()}
    for n, t in best.items():
        nl.cells[n] = (t, nl.cells[n][1])
    # area recovery: smaller drives where the slack is large, kept only if the period does not move
    bt = max(bt, T)
    for step in (0.35, 0.2, 0.1) + ((0.35, 0.2, 0.1, 0.06, 0.04) * 2 if ends else ()):
        a = STA(nl, lib, L, c_um, r_um, clk_slew, port_arr, port_slew, xo_wire=xo_wire, ends=ends)
        sl, keep = a.slacks(bt), {n: t for n, (t, _) in nl.cells.items()}
        for n, (t, con) in list(nl.cells.items()):
            c = lib.cells[t]
            outs = [con[p] for p, pin in c['pins'].items() if pin['dir'] == 'output' and p in con]
            if not outs or c['seq'] and c['seq'][0] == 'latch' or min(sl.get(b, 1e9) for b in outs) < step * bt:
                continue
            v = vcache.setdefault(t, _variants(lib, t, ex))
            k = [x for x, _ in v].index(int(t.rpartition('_')[2])) if t in [x for _, x in v] else 0
            if k > 0:
                nl.cells[n] = (v[k - 1][1], con)
        if STA(nl, lib, L, c_um, r_um, clk_slew, port_arr, port_slew, xo_wire=xo_wire, ends=ends).worst > bt + 1e-3:
            for n, t in keep.items():
                nl.cells[n] = (t, nl.cells[n][1])
    nl.area = nl_area(nl, lib)
    return bt
