"""Mirror of tb/tb_llm_1to1.va: run the testbench's own event code on its own time grid.

A small fixed-grid executor for the discrete half of a Verilog-A testbench and its instances
(hbm_mem, llm_accel), built on vamini.Exec:
  - the grid and the vdd wave are read from the //! time and //! wave lines;
  - every output pin follows its contribution I(p) <+ (V(p) - X) / rout, so V(p) = X with
    transition() taken as settled; a value set in an event at one grid point is seen at the next;
  - cross() events fire at the first grid point past the crossing, timer() events at the first
    grid point at or after their time, as VerA's fixed-grid runner does (W0750);
  - supply energy is integrated as the testbench's idt meters do: V(vdd) x the change of each
    block's charge q in I(vdd) <+ ddt(transition(q)).
Then the testbench's @(final_step) body runs and its $strobe lines are its result.

Runs every reference x design pair, a batch sweep and a memory-energy sweep, cross-checks the
designs' energy per token against sim/ml_bench.py (energy does not depend on bandwidth), and
writes sim/results/llm_1to1.json.
"""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from vamini import load, lint, Exec, Node

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INC = [os.path.join(ROOT, d) for d in ('lib', 'tb', 'arch')]
TB = os.path.join(ROOT, 'tb', 'tb_llm_1to1.va')

class X(Exec):
    """Exec that reads transition(x, ...) as its settled value x."""
    def ev(self, e):
        if e.kind == 'call' and e.a[0] == 'transition':
            return self.ev(e.a[1][0])
        return super().ev(e)

def ids(e):
    return e.a[0] if e.kind == 'id' else None

def contribs(m):
    out = []
    def walk(s):
        if s.kind == 'block':
            for x in s.a[0]:
                walk(x)
        elif s.kind == 'contrib':
            out.append(s)
    walk(m.analog)
    return out

def classify(m):
    """Output pins, supply charge, probes and energy meters of one module, from its contributions."""
    outs, charge, probes, meters = {}, None, [], {}
    for c in contribs(m):
        lhs, rhs = c.a
        f, args = lhs.a
        pins = [ids(a) for a in args]
        if f == 'I' and rhs.kind == 'bin' and rhs.a[0] == '/' and rhs.a[1].kind == 'bin' and rhs.a[1].a[0] == '-':
            outs[pins[0]] = rhs.a[1].a[2]                              # (V(p) - X) / r
        elif f == 'I' and rhs.kind == 'call' and rhs.a[0] == 'ddt' and rhs.a[1][0].kind == 'call' \
                and rhs.a[1][0].a[0] == 'transition':
            charge = rhs.a[1][0].a[1][0]                               # ddt(transition(q))
        elif f == 'V' and rhs.kind == 'num' and rhs.a[0] == 0:
            probes.append((pins[0], pins[1]))                          # zero-volt probe
        elif f == 'V' and rhs.kind == 'call' and rhs.a[0] == 'idt':
            prod = rhs.a[1][0]
            br = prod.a[2]                                             # V(vdd, vss) * I(a, b)
            meters[pins[0]] = tuple(ids(a) for a in br.a[1])
    return outs, charge, probes, meters

def bodies(m):
    ev = []
    def walk(s):
        if s.kind == 'block':
            for x in s.a[0]:
                walk(x)
        elif s.kind == 'event':
            ev.append((s.a[0], s.a[1]))
    walk(m.analog)
    return ev

class Block:
    def __init__(self, name, m, exe, pinmap):
        self.name, self.m, self.x, self.pin = name, m, exe, pinmap    # pinmap: local pin -> top net
        self.outs, self.charge, self.probes, self.meters = classify(m)
        self.ev = bodies(m)
        self.prev, self.fired, self.q0 = {}, {}, 0.0

