"""Option (c), a coarse rail (4 levels, full swing) on the cell's 7 units and a fine rail (7 levels, 7/24 of the swing) on a SECOND set of 7 units per cell: one pass, 11 levels instead of 31.
Model: onepass.T with an ideal DAC, line capacitance + 64 x 7 units of dead load, signal per LSB = v_ref' / 24 instead of / 31 (v_ref scaled by 31/24). Mismatch of the second set and its level errors NOT included (optimistic).
  c_rails.py PHASE1_DIR CORNER CMP_uV OSV_uV"""
import sys, math, statistics as st, numpy as np
import onepass as O
corner, cmp_, osv = sys.argv[2], float(sys.argv[3]) * 1e-6, float(sys.argv[4]) * 1e-6
for name, extra in (("one pass, 31-level DAC, one set of capacitors", {}), ("one pass, coarse + fine rails on two sets of capacitors", dict(ctp=5.3975e-15 + 7 * 2.64225e-15, vref=0.7406 * 31 / 24))):
    base = dict(cu=2.64225e-15, ctp=5.3975e-15, scu=0.0296, scp=0.05, vref=0.7406, T=398.15, cmp=cmp_, osv=osv); base.update(extra)
    D, mn = [], []
    for k in range(4):
        tk, tg = O.M.batch(O.C.va, 192, np.random.default_rng(11 + k)); t = O.T(base, "1pass", 100 + k, None); t.calib()
        D.append(t.ev(tk, tg) - O.C.exact(tk, tg)); mn.append(min(10 * math.log10(a / b) for a, b in t.snr.values()))
    print(f"{corner} cmp {cmp_ * 1e6:.0f} uV | {name:58s}: C_line {t.cl * 1e12:.2f} pF, {t.vu5 * 1e6:.1f} uV per LSB of x times weight unit, D {st.mean(D):+.4f} ({st.stdev(D) / 2:.4f}) worst layer {min(mn):.2f} dB")
