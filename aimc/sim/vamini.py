"""vamini: a small Verilog-A front end for the aimc_tile library.

What it does, in place of VerA where VerA is not available:
  1. Preprocess: `include (with -I paths), `define with arguments, `ifdef / `elsif / `else.
  2. Parse every module: ports, disciplines, parameters with `from` ranges, real /
     integer / genvar declarations (with arrays), instances, and the analog block.
  3. Lint rules VerA enforces (cited LRM clauses):
       - every identifier is declared                                   (LRM 3)
       - no analog operator inside an event body                        (LRM 4.5.15)
       - no analog operator in a non-genvar for loop                    (LRM 4.5.15, 5.9)
       - bus access V(b[i]) only with a genvar index                    (LRM 4.4, E0352)
       - no contribution inside an event or a run-time if               (LRM 5.10, 5.6)
       - every parameter has a `from` range                             (style guide)
  4. Execute the discrete half: run @(initial_step) bodies, then the
     @(cross(V(start ...))) body, with Verilog integer / real semantics and the
     IEEE 1364 random stream. The continuous half (contributions, transition)
     is parsed and linted, not simulated.
"""
import math, os, re, sys
from vrng import Seed, normal, uniform

# ----------------------------------------------------------------------------- preprocess
CONSTS = {  # LRM Annex D constants.vams (values used by VerA's built-in copy may differ in the last digit)
    'P_Q': '1.602176634e-19', 'P_K': '1.380649e-23', 'P_EPS0': '8.8541878128e-12',
    'M_PI': '3.14159265358979323846', 'M_TWO_PI': '6.28318530717958647693',
}

class PPError(Exception):
    pass

def preprocess(path, incdirs, defines):
    macros = {k: ([], v) for k, v in defines.items()}
    for k, v in CONSTS.items():
        macros[k] = ([], v)
    out = []
    _pp_file(path, incdirs, macros, out, depth=0)
    return '\n'.join(out), macros

def _find(name, incdirs, here):
    for d in [here] + incdirs:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    if name in ('disciplines.vams', 'constants.vams'):
        return None  # built in
    raise PPError(f'include not found: {name}')

def _strip_comments(text):
    text = re.sub(r'/\*.*?\*/', ' ', text, flags=re.S)
    res = []
    for line in text.split('\n'):
        # remove // comments that are not inside strings
        q = False
        for i, ch in enumerate(line):
            if ch == '"':
                q = not q
            if not q and line.startswith('//', i):
                line = line[:i]
                break
        res.append(line)
    return '\n'.join(res)

def _expand(line, macros, depth=0):
    if depth > 50:
        raise PPError('macro recursion')
    out = ''
    i = 0
    while i < len(line):
        if line[i] == '"':
            j = line.index('"', i + 1)
            out += line[i:j + 1]
            i = j + 1
            continue
        if line[i] == '`':
            m = re.match(r'`([A-Za-z_]\w*)', line[i:])
            name = m.group(1)
            if name not in macros:
                raise PPError(f'undefined macro `{name}')
            args, body = macros[name]
            i += len(m.group(0))
            if args:
                # parse (a, b, ...) honouring nesting
                while line[i] == ' ':
                    i += 1
                assert line[i] == '(', f'macro {name} needs arguments'
                depth_p, j, cur, vals = 0, i + 1, '', []
                inq = False
                while True:
                    ch = line[j]
                    if ch == '"':
                        inq = not inq
                    if inq:
                        cur += ch
                        j += 1
                        continue
                    if ch == '(' :
                        depth_p += 1
                    if ch == ')':
                        if depth_p == 0:
                            vals.append(cur)
                            break
                        depth_p -= 1
                    if ch == ',' and depth_p == 0:
                        vals.append(cur)
                        cur = ''
                    else:
                        cur += ch
                    j += 1
                i = j + 1
                if len(vals) != len(args):
                    raise PPError(f'macro {name}: {len(vals)} args, want {len(args)}')
                # all formal arguments are replaced in one pass (LRM 10.3: textual
                # substitution of the actuals, never re-scanned for other formals)
                sub = {a: v.strip() for a, v in zip(args, vals)}
                b = re.sub(r'\b(%s)\b' % '|'.join(re.escape(a) for a in args),
                           lambda mo: sub[mo.group(1)], body)
                out += _expand(b, macros, depth + 1)
            else:
                out += _expand(body, macros, depth + 1)
            continue
        out += line[i]
        i += 1
    return out