def run_tb(defines, verbose=False):
    mods, macros = load(TB, INC, defines)
    errs = sum((lint(m, mods) for m in mods.values()), [])
    text = open(TB).read()
    grid = [float(v.replace('n', 'e-9')) for v in re.search(r'^//! time (.*)$', text, re.M).group(1).split(', ')]
    wave = [float(v) for v in re.search(r'^//! wave V\(vdd\) = (.*)$', text, re.M).group(1).split(', ')]
    top = mods['tb_llm_1to1']
    tbx = X(top)
    blocks = [Block('tb', top, tbx, {n: n for n in top.decls})]
    for mod, inst, conns, _ in top.instances:
        prm = {k: tbx.ev(v)[0] for k, v in top.iparams[inst].items()}
        blocks.append(Block(inst, mods[mod], X(mods[mod], params=prm), dict(conns)))
    nets = {n: 0.0 for n, d in top.decls.items() if d.typ == 'net'}
    alias = {b: a for a, b in blocks[0].probes}                        # probed node -> supply
    energy = {n: 0.0 for n in blocks[0].meters}
    for b in blocks:
        b.x.initial()
        for evs, body in b.ev:
            if any(e.kind == 'id' and e.a[0] == 'initial_step' for e in evs):
                pass                                                   # run by initial()
    for ti, t in enumerate(grid):
        vdd = wave[min(ti, len(wave) - 1)]
        nets['vdd'], nets['vss'] = vdd, 0.0
        for a in alias:
            nets[a] = vdd
        # outputs from the state after the previous point's events
        for b in blocks:
            b.x.nets = {p: nets[n] for p, n in b.pin.items() if n in nets}
            for p, expr in b.outs.items():
                nets[b.pin[p]] = b.x.ev(expr)[0]
        for m_ in energy:
            pass
        # events at this point
        for b in blocks:
            b.x.nets = {p: nets[n] for p, n in b.pin.items() if n in nets}
            b.x.now = t
            for i, (evs, body) in enumerate(b.ev):
                go = False
                for e in evs:
                    if e.kind == 'call' and e.a[0] == 'cross':
                        v = b.x.ev(e.a[1][0])[0]
                        d = b.x.ev(e.a[1][1])[0] if len(e.a[1]) > 1 else 0
                        p = b.prev.get(i)
                        b.prev[i] = v
                        if p is not None and ((p < 0 <= v and d >= 0) or (p > 0 >= v and d <= 0)):
                            go = True
                    elif e.kind == 'call' and e.a[0] == 'timer':
                        tv = b.x.ev(e.a[1][0])[0]
                        if t >= tv - 1e-21 and b.fired.get(i) != tv:
                            b.fired[i] = tv
                            go = True
                if go:
                    b.x.run(body)
        # energy meters: V(vdd) x change of each block's supply charge
        for b in blocks[1:]:
            if b.charge is None:
                continue
            q = b.x.ev(b.charge)[0]
            sup = b.pin['vdd']
            for mn, (a, bb) in blocks[0].meters.items():
                if bb == sup:
                    energy[mn] += vdd * (q - b.q0)
            b.q0 = q
    for mn, v in energy.items():
        nets[mn] = v
    for b in blocks:                                                   # final output values
        b.x.nets = {p: nets[n] for p, n in b.pin.items() if n in nets}
        for p, expr in b.outs.items():
            nets[b.pin[p]] = b.x.ev(expr)[0]
    tbx.nets = dict(nets)
    tbx.now = grid[-1]
    for evs, body in blocks[0].ev:
        if any(e.kind == 'id' and e.a[0] == 'final_step' for e in evs):
            tbx.run(body)
    lines = tbx.out
    checks = [l for l in lines if ' ok=' in l]
    metric = next(l for l in lines if l.startswith('llm '))
    met = {}
    for kv in metric.split()[1:]:
        k, v = kv.split('=')
        try:
            met[k] = float(v)
        except ValueError:
            met[k] = v
    steps = next(b for b in blocks if b.name == 'u_ref').x.env['k']
    return dict(defines=defines, lint=errs, checks=checks, n_ok=sum(l.endswith('ok=1') for l in checks),
                n_chk=len(checks), metric=met, grid_points=len(grid), steps=steps,
                t_done_ns=None, lines=lines)

