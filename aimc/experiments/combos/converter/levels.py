"""Worst level of the row switch, in the settling deck of row2.py (PMOS slvt, gate at 0 V, levels VDD-0.183..VDD). usage: levels.py OUT.json
(a) DC resistance per fin at levels 0, 8, 16, 24, 31 of 31 with 1 mV across: PMOS slvt, PMOS rvt, and the T-gate (n + p, 1 fin each) of both, against compare7's card value (n||p at full gate drive).
(b) settling with every P group at ONE code and the N groups at zero (no sign cancellation), the previous vector all zero and all full; then the same with every N group at that code and P at zero. The gain error is against the step of that code; memory is the difference between the two previous vectors."""
import json, os, subprocess, sys, tempfile, re
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); OUT = sys.argv[1]
sys.argv = ['x', os.path.expanduser('~/pdks/asap7_pdk_r1p7/models/hspice'), '/nix/store/w0z7nrbnj1f04qkk9kkig8r1s6ibfjaz-bsimcmg-osdi/bsimcmg.osdi', '/dev/null']
import rowphase as r
card = json.load(open(os.path.join(r.A7, 'card7.json')))['data']; res = dict(R={}, settle={}); CORN = ('TT/27/0.7', 'SS/-40/0.63', 'FF/125/0.77')
for c in CORN:
    p, t, vd = c.split('/'); vd = float(vd); k = card[c]; rc = 1/(1/k['ronn']+1/k['ronp']); out = {}
    for lv in (0, 8, 16, 24, 31):
        v = vd-r.VTOP+r.VTOP*lv/31; b = f"r\n{r.m.lib(p)}\n.temp {t}\nvdd vdd 0 {vd}\n"
        for i, vv in enumerate((v, vd/2)):
            for d in ('slvt', 'rvt'): b += f"vp{i}{d} a{i}{d} 0 {vv+0.0005}\nvq{i}{d} b{i}{d} 0 {vv-0.0005}\nNp{i}{d} a{i}{d} 0 b{i}{d} vdd pmos_{d} l=20n nfin=1\nvr{i}{d} c{i}{d} 0 {vv+0.0005}\nvs{i}{d} d{i}{d} 0 {vv-0.0005}\nNn{i}{d} c{i}{d} vdd d{i}{d} 0 nmos_{d} l=20n nfin=1\n"
        keys = [f'{a}{i}{d}' for i in (0, 1) for d in ('slvt', 'rvt') for a in ('p', 'n')]; b += f".control\npre_osdi {r.OSDI}\nset noaskquit\nset num_threads=1\nop\n" + ''.join(f"let x{q}=abs(i(v{'p' if q[0] == 'p' else 'r'}{q[1:]}))\nprint x{q}\n" for q in keys)+"quit\n.endc\n.end\n"
        with tempfile.TemporaryDirectory() as td:
            open(td+'/a.sp', 'w').write(b); o = subprocess.run(['ngspice', '-b', 'a.sp'], cwd=td, capture_output=True, text=True, timeout=100, env={**os.environ, 'OMP_NUM_THREADS': '1'}); o = o.stdout+o.stderr
        I = {q: float(re.search(rf'^x{q} = ([-\d.eE+]+)', o, re.M).group(1)) for q in keys}; R = lambda *a: round(1e-3/sum(I[x] for x in a)/rc, 2)
        out[lv] = dict(V=round(v, 3), pmos_slvt=R('p0slvt'), pmos_rvt=R('p0rvt'), tg_slvt=R('p0slvt', 'n0slvt'), tg_rvt=R('p0rvt', 'n0rvt'))
    out['VDD/2'] = dict(pmos_slvt=R('p1slvt'), pmos_rvt=R('p1rvt'), tg_slvt=R('p1slvt', 'n1slvt'), tg_rvt=R('p1rvt', 'n1rvt')); res['R'][c] = out
    print(c, 'card n||p', round(rc), 'ohm/fin pair; resistance per fin (pair for T-gate) over the card value:'); [print('  ', a, b) for a, b in out.items()]
json.dump(res, open(OUT, 'w'), indent=1)
TS = [x*1e-12 for x in list(range(60, 320, 20))+[320, 360, 400, 500]]; Z = (0,)*4
for c in CORN:
    rt = 2e-9 if '125' not in c else 0.8e-9
    for f in (41, 61):
        for side in 'PN':
            for lv in (8, 16, 24, 31):
                q = (lv/31,)*4; X = (q, Z) if side == 'P' else (Z, q); k = dict(fins=f, rst=25000, smp=2000); ref, rz = r.run(c, rt, X=X, prev=r.ZERO, **k)[0], r.run(c, rt, X=r.ZERO, prev=r.ZERO, **k)[0]; tg = tm = None
                for T in TS:
                    v, vz, vf = r.run(c, T, X=X, prev=r.ZERO, **k)[0], r.run(c, T, X=r.ZERO, prev=r.ZERO, **k)[0], r.run(c, T, X=X, prev=r.FULL, **k)[0]
                    if tg is None and abs(((v-vz)-(ref-rz))/(ref-rz)) <= 0.0074: tg = round(T*1e12)
                    if tm is None and abs(v-vf)/r.UNIT <= 1.0: tm = round(T*1e12)
                    if tg and tm: break
                res['settle'][f'{c} {f} {side} level {lv}'] = (tg, tm); print(c, f, side, lv, 'gain', tg, 'memory', tm, flush=True); json.dump(res, open(OUT, 'w'), indent=1)
