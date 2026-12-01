"""Verilog generators: one output column of a weight-stationary digital MAC tile (K rows), the a10 systolic PE, and the small per-column blocks.
Activation: sign + bx magnitude bits; weight: sign + bw magnitude bits (d01 Q: bx 3, bw 3; native 6-bit word: bx 5, bw 3)."""
import math

class V:
    def __init__(self):
        self.decl, self.body, self.n, self.regs = [], [], 0, []
    def wire(self, expr, w=1):
        self.n += 1
        s = f'n{self.n}'
        self.body.append(f'  wire {"[%d:0] " % (w - 1) if w > 1 else ""}{s} = {expr};')
        return s
    def reg(self, sigs):
        """register a list of 1-bit signals, returns the registered names"""
        out = []
        for s in sigs:
            self.n += 1
            r = f'r{self.n}'
            self.regs.append((r, s))
            out.append(r)
        return out
    def regcols(self, cols, pos):
        out = {}
        for k, c in cols.items():
            out[k] = []
            for s in c:
                r = s if s == "1'b1" else self.reg([s])[0]
                pos[r] = pos.get(s, 0)
                out[k].append(r)
        return out
    def dup(self, s):
        """a second register on the same signal, not merged by the synthesiser (fan-out split)"""
        self.n += 1
        self.body.append(f'  wire d{self.n}; (* keep *) sky130_fd_sc_hd__dfxtp_1 ud{self.n} (.CLK(clk), .D({s}), .Q(d{self.n}));')
        return f'd{self.n}'
    def fa(self, a, b, c, cell):
        if cell is True:
            self.n += 1
            s, co = f's{self.n}', f'c{self.n}'
            self.body.append(f'  wire {s}, {co}; sky130_fd_sc_hd__fa_1 u{self.n} (.A({a}), .B({b}), .CIN({c}), .SUM({s}), .COUT({co}));')
            return s, co
        if cell is None:                                    # two xnor2 + maj3 as fixed instances
            self.n += 1
            k = self.n
            self.body.append(f'  wire x{k}, s{k}, c{k}; sky130_fd_sc_hd__xnor2_1 ux{k} (.A({a}), .B({b}), .Y(x{k})); sky130_fd_sc_hd__xnor2_1 us{k} (.A(x{k}), .B({c}), .Y(s{k})); '
                             f'sky130_fd_sc_hd__maj3_1 um{k} (.A({a}), .B({b}), .C({c}), .X(c{k}));')
            return f's{k}', f'c{k}'
        x = self.wire(f'{a} ^ {b}')
        return self.wire(f'{x} ^ {c}'), self.wire(f'({a} & {b}) | ({x} & {c})')
    def text(self, name, ports):
        p = ', '.join(f'{d} {"[%d:0] " % (w - 1) if w > 1 else ""}{n}' for d, n, w in ports)
        t = [f'module {name} ({p});']
        for r, _ in self.regs:
            t.append(f'  reg {r};')
        t += self.decl + self.body
        t.append('  always @(posedge clk) begin')
        t += [f'    {r} <= {s};' for r, s in self.regs]
        t += ['  end', 'endmodule', '']
        return '\n'.join(t)

