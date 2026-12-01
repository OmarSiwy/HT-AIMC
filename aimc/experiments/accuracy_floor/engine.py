"""Compile a tile view's own event code (vamini AST) to C, so it runs at C speed on real data.

Why: vamini is a tree walker (2 ms per 16x4 vector); measuring the trained network needs 10^8 tile operations.
The transpiler is checked code for code, energy for energy against vamini on all 22 views (python3 engine.py),
and vamini's codes were matched to VerA on 22/22 views in phase 0. Nothing here re-models a view.

Mechanics
  - the view is parsed by vamini (macros expanded) and its initial_step and start bodies are emitted as C;
  - integers are int64 in expressions and wrapped to 32 bits on store, real -> integer rounds half away from zero,
    $rdist_normal / $rdist_uniform are the IEEE 1364 stream of sim/vrng.py, bit for bit;
  - a "shim" of lib/aimc_defs.vh (text substitution, asserted) replaces only the data macros: weights come from a
    table, the output LSB (YLSB) becomes a variable set per tile instance, NR and NC stay configurable.
"""
import ctypes, hashlib, math, os, re, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
AIMC = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(AIMC, 'sim'))
import vamini
from vamini import load, Exec, Node
import vrng

INC = [os.path.join(AIMC, d) for d in ('lib', 'arch', 'tb')]
WORK = os.path.join(HERE, 'work')
VDD = 0.8
FORMAT_Q = {'c01_tall_seg', 'c04_lora_border', 'd01_dig_tree'}   # sign-magnitude pins: code = value + 8
FORMAT_L = {'c03_log_ramp'}
SRC = os.environ.get('TILE_TB', os.path.join(AIMC, 'tb', 'tb_aimc_tile.va'))

# ---------------------------------------------------------------- shim of lib/aimc_defs.vh
def shim(nr=None, nc=4, full=True):
    """aimc_defs.vh with the data macros replaced (see header). Every replacement is asserted to hit once."""
    t = open(os.path.join(AIMC, 'lib', 'aimc_defs.vh')).read()
    def sub(pat, rep, n=1):
        nonlocal t
        t, k = re.subn(pat, rep, t, flags=re.M)
        assert k == n, (pat, k)
    sub(r'^`define NC    4  .*$', f'`define NC    {nc}')
    sub(r'^`define NR    16  .*$', '`define NR    16')
    sub(r'^`define NW    64  .*$', '`define NW    (`NR * `NC)')
    sub(r'^`define YLSB  4\.0.*$', '`define YLSB  (ylsb__)')
    sub(r'^`define YLSB  \(0\.625 \* sqrt\(`NR\) \* `ESCL\)', '`define YLSB  (ylsb__)')
    if not full:
        if nr:
            sub(r'^`define NR    16$', f'`define NR    {nr}')
            t = t.replace('`ifndef NR\n`define NR    64', f'`ifndef NR\n`define NR    {nr}')
        return t
    sub(r'^`define WMANT\(i, j, s\) \(\(`HC\(i, j, s\) % 15\) - 7\)', '`define WMANT(i, j, s) (mlw[(i) * `NC + (j)])')
    sub(r'^`define WEXP\(b, j, s\)  \(`HC.*$', '`define WEXP(b, j, s)  (0)')
    sub(r'^`define YLSB  \(0\.0078125 \* sqrt\(`NR\) \* `ESCL\)', '`define YLSB  (ylsb__)')
    sub(r'^`define WCODE\(i, j, s\) \(`HC\(i, j, s\) % 16\)', '`define WCODE(i, j, s) (mlw[(i) * `NC + (j)])')
    sub(r'^`define WCODE\(i, j, s\) \(\(\(\(i\) \* 7 .*$', '`define WCODE(i, j, s) (mlw[(i) * `NC + (j)])')
    sub(r'^`define VC\(r, i, s\)    \(\(`HC.*$', '`define VC(r, i, s)    (0)')
    sub(r'^`define UC\(j, r, s\)    \(\(`HC.*$', '`define UC(j, r, s)    (0)')
    if nr:
        sub(r'^`define NR    16$', f'`define NR    {nr}')
        t = t.replace('`ifndef NR\n`define NR    64', f'`ifndef NR\n`define NR    {nr}')
    return t

# ---------------------------------------------------------------- transpiler
FN = {'floor': 'floor', 'ceil': 'ceil', 'sqrt': 'sqrt', 'exp': 'exp', 'ln': 'log', 'log': 'log10', 'tanh': 'tanh',
      'sin': 'sin', 'cos': 'cos'}

