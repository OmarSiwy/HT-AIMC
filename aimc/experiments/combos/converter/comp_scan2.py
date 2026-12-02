"""Comparator operating points at all three corners, plus the reset time, for compare_c. usage: comp_scan2.py MODELS OSDI OUT.json. C_int 4400 fF; input fins 0.667 x kf per fF, tail = tail x ni, reset devices rni x ni.
op[kf,tail,vcm][corner] = (gm/Id effective, decision ps at 20 uV, decision ps at 0.4 mV); rst[kf,rni][corner] = smallest reset time after which the next (opposite, 20 uV) decision is right and takes >= 97 % of a fresh one's time (a shorter one means it started from a half-reset node)."""
import json, os, sys; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); OUT = sys.argv[3]; import comp_c as K
base0 = K.base; CORN = (('TT', 27, 0.7), ('SS', -40, 0.63), ('FF', 125, 0.77)); res = dict(op={}, rst={})
def setb(tail): K.base = lambda vd, n, ci, rni=0.25, vcm=0.6/0.7: base0(vd, n, ci, rni, vcm).replace(f'nfin={2*n}\n', f'nfin={max(2, int(tail*n))}\n', 1)
if os.path.exists(OUT): res['op'] = json.load(open(OUT))['op']      # operating points are kept; delete the file to redo them
else:
  for kf in (1, 2, 4):
      for tail in (0.25, 0.5, 1.0, 2.0):
          setb(tail)
          for vcm in (0.6, 0.7, 0.6/0.7, 1.0):
              res['op'][f'{kf},{tail},{vcm:.3f}'] = {c: (round(K.decide(c, T, vd, 4400, 2933*kf, 2e-3, vcm=vcm)[1]/0.25, 2), round(K.decide(c, T, vd, 4400, 2933*kf, 20e-6, vcm=vcm)[0], 1), round(K.decide(c, T, vd, 4400, 2933*kf, 4e-4, vcm=vcm)[0], 1)) for c, T, vd in CORN}
      json.dump(res, open(OUT, 'w'), indent=1); print('op', kf, 'done', flush=True)
setb(1.0)
def mem(c, T, vd, ni, tr, rni):
    s, t2 = K.memory(c, T, vd, 4400, ni, tr, rni); return s, t2
for kf in (1, 2, 4):
    for rni in (0.25, 0.5, 1.0):
        r = {}
        for c, T, vd in CORN:
            sg = 1.0; t0 = mem(c, T, vd, 2933*kf, 600, rni)[1]; r[c] = None      # reference: the SAME circuit after a 600 ps reset (the first version compared with a decision whose reset devices had another size: wrong)
            for tr in (20, 30, 40, 50, 60, 80, 100, 120, 140, 160, 200, 260, 340, 440):
                s, t2 = mem(c, T, vd, 2933*kf, tr, rni)
                if s == s and t2 and s*sg > 0 and t2 >= 0.97*t0: r[c] = tr; break
        res['rst'][f'{kf},{rni}'] = r; print('reset', kf, rni, r, flush=True); json.dump(res, open(OUT, 'w'), indent=1)