def column(K, bx, bw, style, mult, lvl, fa_cell, name='col', cpaseg=None, shared=False):
    """ports: clk, x[K*(bx+1)] (registered outside, sign in the top bit of each field), w[K*(bw+1)], y[ow]
    style: 'csa' (carry-save tree, registers every `lvl` full-adder levels, then a pipelined carry-propagate adder of `cpaseg` bits per stage)
           'rca' (binary tree of carry-propagate adders, registers every `lvl` adder levels)
    mult:  'cpa' (product resolved to binary by the synthesiser, one register stage) or 'heap' (AND + XOR only, partial products go into the tree, one register stage)
    lvl = 0: no register inside the tree. Returns (verilog, ow, n_stages)."""
    ow = bx + bw + 1 + math.ceil(math.log2(K))
    v = V()
    v.decl.append(f'  wire [{K * (bw + 1) - 1}:0] w;')
    cols = {}                                              # weight -> list of bits
    const = 0
    prods, rowtag = [], {}
    for i in range(K):                                      # weight storage: one transparent latch per bit, word line wl[i]
        for b in range(bw + 1):
            v.body.append(f'  sky130_fd_sc_hd__dlxtp_1 wl_{i}_{b} (.D(wd[{b}]), .GATE(wl[{i}]), .Q(w[{i * (bw + 1) + b}]));')
    for i in range(K):
        len0 = {k: len(c) for k, c in cols.items()}
        sx, sw = f'x[{i * (bx + 1) + bx}]', f'w[{i * (bw + 1) + bw}]'
        mx = None
        mw = f'w[{i * (bw + 1) + bw - 1}:{i * (bw + 1)}]'
        xr = [f'x[{i * (bx + 1) + b}]' for b in range(bx + 1)] if shared else v.reg([f'x[{i * (bx + 1) + b}]' for b in range(bx + 1)])
        for b, q in enumerate([] if shared else xr):
            v.body.append(f'  (* keep *) sky130_fd_sc_hd__buf_4 fw_{i}_{b} (.A({q}), .X(xo[{i * (bx + 1) + b}]));')
        s0 = v.wire(f'{xr[bx]} ^ {sw}')                        # contract: the sign bit of x arrives one clock before its magnitude
        nd = {'cpa': 2, 'cs2': 1, 'heap': 4}[mult]
        sl = v.reg([s0]) + [v.dup(s0) for _ in range(nd - 1)]           # sign of the product, registered (the x sign bit arrives one clock before the magnitudes)
        s = sl[0]
        if mult in ('cpa', 'cs2'):
            nb = bx + bw
            if mult == 'cs2':
                pp = {}
                for r in range(bw):
                    for b in range(bx):
                        pp.setdefault(r + b, []).append(v.wire(f'{xr[b]} & w[{i * (bw + 1) + r}]'))
                nxt = {}
                for b in sorted(pp):
                    c = pp[b]
                    if len(c) >= 3:
                        sm, co = v.fa(c[0], c[1], c[2], fa_cell)
                        nxt.setdefault(b, []).append(sm)
                        nxt.setdefault(b + 1, []).append(co)
                        c = c[3:]
                    elif len(c) == 2 and 0 < b:
                        nxt.setdefault(b, []).extend([v.wire(f'{c[0]} ^ {c[1]}')])
                        nxt.setdefault(b + 1, []).append(v.wire(f'{c[0]} & {c[1]}'))
                        c = []
                    nxt.setdefault(b, []).extend(c)
                assert all(len(c) <= 2 for c in nxt.values()), nxt
                ks = sorted(nxt)
                flat_src = s
                flat = v.reg([q for k in ks for q in nxt[k]] + [s])
                s = flat.pop()
                sl = [s, v.dup(flat_src)]
                it = iter(flat)
                rows = {k: [next(it) for _ in nxt[k]] for k in ks}
                A = [(rows.get(b, []) + ["1'b0", "1'b0"])[0] for b in range(nb)]
                B = [(rows.get(b, []) + ["1'b0", "1'b0"])[1] for b in range(nb)]
                p = v.wire('{' + ', '.join(A[::-1]) + '} + {' + ', '.join(B[::-1]) + '}', nb)
            else:
                p = v.wire('{' + ', '.join(xr[:bx][::-1]) + '} * ' + mw, nb)
            m = [v.wire(f'{p}[{b}] ^ {sl[b % len(sl)]}') for b in range(nb)]
            # signed value = sum m_b 2^b + s - s 2^nb  = sum m_b 2^b + s + (~s) 2^nb - 2^nb
            if style == 'csa':
                for b in range(nb):
                    cols.setdefault(b, []).append(m[b])
                cols.setdefault(0, []).append(s)
                cols.setdefault(nb, []).append(v.wire(f'~{s}'))
                const -= 2 ** nb
            else:
                prods.append((m, s, nb))
        else:
            assert style == 'csa'
            for r in range(bw):
                for b in range(bx):
                    cols.setdefault(r + b, []).append(v.wire(f'({xr[b]} & w[{i * (bw + 1) + r}]) ^ {sl[(r * bx + b) % 3 + 1]}'))
            # rows negated: - s (2^bx - 1)(2^bw - 1) = -s * c; c = 2^H - d, so -s*c = (~s)*2^H - 2^H + s*d   with d from the CSD-like split below
            c = (2 ** bx - 1) * (2 ** bw - 1)
            H = math.ceil(math.log2(c))
            d = 2 ** H - c
            cols.setdefault(H, []).append(v.wire(f'~{s}'))
            const -= 2 ** H
            for b in range(H):
                if (d >> b) & 1:
                    cols.setdefault(b, []).append(s)
        for k, c in cols.items():
            for q in c[len0.get(k, 0):]:
                rowtag[q] = i
    rowof, reg1 = {}, {}
    stages = 1 if mult == 'cs2' else 0
    if style == 'rca':
        # registered products as signed values, + s carried in as the LSB add
        lv = []
        for m, s, nb in prods:
            lv.append((v.reg(m + [s]), nb + 1))
        stages += 1
        # value = signed {s, m} + s : fold the +s in as a carry into the first adder level
        nodes = []
        for (bits, w) in lv:
            nodes.append((bits[:-1] + [bits[-1]], [bits[-1]]))            # two's complement bits (sign on top), list of +1 terms
        level = 0
        while len(nodes) > 1:
            nxt = []
            for a in range(0, len(nodes), 2):
                if a + 1 == len(nodes):
                    nxt.append(nodes[a])
                    continue
                (A, ca), (B, cb) = nodes[a], nodes[a + 1]
                w = max(len(A), len(B)) + 1
                ext = lambda S: '{' + ', '.join([S[-1]] * (w - len(S)) + S[::-1]) + '}'
                carry = ca + cb
                use, rest = carry[:1], carry[1:]
                y = v.wire(f'$signed({ext(A)}) + $signed({ext(B)}) + {"$signed({1\'b0, " + use[0] + "})" if use else "0"}', w)
                nxt.append(([f'{y}[{i}]' for i in range(w)], rest))
            nodes = nxt
            level += 1
            if lvl and level % lvl == 0 or len(nodes) == 1:
                nodes = [(v.reg(A), v.reg(c)) for A, c in nodes]
                stages += 1
        A, rest = nodes[0]
        assert len(rest) <= 1, rest                                    # K leaves give K-1 adders: one +1 term is left
        y = v.wire('$signed({' + ', '.join([A[-1]] * max(0, ow - len(A)) + A[::-1][max(0, len(A) - ow):]) + '})' + (f' + $signed({{1\'b0, {rest[0]}}})' if rest else ''), ow)
        Y = v.reg([f'{y}[{i}]' for i in range(ow)])
        stages += 1
    else:
        if mult != 'heap' or lvl:
            ks = sorted(cols)
            seen, reg1 = set(), {}
            for k in ks:                                   # a bit that goes to several columns gets one register copy per column (fan-out split)
                reg1[k] = [v.dup(q) if q in seen else v.reg([q])[0] for q in cols[k]]
                seen.update(cols[k])
            for k in ks:
                for q, r in zip(cols[k], reg1[k]):
                    rowof[r] = rowtag.get(q, K / 2)
            cols = reg1
            stages += 1
        mod = 2 ** ow
        cst = const * K % mod if False else (const) % mod
        pending = cst
        level = 0
        cols = {k: c for k, c in cols.items() if k < ow}
        for b in range(ow):
            if (pending >> b) & 1:
                cols.setdefault(b, []).append("1'b1")
        pos = {}                                               # row position of every bit: neighbours in the array are added first (short wires)
        for k, c in cols.items():
            for q in c:
                pos.setdefault(q, rowof.get(q, K / 2))
        while max(len(c) for c in cols.values()) > 2:
            new = {}
            for b in sorted(cols):
                c = sorted(cols[b], key=lambda q: pos.get(q, K / 2))
                i = 0
                nh = max(len(q) for q in cols.values())
                while len(c) - i >= 3:
                    s, co = v.fa(c[i], c[i + 1], c[i + 2], fa_cell)
                    pos[s] = pos[co] = sum(pos[q] for q in c[i:i + 3]) / 3
                    new.setdefault(b, []).append(s)
                    if b + 1 < ow:
                        new.setdefault(b + 1, []).append(co)
                    i += 3
                if len(c) - i == 2 and nh <= 4 and len(c) > 2:
                    s, co = v.wire(f'{c[i]} ^ {c[i + 1]}'), v.wire(f'{c[i]} & {c[i + 1]}')
                    pos[s] = pos[co] = (pos[c[i]] + pos[c[i + 1]]) / 2
                    new.setdefault(b, []).append(s)
                    if b + 1 < ow:
                        new.setdefault(b + 1, []).append(co)
                    i += 2
                new.setdefault(b, []).extend(c[i:])
            cols = new
            level += 1
            if lvl and level % lvl == 0:
                cols = v.regcols(cols, pos)
                stages += 1
        if lvl and level % lvl:
            cols = v.regcols(cols, pos)
            stages += 1
        # carry-propagate adder, pipelined in segments
        seg = cpaseg or ow
        A = [(cols.get(b, []) + ["1'b0", "1'b0"])[0] for b in range(ow)]
        B = [(cols.get(b, []) + ["1'b0", "1'b0"])[1] for b in range(ow)]
        done, carry = [], "1'b0"
        for lo in range(0, ow, seg):
            hi = min(lo + seg, ow)
            w = hi - lo + 1
            rev = lambda S: ', '.join(S[lo:hi][::-1])
            y = v.wire(f'{{1\'b0, {rev(A)}}} + {{1\'b0, {rev(B)}}} + {{{w - 1}\'b0, {carry}}}', w)
            newd = [f'{y}[{i}]' for i in range(w - 1)]
            r = v.reg(done + newd + ([f'{y}[{w - 1}]'] if hi < ow else []) )
            done = r[:len(done) + len(newd)]
            stages += 1
            if hi < ow:
                carry = r[-1]
                A = A[:hi] + [s if s.startswith("1'b") else t for s, t in zip(A[hi:], v.reg([z if not z.startswith("1'b") else "1'b0" for z in A[hi:]]))]
                B = B[:hi] + [s if s.startswith("1'b") else t for s, t in zip(B[hi:], v.reg([z if not z.startswith("1'b") else "1'b0" for z in B[hi:]]))]
        Y = done
    v.body.append(f'  assign y = {{{", ".join(Y[::-1])}}};')
    return v.text(name, [('input', 'clk', 1), ('input', 'x', K * (bx + 1)), ('input', 'wl', K), ('input', 'wd', bw + 1), ('output', 'xo', K * (bx + 1)), ('output', 'y', ow)]if not shared else [('input', 'clk', 1), ('input', 'x', K * (bx + 1)), ('input', 'wl', K), ('input', 'wd', bw + 1), ('output', 'y', ow)]), ow, stages