class Trans:
    def __init__(self, m):
        self.m = m
        self.ex = None
        self.typ, self.size, self.lo, self.params = {}, {}, {}, []
        # Exec with default params gives array sizes and constant ranges
        E = object.__new__(Exec)
        E.env, E.typ, E.lo, E.m = {'inf': math.inf, 'ylsb__': 1.0}, {'ylsb__': False}, {}, m
        E.vdd, E.temp, E.now, E.seeds, E.nets, E.out = VDD, 300.15, 0.0, {}, None, []
        E.typ['inf'] = False
        self.E = E
        for d in m.decls.values():
            if d.typ.startswith('param'):
                self.params.append((d.name, d.typ == 'param_integer', d.default))
                self.typ[d.name] = d.typ == 'param_integer'
            elif d.typ in ('real', 'integer', 'genvar'):
                self.typ[d.name] = d.typ != 'real'
                if d.rng:
                    a = E.ev(d.rng[0])[0] if False else None
                    # sizes may depend on macros only (already expanded); evaluate with default params
                    lo = self._const(d.rng[0]); hi = self._const(d.rng[1])
                    a, b = int(min(lo, hi)), int(max(lo, hi))
                    self.size[d.name] = b - a + 1
                    self.lo[d.name] = a
        self.typ['ylsb__'] = False
        self.typ['inf'] = False
        self.typ['mlw'] = True

    def _const(self, e):
        # parameters in ranges do not occur; macros did expand. Evaluate with a default environment.
        if not hasattr(self, '_de'):
            ex = object.__new__(Exec)
            ex.env, ex.typ, ex.lo, ex.m = {'inf': math.inf}, {'inf': False}, {}, self.m
            ex.vdd, ex.temp, ex.now, ex.seeds, ex.nets, ex.out = VDD, 300.15, 0.0, {}, None, []
            for d in self.m.decls.values():
                if d.typ.startswith('param'):
                    ex.typ[d.name] = d.typ == 'param_integer'
            self._de = ex
        try:
            return self._de.ev(e)[0]
        except KeyError:
            # range expression uses a parameter: use its default (none do in these tiles)
            for n, i, dflt in self.params:
                self._de.env[n] = self._de.ev(dflt)[0]
            return self._de.ev(e)[0]

    # ---- expressions -> (C text, is_int)
    def e(self, x):
        k = x.kind
        if k == 'num':
            v, i = x.a
            return (f'{v}LL' if i else repr(float(v))), i
        if k == 'id':
            n = x.a[0]
            if n == 'inf':
                return 'INFINITY', False
            assert n in self.typ, f'undeclared {n}'
            return ('v_' + n), self.typ[n]
        if k == 'idx':
            n = x.a[0]
            i, _ = self.e(x.a[1])
            if n == 'mlw':
                return f'mlw[{i}]', True
            lo = self.lo.get(n, 0)
            return f'v_{n}[({i}) - {lo}]' if lo else f'v_{n}[{i}]', self.typ[n]
        if k == 'un':
            c, t = self.e(x.a[1])
            op = x.a[0]
            if op == '-':
                return f'(-({c}))', t
            if op == '+':
                return f'({c})', t
            if op == '!':
                return f'((long long)!({c}))', True
            if op == '~':
                return f'(~(long long)({c}))', True
        if k == '?':
            c, _ = self.e(x.a[0])
            a, ta = self.e(x.a[1])
            b, tb = self.e(x.a[2])
            if ta != tb:
                self.mixed = True
                return f'(({c}) ? (double)({a}) : (double)({b}))', False
            return f'(({c}) ? ({a}) : ({b}))', ta
        if k == 'bin':
            op = x.a[0]
            a, ta = self.e(x.a[1])
            b, tb = self.e(x.a[2])
            if op in ('&&', '||'):
                return f'((long long)(({a}) {op} ({b})))', True
            if op in ('+', '-', '*'):
                return f'(({a}) {op} ({b}))', ta and tb
            if op == '/':
                if ta and tb:
                    return f'(({a}) / ({b}))', True
                return f'((double)({a}) / (double)({b}))', False
            if op == '%':
                return f'(((long long)({a})) % ((long long)({b})))', True
            if op == '**':
                return f'pow((double)({a}), (double)({b}))', False
            if op in ('<<', '>>', '&', '|', '^'):
                return f'(((long long)({a})) {op} ((long long)({b})))', True
            return f'((long long)(({a}) {op} ({b})))', True
        if k == 'call':
            f, args = x.a
            if f == '$rdist_normal':
                s = self.lv(args[0])
                return f'rnormal(&{s}, {self.d(args[1])}, {self.d(args[2])})', False
            if f == '$rdist_uniform':
                s = self.lv(args[0])
                return f'runiform(&{s}, {self.d(args[1])}, {self.d(args[2])})', False
            if f == '$abstime':
                return 't_now', False
            if f == '$temperature':
                return 't_temp', False
            if f == 'V':
                assert len(args) == 2 and args[0].a[0] == 'vdd' and args[1].a[0] == 'vss', x
                return 't_vdd', False
            vs = [self.e(a) for a in args]
            if f in ('max', 'min'):
                t = all(v[1] for v in vs)
                acc = vs[0][0] if t else f'(double)({vs[0][0]})'
                for v in vs[1:]:
                    vv = v[0] if t else f'(double)({v[0]})'
                    acc = f'({"mx" if t else "dmx"}({acc}, {vv}))' if f == 'max' else f'({"mn" if t else "dmn"}({acc}, {vv}))'
                return acc, t
            if f == 'abs':
                c, t = vs[0]
                return (f'ab({c})' if t else f'fabs({c})'), t
            if f == 'pow':
                return f'pow((double)({vs[0][0]}), (double)({vs[1][0]}))', False
            if f in FN:
                return f'{FN[f]}((double)({vs[0][0]}))', False
            raise NotImplementedError(f)
        raise NotImplementedError(k)

    def d(self, x):
        c, t = self.e(x)
        return f'(double)({c})'

    def lv(self, x):
        return 'v_' + x.a[0] if x.kind == 'id' else self.e(x)[0]

    # ---- statements
    def s(self, s, out, ind='  '):
        k = s.kind
        if k == 'block':
            for x in s.a[0]:
                self.s(x, out, ind)
        elif k == 'assign':
            n, idx = s.a[0], s.a[1]
            c, t = self.e(s.a[2])
            if self.typ[n]:
                val = f'w32((long long)({c}))' if t else f'w32(rnd({c}))'
            else:
                val = f'(double)({c})'
            if idx is None:
                tgt = f'v_{n}'
            else:
                i, _ = self.e(idx)
                lo = self.lo.get(n, 0)
                tgt = f'v_{n}[({i}) - {lo}]' if lo else f'v_{n}[{i}]'
            out.append(f'{ind}{tgt} = {val};')
        elif k == 'if':
            c, _ = self.e(s.a[0])
            out.append(f'{ind}if ({c}) {{')
            self.s(s.a[1], out, ind + '  ')
            if s.a[2]:
                out.append(f'{ind}}} else {{')
                self.s(s.a[2], out, ind + '  ')
            out.append(f'{ind}}}')
        elif k == 'for':
            self.s(s.a[0], out, ind)
            c, _ = self.e(s.a[1])
            out.append(f'{ind}while ({c}) {{')
            self.s(s.a[3], out, ind + '  ')
            self.s(s.a[2], out, ind + '  ')
            out.append(f'{ind}}}')
        elif k in ('task', 'nop', 'contrib', 'event'):
            pass
        else:
            raise NotImplementedError(k)

    def generate(self):
        m = self.m
        ini = Exec.events(_X(m), lambda ev: any(x.kind == 'id' and x.a[0] == 'initial_step' for x in ev))
        sta = Exec.events(_X(m), lambda ev: any(x.kind == 'call' and x.a[0] == 'cross' and
                                                'start' in vamini._ids(x.a[1][0]) for x in ev))
        assert len(sta) == 1
        L = ['#include <math.h>', '#include <stdint.h>', '#include <string.h>',
             'static int64_t w32(int64_t x){x&=0xFFFFFFFFLL; return (x&0x80000000LL)?x-(1LL<<32):x;}',
             'static int64_t rnd(double v){return v>=0?(int64_t)floor(v+0.5):-(int64_t)floor(-v+0.5);}',
             'static inline int64_t mx(int64_t a,int64_t b){return a>b?a:b;}',
             'static inline int64_t mn(int64_t a,int64_t b){return a<b?a:b;}',
             'static inline double dmx(double a,double b){return a>b?a:b;}',
             'static inline double dmn(double a,double b){return a<b?a:b;}',
             'static inline int64_t ab(int64_t a){return a<0?-a:a;}']
        L += [RNG]
        L.append('static const int *mlw = 0; static double v_ylsb__ = 1.0, t_now = 0, t_temp = 300.15, t_vdd = 0.8;')
        decl = ['static double pd_over[%d]; static int pd_has[%d];' % (len(self.params) + 1, len(self.params) + 1)]
        for n, isint, _ in self.params:
            L.append(f'static {"int64_t" if isint else "double"} v_{n};')
        for n, d in self.m.decls.items():
            if d.typ in ('real', 'integer', 'genvar') and n not in ('V',):
                ct = 'double' if d.typ == 'real' else 'int64_t'
                L.append(f'static {ct} v_{n}[{self.size[n]}];' if n in self.size else f'static {ct} v_{n};')
        L += decl
        L.append('static void init_params(void) {')
        for k, (n, isint, dflt) in enumerate(self.params):
            c, t = self.e(dflt)
            if isint:
                v = f'({c})' if t else f'(int64_t)rnd({c})'
            else:
                v = f'(double)({c})'
            L.append(f'  v_{n} = pd_has[{k}] ? {"(int64_t)rnd(pd_over[%d])" % k if isint else "pd_over[%d]" % k} : {v};')
        L.append('}')
        L.append('void tile_reset(long long seed, double temp, double ylsb, double vdd, const int *w, const double *ov, const int *hv) {')
        L.append('  mlw = w; v_ylsb__ = ylsb; t_temp = temp; t_vdd = vdd; memcpy(pd_over, ov, sizeof pd_over); memcpy(pd_has, hv, sizeof pd_has);')
        L.append('  init_params(); v_seed = seed;')
        for n, d in self.m.decls.items():
            if d.typ in ('real', 'integer', 'genvar'):
                if n in self.size:
                    L.append(f'  memset(v_{n}, 0, sizeof v_{n});')
                else:
                    L.append(f'  v_{n} = 0;')
        out = []
        for b in ini:
            self.s(b, out, '  ')
        L += out + ['}']
        out = []
        self.s(sta[0], out, '  ')
        L.append('static void do_start(void) {')
        L += out + ['}']
        L.append('void tile_reseed(long long sd) { v_s = w32(sd); }')
        L.append('void tile_run(int n, const int *x, int nr, int nc, double tbase, int *code, double *stat) {')
        L.append('  for (int k = 0; k < n; k++) { for (int i = 0; i < nr; i++) v_vx[i] = t_vdd * x[k*nr+i] / 15.0;')
        L.append('    v_fq_cnt = 0; t_now = tbase + k * 1e-6; do_start();')
        L.append('    for (int j = 0; j < nc; j++) code[k*nc+j] = (int)v_code[j];')
        L.append('    stat[0] += v_t_iss; stat[1] += v_e_op; stat[2] = v_t_lat; if (v_t_iss > stat[3]) stat[3] = v_t_iss; }')
        L.append('}')
        return '\n'.join(L)

