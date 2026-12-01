"""Paired short lines + one pass per word (R1 + one pass) sized for ASAP7. Inputs: card7.json (simulated), cv7.json (simulated), prim.comparator_noise. Everything else is in ASSUMED, printed and swept.
  python3 tile7.py            -> prints the table and writes tile7.json. Not a layout, no wires, no matching: an architecture budget."""
import itertools, json, math, os, sys
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H_, '..', '..', 'flow')); import prim
C7 = json.load(open(os.path.join(H_, 'card7.json')))['data']; CV = json.load(open(os.path.join(H_, '..', 'moscap', 'cv7.json')))
K = 1.380649e-23
ASSUMED = dict(eta='share of the swing that reaches the line 0.9', y_max='8 product-unit rms per 64 rows', n_max='1.5 units of the 8-step scale per conversion (pair.py: 1.27 gives 28.1 dB, 1.40 gives 27.5)', split='kT/C gets half of the noise power, comparator half',
 r='C_h / C_line = 0.1', density='45 fF/um2 gate capacitor footprint (item 29), no contacts or breaks', gamma='1.0, gm/Id 12 /V, integration swing 0.25 V for the comparator', t='integration 60 ps, regeneration 10 tau of a latch loaded 4x, 4 FO4 logic, CDAC 4 FO4; row driver and line settle 8 FO4 each',
 Tcell='0.022 um2 per transistor (2 fin x 2 gate density of the 7.5T library)', n_il='converters per line so that the conversion keeps up', bus='level bus and references 30 % of the capacitor area, 15 % overhead on everything')
T = 398.15
def point(W, vdd, corner, tiss_mul=1.0, dens=45.0, gamma=1.0, gmid=12.0, n_max=1.5, seg=32, Hh=2, tint=60e-12):
    f = C7[corner]; eta = 0.9; S = 8.0
    Vt = W/(1+256*S*eta/(49*seg*math.sqrt(Hh)))                                  # V_top: swing plus excursion inside the window (wave's expression)
    Cl_rel = None
    vu = Vt*eta/(49*seg)                                                         # V per product unit of the 7-step scale
    nv = n_max*vu                                                                 # allowed noise per conversion
    r = 0.1; sig_kt = math.sqrt(0.5)*nv; sig_cmp = math.sqrt(0.5)*nv
    Ch = K*T*(2*(1-r)+Hh*r)/sig_kt**2; Cl = Ch/r
    Ci = 2*K*T*gamma/(sig_cmp**2*gmid*0.25) if False else prim.comparator_noise                    # placeholder replaced below
    # size C_int from prim.comparator_noise by bisection on C
    lo, hi = 1e-16, 1e-11
    for _ in range(80):
        m = math.sqrt(lo*hi)
        if prim.comparator_noise(gmid, gamma, m, 0.25, T) > sig_cmp: lo = m
        else: hi = m
    Ci = hi
    n_col = 256; blocks = 256/64
    tb = tint + 10*4*f['tau_latch_s'] + 8*f['fo4_s']; trow = 16*f['fo4_s'] + 1.0*tint
    nil = min(8, max(1, math.ceil(8*tb/trow))); tiss = max(trow, 8*tb/nil)*tiss_mul
    conv = blocks*n_col*nil; lines = blocks*n_col*Hh
    cap_um2 = (lines*Cl + conv*2*(Ch+Ci))*1e15/dens
    logic = 65536*48*0.022 + conv*(900*0.022) + 256*64*264/64*0.022*4
    area = 1.15*(1.3*cap_um2+logic)/1e6
    A = 131.072/(tiss*1e9)
    return dict(W=W, Vtop=Vt*1e3, vu_uV=vu*1e6, noise_uV=nv*1e6, Cline_fF=Cl*1e15, Ch_fF=Ch*1e15, Cint_fF=Ci*1e15, tb_ps=tb*1e12, trow_ps=trow*1e12, n_il=nil, tiss_ps=tiss*1e12, cap_mm2=1.3*cap_um2/1e6, logic_mm2=logic/1e6, area_mm2=area, A=A, B=A/area*100)
if __name__ == '__main__':
    print(json.dumps(ASSUMED, indent=0)[:60], '...'); out = {}
    for name, kw in (('nominal TT/27/0.7', dict(corner='TT/27/0.7')), ('slow SS/-40/0.63', dict(corner='SS/-40/0.63')), ('fast FF/125/0.77', dict(corner='FF/125/0.77')), ('W 0.20 V', dict(corner='TT/27/0.7', W=.20)), ('W 0.35 V (+-10 %)', dict(corner='TT/27/0.7', W=.35)), ('n_max 1.64', dict(corner='TT/27/0.7', n_max=1.64)), ('gamma 2', dict(corner='TT/27/0.7', gamma=2.0)), ('density 22', dict(corner='TT/27/0.7', dens=22.0)), ('t_iss x2', dict(corner='TT/27/0.7', tiss_mul=2.0)), ('c_int at 120 ps', dict(corner='TT/27/0.7', tint=120e-12))):
        k = dict(W=0.25, vdd=0.7); k.update(kw); p = point(**k); out[name] = p
        print(f"{name:20s} Vtop {p['Vtop']:.0f} mV, noise/conv {p['noise_uV']:.0f} uV, C_line {p['Cline_fF']:.0f} fF, C_h {p['Ch_fF']:.0f}, C_int {p['Cint_fF']:.0f} fF, t_bit {p['tb_ps']:.0f} ps, n_il {p['n_il']}, t_iss {p['tiss_ps']:.0f} ps | caps {p['cap_mm2']:.2f} logic {p['logic_mm2']:.2f} total {p['area_mm2']:.2f} mm2 | A {p['A']:.0f} TOPS | B {p['B']:.0f} TOPS in 100 mm2")
    json.dump(dict(assumed=ASSUMED, points=out), open(os.path.join(H_, 'tile7.json'), 'w'), indent=1)