def behav(K, bx, bw, name='ref'):
    """Reference: y = sum sign*mag products, combinational, for equivalence simulation."""
    return f'''module {name} (input [{K * (bx + 1) - 1}:0] x, input [{K * (bw + 1) - 1}:0] w, output reg signed [31:0] y);
  integer i; reg signed [31:0] p;
  always @* begin
    y = 0;
    for (i = 0; i < {K}; i = i + 1) begin
      p = x[i*{bx + 1} +: {bx}] * w[i*{bw + 1} +: {bw}];
      y = (x[i*{bx + 1}+{bx}] ^ w[i*{bw + 1}+{bw}]) ? y - p : y + p;
    end
  end
endmodule
'''

def sa_column(NR, variant, name='col'):
    """a10: one column of NR processing elements (format A: x unsigned 4 bit, w sign + 3 bits, psum 12 bit two's complement for NR = 16).
    ports: clk, x[4 NR] (row i already skewed by the caller), y. Every PE: x register + forwarding buffer, 4 weight latches, MAC, psum register.
    variant 'mac'  : product and add in one clock (a10 as drawn)
            'reg'  : product registered, then add (one extra pipeline stage per PE; x skew grows by 2 per row)
            'cs'   : product registered, carry-save psum (sum and carry registers), adder at the bottom of the column"""
    pw = 8 + math.ceil(math.log2(NR))                        # signed, |sum| <= 15*7*NR
    v = V()
    v.decl.append(f'  wire [{NR * 4 - 1}:0] w;')
    S_, C_ = ["1'b0"] * pw, ["1'b0"] * pw
    for i in range(NR):
        for b in range(4):
            v.body.append(f'  sky130_fd_sc_hd__dlxtp_1 wl_{i}_{b} (.D(wd[{b}]), .GATE(wl[{i}]), .Q(w[{i * 4 + b}]));')
        xr = v.reg([f'x[{i * 4 + b}]' for b in range(4)])
        for b, q in enumerate(xr):
            v.body.append(f'  (* keep *) sky130_fd_sc_hd__buf_4 fw_{i}_{b} (.A({q}), .X(xo[{i * 4 + b}]));')
        s = f'w[{i * 4 + 3}]'
        p = v.wire('{' + ', '.join(xr[::-1]) + '} * ' + f'w[{i * 4 + 2}:{i * 4}]', 7)
        q = [v.wire(f'{p}[{b}] ^ {s}') for b in range(7)]
        if variant != 'mac':
            q = v.reg(q)
        ext = lambda z: '{' + ', '.join([s] * (pw - 7) + z[::-1]) + '}'
        if variant == 'cs':
            # psum = S + C ; add q with sign extension and the +s of the negation in the free carry LSB
            qq = q + [s] * (pw - 7)
            ns, nc = [], ["1'b0"] * pw
            carry_in = s
            for b in range(pw):
                a, c = S_[b], C_[b]
                t, co = v.fa(a, c, qq[b], False)
                ns.append(t)
                if b + 1 < pw:
                    nc[b + 1] = co
            nc[0] = carry_in
            r = v.reg(ns + nc)
            S_, C_ = r[:pw], r[pw:]
        else:
            y = v.wire('$signed({' + ', '.join(S_[::-1]) + '}) + $signed(' + ext(q) + f') + $signed({{1\'b0, {s}}})', pw)
            S_ = v.reg([f'{y}[{b}]' for b in range(pw)])
    if variant == 'cs':
        y = v.wire('{' + ', '.join(S_[::-1]) + '} + {' + ', '.join(C_[::-1]) + '}', pw)
        S_ = v.reg([f'{y}[{b}]' for b in range(pw)])
    v.body.append(f'  assign y = {{{", ".join(S_[::-1])}}};')
    return v.text(name, [('input', 'clk', 1), ('input', 'x', NR * 4), ('input', 'wl', NR), ('input', 'wd', 4), ('output', 'xo', NR * 4), ('output', 'y', pw)]), pw