if __name__ == '__main__':
    import ml_bench as mb
    REFS = [('H100', {}), ('A100', {'REF_A100': '1'})]
    DUTS = ['DUT_REF_W4', 'DUT_DIG4', 'DUT_C01S', 'DUT_C04', 'DUT_C01R']
    out = dict(pairs=[], batch=[], ehbm=[])
    for rname, rd in REFS:
        for dut in DUTS:
            r = run_tb(dict(rd, **{dut: '1'}))
            out['pairs'].append(dict(ref=rname, dut=dut, **{k: r[k] for k in ('metric', 'n_ok', 'n_chk', 'lint', 'checks', 'steps')}))
            m = r['metric']
            print(f"{rname} vs {dut:11s} checks {r['n_ok']}/{r['n_chk']} lint {len(r['lint'])} steps {r['steps']}  "
                  f"ref {m['mj_ref']:7.2f} mJ ({m['mem_mj_ref']:6.2f} mem + {m['cmp_mj_ref']:6.2f} cmp) {m['tok_s_ref']:8,.0f} tok/s   "
                  f"dut {m['mj_dut']:7.3f} mJ ({m['mem_mj_dut']:6.3f} + {m['cmp_mj_dut']:6.3f}) {m['tok_s_dut']:8,.0f} tok/s   "
                  f"gain {m['energy_gain']:6.2f}x energy, {m['mem_gain']:7.2f}x memory, {m['tok_gain']:5.2f}x tokens/s", flush=True)
            for c in r['checks']:
                if not c.endswith('ok=1'):
                    print('   FAIL', c)
    # batch sweep and memory-energy sweep, H100 against the resident designs
    for b in (1, 8, 64, 256, 1024):
        for dut in ('DUT_REF_W4', 'DUT_C04', 'DUT_C01R'):
            r = run_tb({dut: '1', 'LLM_B': str(b)})
            out['batch'].append(dict(B=b, dut=dut, metric=r['metric'], n_ok=r['n_ok'], n_chk=r['n_chk']))
            print(f"  batch {b:5d} {dut:11s} checks {r['n_ok']}/{r['n_chk']}  ref {r['metric']['mj_ref']:9.2f} mJ  dut {r['metric']['mj_dut']:8.3f} mJ  "
                  f"gain {r['metric']['energy_gain']:7.2f}x  tokens/s {r['metric']['tok_gain']:6.2f}x", flush=True)
    for eh in ('1e-12', '6e-12'):
        for dut in ('DUT_REF_W4', 'DUT_C01R'):
            r = run_tb({dut: '1', 'E_HBM': eh})
            out['ehbm'].append(dict(e_hbm=float(eh), dut=dut, metric=r['metric'], n_ok=r['n_ok'], n_chk=r['n_chk']))
            print(f"  E_HBM {eh} {dut:11s} checks {r['n_ok']}/{r['n_chk']}  gain {r['metric']['energy_gain']:6.2f}x", flush=True)
    # cross-check: a design's energy per token does not depend on the memory's bandwidth,
    # so it must equal sim/ml_bench.py's chat-mix figure at batch 64
    key = dict(DUT_DIG4='dig4', DUT_C01S='c01s', DUT_C04='c04', DUT_C01R='c01r')
    chat = mb.MIXES[0]
    xc = []
    for p in out['pairs']:
        if p['ref'] == 'H100' and p['dut'] in key:
            d = next(d for d in mb.DESIGNS if d['key'] == key[p['dut']])
            want = mb.token_energy(d, chat, 64)['sum']
            xc.append(dict(dut=p['dut'], tb=p['metric']['mj_dut'], ml_bench=want, diff_pct=100 * (p['metric']['mj_dut'] / want - 1)))
            print(f"  cross-check {p['dut']:9s} testbench {p['metric']['mj_dut']:.4f} mJ, ml_bench {want:.4f} mJ, {xc[-1]['diff_pct']:+.3f} %")
    # and against the step-by-step schedule count of sim/prove_resident.py (same accounting as the testbench)
    import prove_resident as pr
    for dut, res in (('DUT_C01S', False), ('DUT_C01R', True)):
        p = next(p for p in out['pairs'] if p['ref'] == 'H100' and p['dut'] == dut)
        w = pr.from_walk(pr.walk(64, chat['n_in'], chat['n_out'], resident=res), 64, chat['n_out'])['e']['sum']
        xc.append(dict(dut=dut + ' (schedule count)', tb=p['metric']['mj_dut'], ml_bench=w, diff_pct=100 * (p['metric']['mj_dut'] / w - 1)))
        print(f"  cross-check {dut:9s} testbench {p['metric']['mj_dut']:.4f} mJ, schedule count {w:.4f} mJ, {xc[-1]['diff_pct']:+.3f} %")
    out['crosscheck'] = xc
    # the view constants against the projection they come from
    sc = mb.SC
    vc = [('analog c01 fJ/MAC', 1.025, sc['reuse']['resident']['c01']), ('analog c04 fJ/MAC', 1.125, sc['reuse']['resident']['c04']),
          ('digital INT4 fJ/MAC', 21.86, sc['reuse']['resident']['dig4']), ('attention fJ/MAC', 41.07, sc['layer']['digital'][2]['fj'])]
    out['view_constants'] = [dict(name=n, view=a, source=b, diff_pct=100 * (a / b - 1)) for n, a, b in vc]
    for n, a, b in vc:
        print(f"  view constant {n:20s} {a:8.3f} vs projection {b:8.4f}  ({100 * (a / b - 1):+.2f} %)")
    json.dump(out, open(os.path.join(ROOT, 'sim', 'results', 'llm_1to1.json'), 'w'), indent=1)