def _pp_file(path, incdirs, macros, out, depth):
    if depth > 20:
        raise PPError('include depth')
    here = os.path.dirname(path)
    text = _strip_comments(open(path).read())
    lines = text.split('\n')
    # join backslash continuations
    joined, buf = [], ''
    for ln in lines:
        if ln.rstrip().endswith('\\'):
            buf += ln.rstrip()[:-1] + ' '
        else:
            joined.append(buf + ln)
            buf = ''
    stack = []  # (active, taken)
    def active():
        return all(a for a, _ in stack)
    for ln in joined:
        s = ln.strip()
        m = re.match(r'`(ifdef|ifndef|elsif|else|endif|define|include|undef)\b\s*(.*)', s)
        if m:
            kw, rest = m.group(1), m.group(2)
            if kw in ('ifdef', 'ifndef'):
                c = (rest.split()[0] in macros)
                c = c if kw == 'ifdef' else not c
                stack.append((c, c))
            elif kw == 'elsif':
                a, taken = stack.pop()
                c = (not taken) and (rest.split()[0] in macros)
                stack.append((c, taken or c))
            elif kw == 'else':
                a, taken = stack.pop()
                stack.append((not taken, True))
            elif kw == 'endif':
                stack.pop()
            elif not active():
                continue
            elif kw == 'define':
                mm = re.match(r'([A-Za-z_]\w*)(\(([^)]*)\))?\s*(.*)', rest)
                name, args, body = mm.group(1), mm.group(3), mm.group(4)
                macros[name] = ([a.strip() for a in args.split(',')] if args else [], body.strip())
            elif kw == 'undef':
                macros.pop(rest.split()[0], None)
            elif kw == 'include':
                fn = re.match(r'"([^"]+)"', rest).group(1)
                p = _find(fn, incdirs, here)
                if p:
                    _pp_file(p, incdirs, macros, out, depth + 1)
            continue
        if active():
            out.append(_expand(ln, macros))
    if stack:
        raise PPError(f'unterminated `ifdef in {path}')

# ----------------------------------------------------------------------------- lexer
SCALE = {'T': 1e12, 'G': 1e9, 'M': 1e6, 'K': 1e3, 'k': 1e3, 'm': 1e-3, 'u': 1e-6,
         'n': 1e-9, 'p': 1e-12, 'f': 1e-15, 'a': 1e-18}
TOK = re.compile(r'''
   (?P<ws>\s+)
 | (?P<num>\d+\.?\d*(?:[eE][+-]?\d+)?[TGMKkmunpfa]?(?![A-Za-z_])|\.\d+(?:[eE][+-]?\d+)?)
 | (?P<str>"[^"]*")
 | (?P<id>\$?[A-Za-z_][\w$]*)
 | (?P<op><\+|<=|>=|==|!=|&&|\|\||<<|>>|\*\*|[-+*/%<>!~&|^?:,;()\[\]{}@#.=])
''', re.X)

class Tok:
    def __init__(self, kind, val, line):
        self.k, self.v, self.line = kind, val, line
    def __repr__(self):
        return f'{self.k}:{self.v}'

def lex(text):
    toks, pos, line = [], 0, 1
    while pos < len(text):
        m = TOK.match(text, pos)
        if not m:
            raise SyntaxError(f'line {line}: bad character {text[pos]!r}')
        k = m.lastgroup
        v = m.group(k)
        if k != 'ws':
            toks.append(Tok(k, v, line))
        line += v.count('\n')
        pos = m.end()
    toks.append(Tok('eof', '', line))
    return toks

def num_value(s):
    if s[-1] in SCALE and not s[-1].isdigit():
        return float(s[:-1]) * SCALE[s[-1]], False
    if re.fullmatch(r'\d+', s):
        return int(s), True
    return float(s), False

