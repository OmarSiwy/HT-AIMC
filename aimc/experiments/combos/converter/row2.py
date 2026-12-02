"""Row-phase table used by compare_c: reset 25,000 and sample 2,000 fins per line/node (the first table used 6,250 and 1,000, which was what limited it: ablate.py). usage: row2.py OUT.json. Reference for the gain error: 2 ns at 27 and -40 C, 0.8 ns at 125 C (line leakage, tested here first: drift of the sampled line with all-zero codes between T = 0.4, 0.8, 1.6 and 3.2 ns)."""
import json, os, sys
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); OUT = sys.argv[1]
sys.argv = ['x', os.path.expanduser('~/pdks/asap7_pdk_r1p7/models/hspice'), '/nix/store/w0z7nrbnj1f04qkk9kkig8r1s6ibfjaz-bsimcmg-osdi/bsimcmg.osdi', '/dev/null']
import rowphase as r
res = dict(table={}, rows={}, leak={})
for c in ('FF/125/0.77', 'FF/27/0.77', 'SS/125/0.63', 'TT/27/0.7'):
    r.FO4.setdefault('FF/27/0.77', 7.0e-12); res['leak'][c] = {f'{T}': round(r.run(c, T*1e-12, X=r.ZERO, rst=25000, smp=2000)[0]/r.UNIT, 1) for T in (400, 800, 1600, 3200)}; print('zero-code line, units, against T:', c, res['leak'][c], flush=True)
TS = [x*1e-12 for x in list(range(40, 320, 20))+[320, 360, 400, 500, 640]]
for c, rt in (('TT/27/0.7', 2e-9), ('SS/-40/0.63', 2e-9), ('FF/125/0.77', 0.8e-9), ('SS/125/0.63', 0.8e-9)):
    for f in (20, 29, 41, 61, 82, 123, 164):
        k = dict(fins=f, rst=25000, smp=2000); ref, rz = r.run(c, rt, **k)[0], r.run(c, rt, X=r.ZERO, **k)[0]; rows, ok = [], None
        for T in TS:
            v, vz, vf = r.run(c, T, **k)[0], r.run(c, T, X=r.ZERO, **k)[0], r.run(c, T, prev=r.FULL, **k)[0]; g = abs(((v-vz)-(ref-rz))/(ref-rz)); mm = abs(v-vf)/r.UNIT; rows.append((round(T*1e12), round(g, 4), round(mm, 2)))
            if g <= 0.0074 and mm <= 1.0: ok = T*1e12; break
        res['table'].setdefault(c, {})[f] = ok; res['rows'][f'{c} {f}'] = rows; print(c, f, ok, rows[-1], flush=True); json.dump(res, open(OUT, 'w'), indent=1)