class _X:     # enough of Exec for events()
    def __init__(self, m):
        self.m = m
    walk = None

RNG = r'''
static double runiform(int64_t *sv, double start, double end) {
  static const double d = 0.00000011920928955078125;
  int64_t s = w32(*sv); if (s == 0) s = 259341593;
  double a, b; if (start >= end) { a = 0.0; b = 2147483647.0; } else { a = start; b = end; }
  s = w32(69069 * s + 1);
  uint32_t st = (uint32_t)((s & 0xFFFFFFFFLL) >> 9) | 0x3F800000u; float f; memcpy(&f, &st, 4);
  double c = (double)f; c = c + c * d; *sv = s; return (b - a) * (c - 1.0) + a;
}
static double rnormal(int64_t *sv, double mean, double dev) {
  double s = 1.0, v1 = 0;
  while (s >= 1.0 || s == 0.0) { v1 = runiform(sv, -1, 1); double v2 = runiform(sv, -1, 1); s = v1*v1 + v2*v2; }
  return v1 * sqrt((-2.0 * log(s)) / s) * dev + mean;
}
'''

_cache = {}
class Tile:
    """One compiled view build. shim=True: weights/YLSB come from a table (data format of the floor)."""
    def __init__(self, arch, ideal=False, defs=None, shimmed=False, nr=None, nc=4, extra_defs=None, full=True):
        d = {'ARCH_' + arch.upper(): '1'}
        if ideal:
            d['AIMC_IDEAL'] = '1'
        if defs:
            d.update({k: str(v) for k, v in defs.items()})
        inc = list(INC)
        if shimmed:
            key = hashlib.sha1(repr(('shim', nr, nc, full)).encode()).hexdigest()[:8]
            wd = os.path.join(WORK, 'shim_' + key)
            os.makedirs(wd, exist_ok=True)
            f = os.path.join(wd, 'aimc_defs.vh')
            txt = shim(nr, nc, full)
            if not (os.path.exists(f) and open(f).read() == txt):
                open(f, 'w').write(txt)
            inc = [wd] + INC
            if nr:
                d['NR'] = str(nr)
        self.arch, self.ideal = arch, ideal
        mods, macros = load(SRC, inc, d)
        self.m = mods['aimc_tile']
        self.NR = int(self._mac(macros, 'NR'))
        self.NC = nc if shimmed else int(self._mac(macros, 'NC'))
        self.tr = Trans(self.m)
        src = self.tr.generate()
        h = hashlib.sha1(src.encode()).hexdigest()[:16]
        os.makedirs(os.path.join(WORK, 'c'), exist_ok=True)
        so = os.path.join(WORK, 'c', f'{arch}_{h}.so')
        if not os.path.exists(so):
            cf = so[:-3] + f'.{os.getpid()}.c'
            open(cf, 'w').write(src)
            tmp = so[:-3] + f'.{os.getpid()}.so'
            subprocess.run(['gcc', '-O2', '-shared', '-fPIC', '-o', tmp, cf, '-lm'], check=True)
            os.replace(tmp, so)
            os.remove(cf)
        self.lib = ctypes.CDLL(so)
        self.pn = [p[0] for p in self.tr.params]
        self.pdef = self._defaults()

    def _mac(self, macros, name):
        from vamini import Parser, lex, _expand, Module, Decl
        ex = object.__new__(Exec)
        ex.env, ex.typ, ex.lo, ex.m = {}, {}, {}, None
        ex.vdd, ex.temp, ex.now, ex.seeds, ex.nets, ex.out = VDD, 300.15, 0.0, {}, None, []
        return ex.ev(Parser(lex(_expand('`' + name, macros))).expr())[0]

    def _defaults(self):
        return None

    def typ_defaults(self):
        """Default parameter values of this view at its shipped build (no shim), as vamini evaluates them."""
        mods, _ = load(SRC, INC, {'ARCH_' + self.arch.upper(): '1', **({'AIMC_IDEAL': '1'} if self.ideal else {})})
        m = mods['aimc_tile']
        ex = Exec(m)
        return {d.name: ex.env[d.name] for d in m.decls.values() if d.typ.startswith('param')}

    def reset(self, seed, temp=300.15, ylsb=1.0, vdd=VDD, w=None, params=None):
        n = len(self.pn)
        self.ov = (ctypes.c_double * (n + 1))()
        self.hv = (ctypes.c_int * (n + 1))()
        self.check(params or {})
        for k, v in (params or {}).items():
            i = self.pn.index(k)
            self.ov[i], self.hv[i] = float(v), 1
        self.w = None if w is None else np.ascontiguousarray(np.asarray(w, dtype=np.int32))
        pw = self.w.ctypes.data_as(ctypes.POINTER(ctypes.c_int)) if self.w is not None else None
        self.lib.tile_reset(ctypes.c_longlong(seed), ctypes.c_double(temp), ctypes.c_double(ylsb), ctypes.c_double(vdd),
                            pw, self.ov, self.hv)
        self.stat = np.zeros(4)

    def ranges(self):
        """{parameter: (low, low is closed, high, high is closed)} from the declarations of the unshimmed view. Values as vamini evaluates them."""
        if not hasattr(self, '_rng'):
            mods, _ = load(SRC, INC, {'ARCH_' + self.arch.upper(): '1'})
            m = mods['aimc_tile']
            ex = Exec(m)
            val = lambda n: (-math.inf if n.kind == 'un' else math.inf) if n.kind == 'un' or (n.kind == 'id' and n.a[0] == 'inf') else float(ex.ev(n)[0])
            self._rng = {d.name: (val(d.frm[1]) if d.frm else -math.inf, d.frm[0] == '[' if d.frm else True,
                                  val(d.frm[2]) if d.frm else math.inf, d.frm[3] == ']' if d.frm else True)
                         for d in m.decls.values() if d.typ.startswith('param')}
        return self._rng

    def check(self, params):
        """The `from` ranges of the view, enforced as vamini does (the C code itself does not), plus structural divisibility by NR."""
        r = self.ranges() if params else {}
        for k, v in params.items():
            if k not in self.pn:
                raise ValueError(f'{self.arch}: no parameter {k}')
            lo, cl, hi, ch = r.get(k, (-math.inf, True, math.inf, True))
            if not ((v >= lo if cl else v > lo) and (v <= hi if ch else v < hi)):
                raise ValueError(f'{self.arch}: parameter {k} = {v} outside its from range')
            if k in ('n_st', 'n_grp', 'n_avg') and k != 'n_avg' and self.NR % int(v):
                raise ValueError(f'{self.arch}: {k} = {v} does not divide NR = {self.NR}; rows would be dropped')

    def reseed(self, sd):
        self.lib.tile_reseed(ctypes.c_longlong(sd))

    def run(self, x, tbase=1e-9):
        """x: (n, NR) pin codes 0..15. Returns (n, NC) codes; updates self.stat = [sum t_iss, sum e_op, t_lat, max t_iss]."""
        x = np.ascontiguousarray(np.asarray(x, dtype=np.int32))
        n = x.shape[0]
        out = np.zeros((n, self.NC), dtype=np.int32)
        pi = ctypes.POINTER(ctypes.c_int)
        self.lib.tile_run(ctypes.c_int(n), x.ctypes.data_as(pi), ctypes.c_int(x.shape[1]), ctypes.c_int(self.NC),
                          ctypes.c_double(tbase), out.ctypes.data_as(pi), self.stat.ctypes.data_as(ctypes.POINTER(ctypes.c_double)))
        return out

