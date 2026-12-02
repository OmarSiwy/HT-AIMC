"""Row phase with the row wire in it, reset 25,000 and sample 2,000 fins (as row2.py). usage: wires.py OUT.json. Wire: M7+M9 at half density of a 7.0 um row, 0.109 ohm/um and 12.9 fF/um [ORFS setRC]; lw = distance from the driver to the far column."""
import json, os, sys
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); OUT = sys.argv[1]
sys.argv = ['x', os.path.expanduser('~/pdks/asap7_pdk_r1p7/models/hspice'), '/nix/store/w0z7nrbnj1f04qkk9kkig8r1s6ibfjaz-bsimcmg-osdi/bsimcmg.osdi', '/dev/null']
import rowphase as r
res = {}; TS = [x*1e-12 for x in (80, 100, 120, 140, 160, 180, 200, 240, 280, 320, 400, 500, 640, 800, 1000)]
for c, lw, f in (('TT/27/0.7', 30, 82), ('TT/27/0.7', 60, 82), ('TT/27/0.7', 60, 164), ('SS/-40/0.63', 60, 82), ('TT/27/0.7', 120, 82), ('TT/27/0.7', 240, 82)):
    k = dict(fins=f, rst=25000, smp=2000, wl=3.5, N=4, K=max(1, round(lw/7.0)), rw=0.109*lw, cw=12.9e-15*lw); ref, rz = r.run(c, 1.6e-9, **k), r.run(c, 1.6e-9, X=r.ZERO, **k); ok = None
    for T in TS:
        v, vz, vf = r.run(c, T, **k), r.run(c, T, X=r.ZERO, **k), r.run(c, T, prev=r.FULL, **k); g = max(abs(((a-b)-(x-y))/(x-y)) for a, b, x, y in zip(v, vz, ref, rz)); mm = max(abs(a-b)/r.UNIT for a, b in zip(v, vf))
        if g <= 0.0074 and mm <= 1.0: ok = T*1e12; break
    res[f'{c} lw {lw} um fins {f}'] = dict(T_ps=ok, gain=g, mem=mm); print(c, lw, f, ok, round(g, 4), round(mm, 2), flush=True); json.dump(res, open(OUT, 'w'), indent=1)
