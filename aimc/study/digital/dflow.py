"""One design point: generate, synthesise (abc), place (estimate), size, time at all corners. Library of helpers used by derive.py."""
import os
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(k, '1')
import json, math, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sta as S, syn, gen

KIT = os.environ.get('KITDIR', os.path.join(HERE, '..', '..', 'flow', 'kit', 'sky130A'))
card = json.load(open(os.path.join(KIT, 'card.json')))
m2 = card['wires']['met2']
C_UM = m2['magic_dense']['c_total_aF_per_um'] * 1e-6           # pF/um: dense met2, Magic extraction in the card (openlane config.tcl: DATA_WIRE_RC_LAYER met2)
R_UM = m2['r_per_um'] * 1e-3                                   # kohm/um
DENSITY = 0.7
CORNERS = ['tt_25', 'tt_100', 'ss_m40', 'ss_100', 'ff_m40', 'ff_100']
EX, _ = syn.exclude()
_L = {}
def lib(c):
    if c not in _L:
        _L[c] = S.Lib(syn.libpath(c))
    return _L[c]
def clock_tree(nff, area_um2, l, density, c_um=None):
    """Buffered tree to nff flops spread over area/density: clkbuf_4 leaf per 20 flops, clkbuf_8 per 10 leaves, clkbuf_16 above (fan-out 10) to one root.
    Wire of each stage: 0.75 sqrt(fanout x region) (rectilinear Steiner tree, Steele, Math. Oper. Res. 1990 constant 0.7124 for large n, rounded up), met2 dense C.
    fan-outs 20/10 are ASSUMED (kit config: MAX_FANOUT 10, CTS_MAX_CAP 1.53 pF is far above these loads). Returns latency ns, leaf slew ns, fJ per clock, um2."""
    c_um = c_um or C_UM
    b = lambda n: l.cells['sky130_fd_sc_hd__clkbuf_%d' % n]
    reg = area_um2 / density
    pin, n, stages = l.cells['sky130_fd_sc_hd__dfxtp_1']['pins']['CLK']['cap'], nff, []
    for size, fan in [(4, 20), (8, 10)] + [(16, 10)] * 6:
        g = math.ceil(n / fan)
        stages.append((size, g, (n / g) * pin + 0.75 * math.sqrt(max(1, n / g) * reg / g) * c_um))
        n, pin = g, b(size)['pins']['A']['cap']
        if g == 1:
            break
    lat, sl, e, ar = 0.0, 0.1, 0.0, 0.0
    for size, g, cl in reversed(stages):
        x = b(size)['pins']['X']
        a = x['arcs'][0]['t']
        pw = x['pw'][0]['t']
        e += g * (cl * l.v ** 2 + S.flut(pw['rise_power'], sl, cl) + S.flut(pw['fall_power'], sl, cl)) * 1e3
        ar += g * b(size)['area']
        lat += S.flut(a['cell_rise'], sl, cl)
        sl = S.flut(a['rise_transition'], sl, cl)
    return dict(latency=lat, slew=sl, e_fj=e, area=ar, levels=len(stages))

DERATE = 1.05            # ASSUMED: 5 % on-chip variation on the data path (OpenLane's usual default, not verified from a source)
SKEW_FRAC = 0.10         # ASSUMED: launch-to-capture skew + jitter = 10 % of the clock insertion delay of the column's tree

class Design:
    def __init__(self, tag, txt, top, K, bx, D_ps, cw=0.003, xfield=0, corner='tt_25', mapping='', size_corner='ss_m40', T=0.0, passes=30, density=DENSITY, quick=False, seed=1, ends=False):
        js = syn.synth(tag, txt, top, corner, D_ps, cw, mapping)
        self.nl = S.Netlist(js, top, lib(size_corner), xfield=xfield)
        self.L, self.side, self.pst = S.place(self.nl, density, rng_seed=seed)
        self.density, self.K, self.T, self.ends_on = density, K, T, ends
        self.a0 = self.nl.area
        self.nff = sum(1 for n in self.nl.seq if lib('tt_25').cells[self.nl.cells[n][0]]['seq'][0] == 'ff')
        l = lib(size_corner)
        pa = self.port(l)
        # timing-driven refinement: two rounds of criticality weights
        self.hpwl = [float(np.mean(list(self.L.values())))]
        for rd in range(2 if not quick else 0):
            self.nl.order_cache = self.nl.order()
            a = S.STA(self.nl, l, self.L, C_UM, R_UM, self.cks(l), pa[0], pa[1], xo_wire=C_UM * self.side, ends=self.ends(l))
            sl = a.slacks(a.worst)
            w = {b: 1 + 6 * max(0.0, 1 - s / (0.35 * a.worst)) for b, s in sl.items()}
            self.L = S.refine(self.pst, w, seed=100 * seed + rd + 2, moves=600, t0=0.01)
            self.hpwl.append(float(np.mean(list(self.L.values()))))
        if not quick:
            S.resize(self.nl, l, self.L, C_UM, R_UM, EX, T, passes=passes, clk_slew=self.cks(l), port_arr=pa[0], port_slew=pa[1], xo_wire=C_UM * self.side, ends=self.ends(l))
        # the placement was made before sizing: scale every wire by sqrt(area after / area before)
        k = math.sqrt(S.nl_area(self.nl, lib('tt_25')) / self.a0)
        self.L, self.side = {b: v * k for b, v in self.L.items()}, self.side * k
    def cks(self, l):
        return clock_tree(self.nff, self.a0, l, self.density)['slew']
    def period(self, c):
        """t_clk (ns): (register + logic + setup) x derate + skew, at liberty corner c"""
        l = lib(c)
        ck = clock_tree(self.nff, self.nl.area, l, self.density)
        w = self.sta(c).worst
        return dict(path=w, skew=SKEW_FRAC * ck['latency'], t_clk=w * DERATE + SKEW_FRAC * ck['latency'], t_clk_ol=w * DERATE + 0.25)
    def xcap(self, l):
        a = [sum(l.cells[self.nl.cells[s][0]]['pins'][p]['cap'] for s, p in self.nl.sinks.get(b, ())) + C_UM * self.L.get(b, 0.0)
             for b in (self.nl.ports['x'][1] if 'x' in self.nl.ports else [])]
        return float(np.mean(a)) if a else 0.01
    def ends(self, l):
        """load (pF) and wire delay (ns) from an output port to the register it feeds one block width away"""
        if not self.ends_on:
            return None
        cl = C_UM * self.side + self.xcap(l)
        return dict(load=cl, wire_rc=0.69 * 0.5 * R_UM * self.side * cl)
    def port(self, l):
        if self.ends_on and 'x' in self.nl.ports and 'xo' in self.nl.ports:
            return -1e9, 0.05                                  # the same path is timed from its source, at the xo endpoint
        return S.port_timing(l, C_UM, self.side, self.xcap(l), R_UM, clk_slew=self.cks(l))
    def sta(self, c):
        l = lib(c)
        pa = self.port(l)
        return S.STA(self.nl, l, self.L, C_UM, R_UM, self.cks(l), pa[0], pa[1], xo_wire=C_UM * self.side, ends=self.ends(l))
    def report(self, corners=('tt_25', 'ss_m40', 'ff_m40')):
        r = dict(cells=len(self.nl.cells), ff=sum(1 for n in self.nl.seq if lib('tt_25').cells[self.nl.cells[n][0]]['seq'][0] == 'ff'),
                 area=self.nl.area, area_mac=self.nl.area / self.K, side=self.side, wire_avg=float(np.mean(list(self.L.values()))))
        for c in corners:
            r[c] = self.period(c)['t_clk']
        return r