# ---------------------------------------------------------------- check: transpiled C == vamini, code for code
def check(views=None, verbose=True):
    """Transpiled code against sim/vamini.py on every view: codes, t_iss and e_op, 2 seeds x 2 parameter sets x 12 vectors."""
    from run_mirror import ARCHS
    from run_codesign import MEval
    bad = 0
    arch_list = views or ARCHS + ['c01_tall_seg', 'c03_log_ramp', 'c04_lora_border', 'd01_dig_tree']
    for a in arch_list:
        d = {'ARCH_' + a.upper(): '1'}
        mods, macros = load(SRC, INC, d)
        me = MEval(macros)
        xc = me.fn('`XCODE(a_, b_, c_)')
        t = Tile(a)
        nrm = t.m.name
        for seed in (11, 18):
            for params in ({}, {'nbit': 7, 'e_dac': 9e-15} if any(n == 'nbit' for n in t.pn) and 'e_dac' in t.pn else {}):
                ex = Exec(t.m, params=dict(params, seed=seed), vdd=VDD)
                ex.initial()
                NR = t.NR
                xs = np.array([[xc(i, k, 1) for i in range(NR)] for k in range(12)])
                exp = []
                for k in range(12):
                    ex.env['vx'] = [VDD * int(v) / 15.0 for v in xs[k]]
                    ex.env['fq_cnt'] = 0
                    ex.start(1e-9 + k * 1e-6)
                    exp.append(([min(max(int(c), -2**31), 2**31 - 1) for c in ex.env['code']], ex.env['t_iss'], ex.env['e_op']))
                # run the same vectors through the C build, one vector at a time (keeps t_now equal to the mirror)
                t.reset(seed, params=params)
                got = []
                for k in range(12):
                    s0 = t.stat.copy()
                    code = t.run(xs[k:k + 1], tbase=1e-9 + k * 1e-6)
                    d_ = t.stat - s0
                    got.append((list(code[0]), d_[0], d_[1]))
                ok = all(g[0] == list(e[0]) and abs(g[1] - e[1]) <= 1e-12 * abs(e[1]) and
                         abs(g[2] - e[2]) <= 1e-9 * abs(e[2]) for g, e in zip(got, exp))
                if not ok:
                    bad += 1
                    print('MISMATCH', a, seed, params, [(g[0][:2], e[0][:2]) for g, e in zip(got, exp) if g[0] != list(e[0])][:3])
        if verbose:
            print(f'{a:18s} NR={t.NR:3d} params={len(t.pn)} mixed?:{getattr(t.tr, "mixed", False)}')
    print('bad', bad)
    return bad

if __name__ == '__main__':
    raise SystemExit(check(sys.argv[1:] or None))