# ----------------------------------------------------------------------------- parser
ANALOG_OPS = {'ddt', 'idt', 'transition', 'absdelay', 'slew', 'laplace_nd', 'laplace_zp',
              'zi_nd', 'cross', 'above', 'timer', 'white_noise', 'flicker_noise', 'last_crossing'}
FUNCS = {'floor', 'ceil', 'max', 'min', 'pow', 'sqrt', 'exp', 'ln', 'log', 'abs', 'tanh',
         'sin', 'cos', 'V', 'I', '$rdist_normal', '$rdist_uniform', '$abstime', '$temperature',
         '$strobe', '$display', '$vt'} | ANALOG_OPS

class Node:
    def __init__(self, kind, *a, line=0):
        self.kind, self.a, self.line = kind, a, line
    def __repr__(self):
        return f'{self.kind}{self.a}'

class Parser:
    def __init__(self, toks):
        self.t, self.i = toks, 0
    def peek(self, o=0):
        return self.t[self.i + o]
    def next(self):
        tk = self.t[self.i]
        self.i += 1
        return tk
    def accept(self, v):
        if self.peek().v == v:
            return self.next()
        return None
    def expect(self, v):
        tk = self.next()
        if tk.v != v:
            raise SyntaxError(f'line {tk.line}: expected {v!r}, got {tk.v!r}')
        return tk

    # expressions --------------------------------------------------------------
    PREC = [('||',), ('&&',), ('|',), ('^',), ('&',), ('==', '!='), ('<', '<=', '>', '>='),
            ('<<', '>>'), ('+', '-'), ('*', '/', '%'), ('**',)]
    def expr(self):
        c = self.binop(0)
        if self.accept('?'):
            a = self.expr()
            self.expect(':')
            b = self.expr()
            return Node('?', c, a, b, line=c.line)
        return c
    def binop(self, lvl):
        if lvl == len(self.PREC):
            return self.unary()
        lhs = self.binop(lvl + 1)
        while self.peek().k == 'op' and self.peek().v in self.PREC[lvl]:
            op = self.next().v
            rhs = self.binop(lvl + 1)
            lhs = Node('bin', op, lhs, rhs, line=lhs.line)
        return lhs
    def unary(self):
        tk = self.peek()
        if tk.k == 'op' and tk.v in ('-', '+', '!', '~'):
            self.next()
            return Node('un', tk.v, self.unary(), line=tk.line)
        return self.primary()
    def primary(self):
        tk = self.next()
        if tk.k == 'num':
            v, isint = num_value(tk.v)
            return Node('num', v, isint, line=tk.line)
        if tk.k == 'str':
            return Node('str', tk.v[1:-1], line=tk.line)
        if tk.v == '(':
            e = self.expr()
            self.expect(')')
            return e
        if tk.k == 'id':
            if self.accept('('):
                args = []
                if not self.accept(')'):
                    while True:
                        args.append(self.expr())
                        if self.accept(')'):
                            break
                        self.expect(',')
                return Node('call', tk.v, args, line=tk.line)
            if tk.v.startswith('$'):
                return Node('call', tk.v, [], line=tk.line)   # $abstime, $temperature
            if self.accept('['):
                idx = self.expr()
                self.expect(']')
                return Node('idx', tk.v, idx, line=tk.line)
            return Node('id', tk.v, line=tk.line)
        raise SyntaxError(f'line {tk.line}: unexpected {tk.v!r}')

    # statements ----------------------------------------------------------------
    def stmt(self):
        tk = self.peek()
        if tk.v == 'begin':
            self.next()
            body = []
            while not self.accept('end'):
                body.append(self.stmt())
            return Node('block', body, line=tk.line)
        if tk.v == '@':
            self.next()
            self.expect('(')
            ev = self.event()
            self.expect(')')
            return Node('event', ev, self.stmt(), line=tk.line)
        if tk.v == 'if':
            self.next()
            self.expect('(')
            c = self.expr()
            self.expect(')')
            a = self.stmt()
            b = self.stmt() if self.accept('else') else None
            return Node('if', c, a, b, line=tk.line)
        if tk.v == 'for':
            self.next()
            self.expect('(')
            init = self.assign()
            self.expect(';')
            cond = self.expr()
            self.expect(';')
            step = self.assign()
            self.expect(')')
            return Node('for', init, cond, step, self.stmt(), line=tk.line)
        if tk.v == ';':
            self.next()
            return Node('nop', line=tk.line)
        if tk.k == 'id' and tk.v.startswith('$'):
            e = self.primary()
            self.expect(';')
            return Node('task', e, line=tk.line)
        # contribution or assignment
        if tk.k == 'id' and self.peek(1).v == '(' and tk.v in ('V', 'I'):
            lhs = self.primary()
            self.expect('<+')
            rhs = self.expr()
            self.expect(';')
            return Node('contrib', lhs, rhs, line=tk.line)
        a = self.assign()
        self.expect(';')
        return a
    def assign(self):
        tk = self.next()
        if tk.k != 'id':
            raise SyntaxError(f'line {tk.line}: expected a variable, got {tk.v!r}')
        idx = None
        if self.accept('['):
            idx = self.expr()
            self.expect(']')
        self.expect('=')
        return Node('assign', tk.v, idx, self.expr(), line=tk.line)
    def event(self):
        evs = [self.expr()]
        while self.accept('or'):
            evs.append(self.expr())
        return evs