def _padd(v, A, B, cin, seg):
    """pipelined adder: seg bits per stage, inputs and carry already registered (equal time); returns registered sum bits"""
    w, done, carry = len(A), [], cin
    for lo in range(0, w, seg):
        hi = min(lo + seg, w)
        rev = lambda S: ', '.join(S[lo:hi][::-1])
        y = v.wire(f"{{1'b0, {rev(A)}}} + {{1'b0, {rev(B)}}} + {{{hi - lo}'b0, {carry}}}", hi - lo + 1)
        new = [f'{y}[{k}]' for k in range(hi - lo)]
        r = v.reg(done + new + [f'{y}[{hi - lo}]'])
        done, carry = r[:len(done) + len(new)], r[-1]
        rest = v.reg([s for s in A[hi:]]) if hi < w else []
        restb = [s if s.startswith("1'b") else t for s, t in zip(B[hi:], v.reg(["1'b0" if s.startswith("1'b") else s for s in B[hi:]]))] if hi < w else []
        A, B = A[:hi] + rest, B[:hi] + restb
    return done

def outq(iw, seg=3, name='outq', inreg=False):
    """round-and-saturate to 8 bits: code = sat(round(y / 2^sh)), sh = 0..7 static per column. Registers after every 2:1 mux level, pipelined increment, registered saturation."""
    v = V()
    bits = [f'y[{i}]' for i in range(iw)] + [f'y[{iw - 1}]']
    if inreg:                                                  # opt-in: boundary register, the wire from the neighbouring block ends here
        bits = v.reg(bits[:iw]); bits = bits + [bits[-1]]
    rb = "1'b0"
    for k in range(3):                                         # shift by 4, 2, 1; rb is the last bit shifted out
        s, d = f'sh[{2 - k}]', 1 << (2 - k)
        n = [v.wire(f'{s} ? {(bits + [bits[-1]] * d)[i + d]} : {bits[i]}') for i in range(len(bits))]
        rb = v.wire(f'{s} ? {bits[d - 1]} : {rb}')
        r = v.reg(n + [rb])
        bits, rb = r[:-1], r[-1]
    q = _padd(v, bits, ["1'b0"] * len(bits), rb, seg)
    hi = q[7:]
    neg = q[-1]
    over = v.wire(' | '.join(f'({b} ^ {neg})' for b in hi[:-1]))
    r = v.reg([v.wire(f'{over} ? ~{neg} : {q[i]}') for i in range(7)] + [neg])
    v.body.append('  assign code = {' + ', '.join(r[::-1]) + '};')
    return v.text(name, [('input', 'clk', 1), ('input', 'y', iw), ('input', 'sh', 3), ('output', 'code', 8)])

