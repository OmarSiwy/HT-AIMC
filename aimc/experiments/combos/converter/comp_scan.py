"""Fair search of the comparator: input fins per fF, tail ratio, common mode. usage: comp_scan.py MODELS OSDI OUT.json  TT; C_int 4400 fF. Reports effective gm/Id (x-y gain at 0.25 V common-mode drop / 0.25), decision time at 20 uV; then reset time for reset devices of 1, 2, 3 x the input fins."""
import json, os, sys; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); OUT = sys.argv[3]; import comp_c as K
base0 = K.base; res = {}
for kf in (1, 2, 4):
    ni = 2933*kf
    for tail in (0.25, 0.5, 1.0, 2.0):
        K.base = lambda vd, n, ci, rni=0.25, vcm=0.6/0.7, t=tail: base0(vd, n, ci, rni, vcm).replace(f'nfin={2*n}\n', f'nfin={max(2, int(t*n))}\n', 1)
        for vcm in (0.5, 0.6, 0.7, 0.6/0.7, 1.0):
            g = K.decide('TT', 27, 0.7, 4400, ni, 2e-3, vcm=vcm)[1]; t = K.decide('TT', 27, 0.7, 4400, ni, 20e-6, vcm=vcm)[0]; res[f'{kf},{tail},{vcm:.3f}'] = dict(fins_x=kf, tail=tail, vcm=vcm, gmid=round(g/0.25, 2), t20=round(t, 1)); print(f'fins x{kf} tail {tail} vcm {vcm:.2f}: gm/Id {g/0.25:.2f} t20 {t:.1f}', flush=True)
        json.dump(res, open(OUT, 'w'), indent=1)