# ----------------------------------------------------------------------------- module model
class Decl:
    def __init__(self, name, typ, rng=None, default=None, frm=None, line=0):
        self.name, self.typ, self.rng, self.default, self.frm, self.line = name, typ, rng, default, frm, line

class Module:
    def __init__(self, name):
        self.name, self.ports, self.decls, self.analog, self.instances = name, [], {}, None, []
        self.iparams = {}

def parse_design(text):
    toks = lex(text)
    p = Parser(toks)
    mods = {}
    while p.peek().k != 'eof':
        tk = p.next()
        if tk.v != 'module':
            raise SyntaxError(f'line {tk.line}: expected module, got {tk.v!r}')
        m = Module(p.next().v)
        if p.accept('('):
            while not p.accept(')'):
                t = p.next()
                if t.k == 'id':
                    m.ports.append(t.v)
        p.expect(';')
        parse_body(p, m)
        mods[m.name] = m
    return mods

TYPES = ('real', 'integer', 'genvar')
def parse_body(p, m):
    while True:
        tk = p.peek()
        if tk.v == 'endmodule':
            p.next()
            return
        if tk.v in ('input', 'output', 'inout', 'electrical'):
            p.next()
            rng = None
            if p.accept('['):
                lo = p.expr(); p.expect(':'); hi = p.expr(); p.expect(']')
                rng = (lo, hi)
            while True:
                n = p.next().v
                d = m.decls.get(n)
                if d is None:
                    m.decls[n] = Decl(n, 'net', rng, line=tk.line)
                elif rng and not d.rng:
                    d.rng = rng
                if not p.accept(','):
                    break
            p.expect(';')
            continue
        if tk.v == 'parameter':
            p.next()
            typ = 'real'
            if p.peek().v in ('real', 'integer'):
                typ = p.next().v
            while True:
                n = p.next().v
                p.expect('=')
                dflt = p.expr()
                frm = None
                if p.accept('from'):
                    lb = p.next().v
                    lo = p.expr(); p.expect(':'); hi = p.expr()
                    rb = p.next().v
                    if lb not in '[(' or rb not in '])':
                        raise SyntaxError(f'line {tk.line}: bad from range on {n}')
                    frm = (lb, lo, hi, rb)
                m.decls[n] = Decl(n, 'param_' + typ, None, dflt, frm, line=tk.line)
                if not p.accept(','):
                    break
            p.expect(';')
            continue
        if tk.v in TYPES:
            p.next()
            while True:
                n = p.next().v
                rng = None
                if p.accept('['):
                    lo = p.expr(); p.expect(':'); hi = p.expr(); p.expect(']')
                    rng = (lo, hi)
                m.decls[n] = Decl(n, tk.v, rng, line=tk.line)
                if not p.accept(','):
                    break
            p.expect(';')
            continue
        if tk.v == 'analog':
            p.next()
            m.analog = p.stmt()
            continue
        if tk.k == 'id':  # instance: modname [#(...)] inst ( .a(b), ... );
            mod = p.next().v
            prm = {}
            if p.accept('#'):                      # parameter overrides: #(.name(expr), ...)
                p.expect('(')
                while not p.accept(')'):
                    p.expect('.')
                    pn = p.next().v
                    p.expect('(')
                    prm[pn] = p.expr()
                    p.expect(')')
                    p.accept(',')
            inst = p.next().v
            p.expect('(')
            conns = {}
            while not p.accept(')'):
                if p.accept('.'):
                    port = p.next().v
                    p.expect('(')
                    net = p.next().v
                    p.expect(')')
                    conns[port] = net
                else:
                    p.next()
            p.expect(';')
            m.instances.append((mod, inst, conns, tk.line))
            m.iparams[inst] = prm
            continue
        raise SyntaxError(f'line {tk.line}: unexpected {tk.v!r} in module {m.name}')

