"""What limits the row phase: ablations of rowphase.deck. usage: ablate.py OUT.json  (smallest half phase with gain <= 0.74 % and memory <= 1 unit, 20 ps grid; also from which T the gain criterion alone holds)"""
import json, os, sys
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); OUT = sys.argv[1]
sys.argv = ['x', os.path.expanduser('~/pdks/asap7_pdk_r1p7/models/hspice'), '/nix/store/w0z7nrbnj1f04qkk9kkig8r1s6ibfjaz-bsimcmg-osdi/bsimcmg.osdi', '/dev/null']
import rowphase as r
TS = [x*1e-12 for x in list(range(40, 320, 20))+[320, 360, 400, 500, 640]]; res = {}
def go(name, c, **k):
    ref, rz = r.run(c, 2e-9, **k)[0], r.run(c, 2e-9, X=r.ZERO, **k)[0]; rows, tg, tb = [], None, None
    for T in TS:
        v, vz, vf = r.run(c, T, **k)[0], r.run(c, T, X=r.ZERO, **k)[0], r.run(c, T, prev=r.FULL, **k)[0]; g = abs(((v-vz)-(ref-rz))/(ref-rz)); mm = abs(v-vf)/r.UNIT; rows.append((round(T*1e12), round(g, 4), round(mm, 2)))
        if g <= 0.0074 and tg is None: tg = T*1e12
        if g <= 0.0074 and mm <= 1.0: tb = T*1e12; break
    res[name] = dict(T_both_ps=tb, T_gain_only_ps=tg, rows=rows); print(f'{name:60s} both {tb} gain only {tg}', flush=True); json.dump(res, open(OUT, 'w'), indent=1)
for c in ('TT/27/0.7', 'SS/-40/0.63'):
    for nm, k in (('as reported', {}), ('reset 4x', dict(rst=25000)), ('sample 4x', dict(smp=4000)), ('reset 4x, sample 2x', dict(rst=25000, smp=2000)), ('reset 8x, sample 2x', dict(rst=50000, smp=2000)), ('no off bank', dict(off=0)), ('no off bank, reset 4x, sample 2x', dict(off=0, rst=25000, smp=2000)),
                  ('reset 4x, sample 2x, switch 0.7x', dict(rst=25000, smp=2000, fins=29)), ('reset 4x, sample 2x, switch 1.5x', dict(rst=25000, smp=2000, fins=61)), ('reset 4x, sample 2x, switch 2x', dict(rst=25000, smp=2000, fins=82)), ('reset 4x, sample 2x, switch 3x', dict(rst=25000, smp=2000, fins=123)), ('reset 4x, sample 2x, load 1.75', dict(rst=25000, smp=2000, wl=1.75))):
        go(f'{c} {nm}', c, **k)