def acc2(w, sh, seg=3, name='acc2'):
    """recombination of two passes (or two blocks): r = y[n] + (y[n-1] << sh), pipelined (no feedback), w bits"""
    v = V()
    d = v.reg([f'y[{i}]' for i in range(w)])
    c = v.reg(d)
    b = ["1'b0"] * sh + c[:w - sh]
    v.body.append('  assign r = {' + ', '.join(_padd(v, d, b, "1'b0", seg)[::-1]) + '};')
    return v.text(name, [('input', 'clk', 1), ('input', 'y', w), ('output', 'r', w)])

def shared_cols(K, bx, bw, style, mult, lvl, fa_cell, ncol, cpaseg=None):
    """ncol columns that share one set of x registers and forwarding buffers. ports: clk, x, wl, wd (ncol weight buses), xo, y (column 0), z (the other columns)"""
    sub, ow, st = column(K, bx, bw, style, mult, lvl, fa_cell, name='sub', cpaseg=cpaseg, shared=True)
    X = K * (bx + 1)
    t = [f'module col (input clk, input [{X - 1}:0] x, input [{K * ncol - 1}:0] wl, input [{(bw + 1) * ncol - 1}:0] wd, output [{X - 1}:0] xo, output [{ow - 1}:0] y, output [{ow * (ncol - 1) - 1}:0] z);', f'  reg [{X - 1}:0] xr; always @(posedge clk) xr <= x;']
    for i in range(X):
        t.append(f'  (* keep *) sky130_fd_sc_hd__buf_4 fw_{i} (.A(xr[{i}]), .X(xo[{i}]));')
    for c in range(ncol):
        o = 'y' if c == 0 else f'z[{ow * (c - 1)} +: {ow}]'
        t.append(f'  sub c{c} (.clk(clk), .x(xr), .wl(wl[{K * c} +: {K}]), .wd(wd[{(bw + 1) * c} +: {bw + 1}]), .y({o}));')
    return sub + '\n'.join(t) + '\nendmodule\n', ow, st

def csacc(w, sh, seg=4, name='csacc'):
    """accumulator for multi-pass words, most significant pass first: A <= (clr ? 0 : A << sh) + y, A kept in carry-save form (one full adder per bit in the loop), then a pipelined adder"""
    v = V()
    v.decl.append(f'  reg [{w - 1}:0] S, C; wire [{w - 1}:0] s0 = clr ? {w}\'d0 : (S << {sh}), c0 = clr ? {w}\'d0 : (C << {sh});')
    v.decl.append(f'  wire [{w - 1}:0] k = (s0 & c0) | (y & (s0 ^ c0)); always @(posedge clk) begin S <= s0 ^ c0 ^ y; C <= k << 1; end')
    v.body.append('  assign r = {' + ', '.join(_padd(v, [f'S[{i}]' for i in range(w)], [f'C[{i}]' for i in range(w)], "1'b0", seg)[::-1]) + '};')
    return v.text(name, [('input', 'clk', 1), ('input', 'clr', 1), ('input', 'y', w), ('output', 'r', w)])