# ----------------------------------------------------------------------------- lint
def lint(m, mods):
    errs = []
    names = set(m.decls) | {'or'}
    for d in m.decls.values():
        if d.typ.startswith('param') and d.frm is None:
            errs.append(f'{m.name}:{d.line}: parameter {d.name} has no from range')
    def walk_expr(e, ctx):
        if e is None:
            return
        k = e.kind
        if k == 'id':
            if e.a[0] not in names:
                errs.append(f'{m.name}:{e.line}: undeclared identifier {e.a[0]}')
        elif k == 'idx':
            if e.a[0] not in names:
                errs.append(f'{m.name}:{e.line}: undeclared array {e.a[0]}')
            walk_expr(e.a[1], ctx)
        elif k == 'call':
            f, args = e.a
            if f not in FUNCS:
                errs.append(f'{m.name}:{e.line}: unknown function {f}')
            if f in ANALOG_OPS:
                if ctx['event']:
                    errs.append(f'{m.name}:{e.line}: analog operator {f} inside an event body (LRM 4.5.15)')
                if ctx['rtloop']:
                    errs.append(f'{m.name}:{e.line}: analog operator {f} in a non-genvar loop (LRM 4.5.15)')
            if f in ('V', 'I'):
                for a in args:
                    if a.kind == 'idx':
                        ix = a.a[1]
                        ids = _ids(ix)
                        bad = [n for n in ids if m.decls.get(n) and m.decls[n].typ != 'genvar'
                               and not m.decls[n].typ.startswith('param')]
                        if bad:
                            errs.append(f'{m.name}:{e.line}: bus access with variable index {bad} (LRM 4.4, E0352)')
                    elif a.kind == 'id' and a.a[0] not in names:
                        errs.append(f'{m.name}:{e.line}: undeclared net {a.a[0]}')
                    if a.kind == 'idx' and a.a[0] not in names:
                        errs.append(f'{m.name}:{e.line}: undeclared net {a.a[0]}')
            else:
                for a in args:
                    walk_expr(a, ctx)
        elif k in ('bin',):
            walk_expr(e.a[1], ctx); walk_expr(e.a[2], ctx)
        elif k == 'un':
            walk_expr(e.a[1], ctx)
        elif k == '?':
            for x in e.a:
                walk_expr(x, ctx)
    def walk(s, ctx):
        k = s.kind
        if k == 'block':
            for x in s.a[0]:
                walk(x, ctx)
        elif k == 'event':
            for ev in s.a[0]:
                if ev.kind == 'call':
                    for a in ev.a[1]:
                        walk_expr(a, dict(ctx, event=False))
                elif ev.kind != 'id':
                    errs.append(f'{m.name}:{s.line}: bad event')
            walk(s.a[1], dict(ctx, event=True))
        elif k == 'if':
            walk_expr(s.a[0], ctx)
            walk(s.a[1], dict(ctx, cond=True))
            if s.a[2]:
                walk(s.a[2], dict(ctx, cond=True))
        elif k == 'for':
            var = s.a[0].a[0]
            d = m.decls.get(var)
            if d is None:
                errs.append(f'{m.name}:{s.line}: undeclared loop variable {var}')
            gen = d is not None and d.typ == 'genvar'
            if gen and ctx['event']:
                errs.append(f'{m.name}:{s.line}: genvar loop inside an event body')
            walk(s.a[0], ctx); walk_expr(s.a[1], ctx); walk(s.a[2], ctx)
            walk(s.a[3], dict(ctx, rtloop=ctx['rtloop'] or not gen))
        elif k == 'assign':
            n, idx, rhs = s.a
            d = m.decls.get(n)
            if d is None:
                errs.append(f'{m.name}:{s.line}: assignment to undeclared {n}')
            elif d.typ not in ('real', 'integer', 'genvar'):
                errs.append(f'{m.name}:{s.line}: assignment to non-variable {n}')
            elif idx is not None and d.rng is None:
                errs.append(f'{m.name}:{s.line}: {n} is not an array')
            walk_expr(idx, ctx); walk_expr(rhs, ctx)
        elif k == 'contrib':
            if ctx['event']:
                errs.append(f'{m.name}:{s.line}: contribution inside an event body (LRM 5.10)')
            if ctx['cond']:
                errs.append(f'{m.name}:{s.line}: contribution inside a run-time if (style rule)')
            walk_expr(s.a[0], ctx); walk_expr(s.a[1], ctx)
        elif k == 'task':
            for a in s.a[0].a[1]:
                walk_expr(a, ctx)
    if m.analog is None:
        if not m.instances:
            errs.append(f'{m.name}: no analog block and no instances')
    else:
        walk(m.analog, dict(event=False, rtloop=False, cond=False))
    for mod, inst, conns, line in m.instances:
        if mod not in mods:
            errs.append(f'{m.name}:{line}: instance {inst} of unknown module {mod}')
            continue
        child = mods[mod]
        for port, net in conns.items():
            if port not in child.ports:
                errs.append(f'{m.name}:{line}: {inst} has no port {port}')
        for pn in m.iparams.get(inst, {}):
            if pn not in child.decls or not child.decls[pn].typ.startswith('param'):
                errs.append(f'{m.name}:{line}: {inst} overrides {pn}, which is not a parameter of {mod}')
        for port, net in conns.items():
            if net not in m.decls:
                errs.append(f'{m.name}:{line}: {inst}.{port} connects undeclared net {net}')
        missing = set(child.ports) - set(conns)
        if missing:
            errs.append(f'{m.name}:{line}: {inst} leaves ports unconnected: {sorted(missing)}')
    for pn in m.ports:
        if pn not in m.decls or m.decls[pn].typ != 'net':
            errs.append(f'{m.name}: port {pn} has no discipline declaration')
    return errs

def _ids(e):
    if e is None:
        return []
    if e.kind == 'id':
        return [e.a[0]]
    if e.kind in ('bin',):
        return _ids(e.a[1]) + _ids(e.a[2])
    if e.kind == 'un':
        return _ids(e.a[1])
    if e.kind == '?':
        return sum((_ids(x) for x in e.a), [])
    if e.kind == 'call':
        return sum((_ids(x) for x in e.a[1]), [])
    if e.kind == 'idx':
        return [e.a[0]] + _ids(e.a[1])
    return []

# ----------------------------------------------------------------------------- execution
class Exec:
    """Runs the discrete half of one module with Verilog integer / real semantics."""
    def __init__(self, m, params=None, vdd=0.8, temp=300.15):
        self.m, self.vdd, self.temp, self.now = m, vdd, temp, 0.0
        self.nets, self.out = None, []      # nets: pin name -> voltage, when the caller supplies them
        self.env, self.typ, self.lo = {}, {}, {}
        self.seeds = {}
        params = params or {}
        for d in m.decls.values():  # parameters first, in order (defaults may refer to earlier ones)
            if d.typ.startswith('param'):
                isint = d.typ == 'param_integer'
                v = params[d.name] if d.name in params else self.ev(d.default)[0]
                self.env[d.name] = int(round(v)) if isint else float(v)
                self.typ[d.name] = isint
                if d.frm:
                    lb, lo, hi, rb = d.frm
                    lov = self.ev(lo)[0] if not (lo.kind == 'id' and lo.a[0] == 'inf') else -math.inf
                    hiv = self.ev(hi)[0] if not (hi.kind == 'id' and hi.a[0] == 'inf') else math.inf
                    v = self.env[d.name]
                    ok = (v > lov if lb == '(' else v >= lov) and (v < hiv if rb == ')' else v <= hiv)
                    if not ok:
                        raise ValueError(f'{m.name}: parameter {d.name} = {v} outside its from range')
        for d in m.decls.values():
            if d.typ in ('real', 'integer', 'genvar'):
                isint = d.typ != 'real'
                self.typ[d.name] = isint
                if d.rng:
                    lo, hi = int(self.ev(d.rng[0])[0]), int(self.ev(d.rng[1])[0])
                    a, b = min(lo, hi), max(lo, hi)
                    self.lo[d.name] = a
                    self.env[d.name] = [0 if isint else 0.0] * (b - a + 1)
                else:
                    self.env[d.name] = 0 if isint else 0.0
        self.env['inf'] = math.inf

    # expression -> (value, is_integer)
    def ev(self, e):
        k = e.kind
        if k == 'num':
            return e.a[0], e.a[1]
        if k == 'id':
            n = e.a[0]
            if n == 'inf':
                return math.inf, False
            return self.env[n], self.typ.get(n, False)
        if k == 'idx':
            n = e.a[0]
            i = int(self.ev(e.a[1])[0]) - self.lo[n]
            if i < 0 or i >= len(self.env[n]):
                raise IndexError(f'{self.m.name}:{e.line}: {n}[{i + self.lo[n]}] out of range')
            return self.env[n][i], self.typ[n]
        if k == 'un':
            v, t = self.ev(e.a[1])
            op = e.a[0]
            if op == '-':
                return -v, t
            if op == '+':
                return v, t
            if op == '!':
                return int(not v), True
            if op == '~':
                return ~int(v), True
        if k == '?':
            c = self.ev(e.a[0])[0]
            return self.ev(e.a[1] if c else e.a[2])
        if k == 'bin':
            op = e.a[0]
            if op == '&&':
                return int(bool(self.ev(e.a[1])[0]) and bool(self.ev(e.a[2])[0])), True
            if op == '||':
                return int(bool(self.ev(e.a[1])[0]) or bool(self.ev(e.a[2])[0])), True
            a, ta = self.ev(e.a[1])
            b, tb = self.ev(e.a[2])
            ti = ta and tb
            if op == '+': return a + b, ti
            if op == '-': return a - b, ti
            if op == '*': return a * b, ti
            if op == '/':
                if ti:
                    if b == 0:
                        raise ZeroDivisionError(f'{self.m.name}:{e.line}: integer division by zero')
                    q = abs(a) // abs(b)
                    return (q if (a >= 0) == (b >= 0) else -q), True
                return a / b, False
            if op == '%':
                r = abs(int(a)) % abs(int(b))
                return (r if a >= 0 else -r), True
            if op == '**': return a ** b, False
            if op == '<<': return int(a) << int(b), True
            if op == '>>': return int(a) >> int(b), True
            if op == '&': return int(a) & int(b), True
            if op == '|': return int(a) | int(b), True
            if op == '^': return int(a) ^ int(b), True
            if op == '<': return int(a < b), True
            if op == '<=': return int(a <= b), True
            if op == '>': return int(a > b), True
            if op == '>=': return int(a >= b), True
            if op == '==': return int(a == b), True
            if op == '!=': return int(a != b), True
        if k == 'call':
            f, args = e.a
            if f == '$rdist_normal':
                sd = self._seed(args[0])
                r = normal(sd, self.ev(args[1])[0], self.ev(args[2])[0])
                self._seed_store(args[0], sd)
                return r, False
            if f == '$rdist_uniform':
                sd = self._seed(args[0])
                r = uniform(sd, self.ev(args[1])[0], self.ev(args[2])[0])
                self._seed_store(args[0], sd)
                return r, False
            if f == '$abstime':
                return self.now, False
            if f == '$temperature':
                return self.temp, False
            if f == 'V':
                if self.nets is None:
                    return self.vdd, False   # the only probe the tiles' discrete half reads is V(vdd, vss)
                a = self.nets[args[0].a[0]]
                b = self.nets[args[1].a[0]] if len(args) > 1 else 0.0
                return a - b, False
            vals = [self.ev(a) for a in args]
            v = [x[0] for x in vals]
            if f in ('max', 'min'):
                r = max(v) if f == 'max' else min(v)
                return r, all(x[1] for x in vals)
            if f == 'abs':
                return abs(v[0]), vals[0][1]
            fn = {'floor': math.floor, 'ceil': math.ceil, 'sqrt': math.sqrt, 'exp': math.exp,
                  'ln': math.log, 'log': math.log10, 'tanh': math.tanh, 'sin': math.sin, 'cos': math.cos}
            if f in fn:
                return float(fn[f](v[0])), False
            if f == 'pow':
                return math.pow(v[0], v[1]), False
            raise NotImplementedError(f'{f} in the discrete half')
        if k == 'str':
            return e.a[0], False
        raise NotImplementedError(k)

    def _seed(self, a):
        return Seed(self.ev(a)[0])
    def _seed_store(self, a, sd):
        self.store(a.a[0], a.a[1] if a.kind == 'idx' else None, sd.v, True)

    def store(self, n, idx, v, isint_v):
        if self.typ[n]:  # integer target: real -> integer rounds half away from zero
            if not isint_v:
                v = int(math.floor(abs(v) + 0.5)) * (1 if v >= 0 else -1)
            v = ((int(v) + 2**31) % 2**32) - 2**31
        else:
            v = float(v)
        if idx is None:
            self.env[n] = v
        else:
            i = int(self.ev(idx)[0]) - self.lo[n]
            if i < 0 or i >= len(self.env[n]):
                raise IndexError(f'{self.m.name}: {n}[{i + self.lo[n]}] out of range')
            self.env[n][i] = v

    def run(self, s):
        k = s.kind
        if k == 'block':
            for x in s.a[0]:
                self.run(x)
        elif k == 'assign':
            v, t = self.ev(s.a[2])
            self.store(s.a[0], s.a[1], v, t)
        elif k == 'if':
            if self.ev(s.a[0])[0]:
                self.run(s.a[1])
            elif s.a[2]:
                self.run(s.a[2])
        elif k == 'for':
            self.run(s.a[0])
            n = 0
            while self.ev(s.a[1])[0]:
                self.run(s.a[3])
                self.run(s.a[2])
                n += 1
                if n > 1_000_000:
                    raise RuntimeError('loop')
        elif k == 'task':
            f, args = s.a[0].a
            if f in ('$strobe', '$display'):
                self.out.append(self._fmt([self.ev(a)[0] for a in args]))
        elif k in ('nop', 'contrib', 'event'):
            pass

    def _fmt(self, vals):
        fmt, vals, out, i = vals[0], list(vals[1:]), '', 0
        for m_ in re.finditer(r'%(0?)([dgesf])|[^%]+|%%', fmt):
            t = m_.group(0)
            if t == '%%':
                out += '%'
            elif t.startswith('%'):
                v = vals.pop(0)
                c = m_.group(2)
                out += (str(int(v)) if c == 'd' else f'{v:g}' if c == 'g' else f'{v:e}' if c == 'e'
                        else f'{v:f}' if c == 'f' else str(v))
            else:
                out += t
        return out

    def events(self, pred):
        out = []
        def walk(s):
            if s.kind == 'block':
                for x in s.a[0]:
                    walk(x)
            elif s.kind == 'event':
                if pred(s.a[0]):
                    out.append(s.a[1])
        walk(self.m.analog)
        return out

    def initial(self):
        for b in self.events(lambda ev: any(e.kind == 'id' and e.a[0] == 'initial_step' for e in ev)):
            self.run(b)

    def start(self, t):
        self.now = t
        bodies = self.events(lambda ev: any(e.kind == 'call' and e.a[0] == 'cross' and
                                            'start' in _ids(e.a[1][0]) for e in ev))
        assert len(bodies) == 1, 'one start event per tile'
        self.run(bodies[0])

def load(top_file, incdirs, defines):
    text, macros = preprocess(top_file, incdirs, defines)
    return parse_design(text), macros
