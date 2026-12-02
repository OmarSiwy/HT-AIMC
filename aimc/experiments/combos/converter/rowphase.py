"""Row phase of c06 on ASAP7 at transistor level (ngspice, BSIM-CMG): one column of one 64-row line with its row switches, MOS cell capacitors, sample and reset switches, hold capacitor and (optionally) row wires and level buses as RC.
usage: rowphase.py MODELS OSDI OUT.json   -> error of the sampled line against the half-phase length T (reset T, evaluate T), time to 0.74 % (4.9 tau, what compare7 sizes for) and to 1 product unit
Signed products in a 0.25 V window: P wires go rest -> level in the evaluate half, N wires level -> rest (precharged in the reset half), so both halves must settle. Row switch: PMOS slvt (levels are VDD-0.183 .. VDD, an NMOS does not conduct there);
compare7 gives 6,716 fins per switch per row = 26.2 per column; 30 off switches of the bank hang on each wire. Two whole cycles are simulated, the first with another vector, so memory is in. Gate edges 1.5 FO4, break before make.
Impedances are per column (one row switch serves 256 columns); 8 rows with one code are one group. Wire: N ladder sections of a piece driven at one end, each with its own line slice (so far columns are slower). Not in it: decoder (pipelined), mismatch, layout, kickback."""
import importlib.util, json, math, os, re, subprocess, sys, tempfile
A7 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'asap7')
MODELS, OSDI, OUT = sys.argv[1:4]; sys.argv = ['x', MODELS, OSDI, '/dev/null']
sp = importlib.util.spec_from_file_location('c7', os.path.join(A7, 'card7.py')); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
FO4 = {'TT/27/0.7': 8.1e-12, 'SS/-40/0.63': 10.0e-12, 'SS/125/0.63': 11.4e-12, 'FF/125/0.77': 7.25e-12}
# recalibrated c06 (812e919): C_line 14.14 pF, unit 29.1 fF, C_h 2.83 pF. One column of a 256-column row = fins/256 of the row switch.
CH, CUF, VTOP, UNIT, VL = 2.83e-12, 441, 0.183, 46.6e-6, 0.03
F0 = 41                                                         # fins of one row switch per column in compare7's sizing (10,500 per row)
A, B_, FULL, ZERO = ((1.0, 0.6, 0.3, 0.8), (0.9, 0.1, 0.2, 0.4)), ((0.2, 0.9, 1.0, 0.1), (0.5, 0.7, 0.3, 0.6)), ((1,)*4, (1,)*4), ((0,)*4, (0,)*4)
def deck(corner, T, fins=F0, wl=3.5, rw=0.0, cw=0.0, rb=0.0, K=256, N=1, smp=1000, rst=6250, off=30, prev=B_, X=A):
    """rw, cw: ohm and F of ONE row wire piece of K columns from its driver to its end; rb: ohm of the level bus seen by one group of 8 rows and K columns."""
    c, t, vd = corner.split('/'); vd = float(vd); e = 1.5*FO4[corner]; v0 = vd-VTOP; ta = 40e-12   # eval of cycle 1 at ta, reset of cycle 2 at ta+T, eval 2 at ta+2T, sample at ta+3T
    t1, t2, t3, ts = ta, ta+T, ta+2*T, ta+3*T; p = lambda x: f'{x*1e12:.2f}p'
    def ctl(on_in_eval):                                            # gate of a PMOS switch that is on in evaluate (1) or reset (0)
        ev = [(t1, t2), (t3, ts+200e-12)]; v = 0 if on_in_eval else vd; s = f'0 {vd if on_in_eval else 0} '; pts = [(0, vd if on_in_eval else 0)]
        for a, b in ev:                                             # break before make: turning off leads by e
            for tt, on in ((a, on_in_eval), (b, not on_in_eval)):
                if tt > ts+100e-12: continue
                t_ = tt-e if not on else tt; pts += [(t_, vd if on else 0), (t_+e, 0 if on else vd)]
        return ' '.join(f'{p(a)} {v}' for a, v in pts)
    b = f"rp\n{m.lib(c)}\n.temp {t}\n.option reltol=1e-4\nvdd vdd 0 {vd}\nvl0 vl0 0 {VL}\nvrest rest 0 {v0}\nvge ge 0 pwl({ctl(True)})\nvgr gr 0 pwl({ctl(False)})\n"
    b += f"vrst rst 0 pwl(0 {vd} {p(t1-e-1e-12)} {vd} {p(t1-1e-12)} 0 {p(t2-e-1e-12)} 0 {p(t2)} {vd} {p(t3-e-1e-12)} {vd} {p(t3-1e-12)} 0)\nvsm smpg 0 pwl(0 {vd} {p(ts)} {vd} {p(ts+e)} 0)\n"
    f1 = fins*8; g = 0
    for k in range(2):
        for x, xp in zip(X[k], prev[k]):
            n = g; g += 1; va, vb = v0+VTOP*xp, v0+VTOP*x
            tc = t2+T/2 if k == 0 else t1+T/2                       # the source changes code while its switch is off: P off in reset, N off in evaluate
            b += f"vlv{n} s{n} 0 pwl(0 {va} {p(tc)} {va} {p(tc+2e-12)} {vb})\n" + (f"Rb{n} s{n} lv{n} {rb*K}\n" if rb else f"Vb{n} s{n} lv{n} 0\n")
            b += f"Nl{n} w{n}_0 {'ge' if k == 0 else 'gr'} lv{n} vdd pmos_slvt l=20n nfin={f1}\nNr{n} w{n}_0 {'gr' if k == 0 else 'ge'} rest vdd pmos_slvt l=20n nfin={f1}\nvm{n} mid{n} 0 {v0+VTOP/2}\nNo{n} w{n}_0 vdd mid{n} vdd pmos_slvt l=20n nfin={max(1, off*f1)}\n"
            for s in range(N):
                b += (f"Rw{n}_{s} w{n}_{s} w{n}_{s+1} {rw*K/8/N}\n" if rw else f"Vw{n}_{s} w{n}_{s} w{n}_{s+1} 0\n")
                b += f"Nc{n}_{s} w{n}_{s+1} ln{s} w{n}_{s+1} w{n}_{s+1} pmos_slvt l=20n nfin={round(8*wl*CUF/N)}\n" + (f"Cw{n}_{s} w{n}_{s+1} 0 {cw*8/K/N}\n" if cw else '')
    for s in range(N):                                              # units not on a switching wire sit on a fixed rail
        b += f"Nf{s} vdd ln{s} vdd vdd pmos_slvt l=20n nfin={max(1, round((64*7-64*wl)*CUF/N))}\nCf{s} ln{s} 0 {0.31e-12/N}\nNrs{s} ln{s} rst vl0 0 nmos_rvt l=20n nfin={round(rst/N)}\nNsw{s} ln{s} smpg ch{s} 0 nmos_rvt l=20n nfin={round(smp/N)}\nCh{s} ch{s} 0 {CH/N}\nNof{s} ln{s} 0 0 0 nmos_rvt l=20n nfin={round(7*smp/N)}\n"
    b += f".tran 0.5p {p(ts+20e-12)}\n.control\npre_osdi {OSDI}\nset noaskquit\nset num_threads=1\nrun\n" + ''.join(f"meas tran vh{s} find v(ch{s}) at={p(ts-1e-12)}\n" for s in range(N)) + "quit\n.endc\n.end\n"
    return b
def run(corner, T, **k):
    with tempfile.TemporaryDirectory() as td:
        open(td+'/a.sp', 'w').write(deck(corner, T, **k)); r = subprocess.run(['ngspice', '-b', 'a.sp'], cwd=td, capture_output=True, text=True, timeout=900, env={**os.environ, 'OMP_NUM_THREADS': '1'}); o = r.stdout+r.stderr
    v = [float(x) for x in re.findall(r'^vh\d+\s*=\s*([-\d.eE+]+)', o, re.M)]; assert len(v) == k.get('N', 1), (corner, T, o[-1500:]); return v
TS = [x*1e-12 for x in (20, 30, 40, 60, 80, 100, 120, 160, 200, 250, 320, 400, 500, 640, 800, 1000, 1250, 1600, 2000, 2500, 3200, 4000, 5000)]
def need(corner, tol_gain=0.0074, tol_mem=1.0, **k):
    """smallest half-phase (reset = evaluate = T) with gain error <= tol_gain of the step and memory (vector before: full codes against B_) <= tol_mem units, worst section. Returns ps and the two errors at 80 ps."""
    N = k.get('N', 1); ref = run(corner, 4e-9, **k); rz = run(corner, 4e-9, X=ZERO, **k); out = []; e80 = None
    for T in TS:
        v, vz = run(corner, T, **k), run(corner, T, X=ZERO, **k); vf = run(corner, T, prev=FULL, **k)
        g = max(abs(((v[s]-vz[s])-(ref[s]-rz[s]))/(ref[s]-rz[s])) for s in range(N)); mm = max(abs(v[s]-vf[s])/UNIT for s in range(N)); out.append((T, g, mm))
        if abs(T-80e-12) < 1e-15: e80 = (g, mm)
        if g <= tol_gain and mm <= tol_mem: return dict(T_ps=T*1e12, gain_at_T=g, mem_at_T=mm, at80ps_gain=e80[0] if e80 else None, at80ps_mem_units=e80[1] if e80 else None)
    return dict(T_ps=None, gain_at_T=out[-1][1], mem_at_T=out[-1][2], at80ps_gain=e80[0], at80ps_mem_units=e80[1])
if __name__ == '__main__':
    res = {}
    def go(name, corner, **k):
        res[name] = need(corner, **k); print(name, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in res[name].items()}, flush=True); json.dump(res, open(OUT, 'w'), indent=1)
    for c in ('TT/27/0.7', 'SS/-40/0.63', 'FF/125/0.77', 'SS/125/0.63'):
        for f in (20, 41, 82, 164):
            go(f'ideal wires, {c}, load 3.5, {f} fins', c, wl=3.5, fins=f)
    for c in ('TT/27/0.7', 'SS/-40/0.63', 'FF/125/0.77'): go(f'ideal wires, {c}, load 1.75, 41 fins', c, wl=1.75); go(f'ideal wires, {c}, load 7, 41 fins', c, wl=7.0)
    # wire: r, c per um of one row wire on M7+M9 (ORFS setRC, half density, 7.0 um row): 0.109 ohm/um, 12.9 fF/um; centre-driven piece of 2*lw um = 2*lw/7 columns
    for lw in (30, 60, 120, 240, 900): go(f'wire {lw} um from the driver, TT, load 3.5', 'TT/27/0.7', wl=3.5, N=5, K=max(1, round(lw/7.0)), rw=0.109*lw, cw=12.9e-15*lw)
    for lw in (60, 240): go(f'wire {lw} um, SS/-40, load 3.5', 'SS/-40/0.63', wl=3.5, N=5, K=max(1, round(lw/7.0)), rw=0.109*lw, cw=12.9e-15*lw)
    for lw in (60, 240): go(f'wire {lw} um, TT, load 3.5, 4x switch', 'TT/27/0.7', wl=3.5, fins=164, N=5, K=max(1, round(lw/7.0)), rw=0.109*lw, cw=12.9e-15*lw)
    for lw in (60, 240): go(f'wire {lw} um, TT, load 1.75, 4x switch', 'TT/27/0.7', wl=1.75, fins=164, N=5, K=max(1, round(lw/7.0)), rw=0.109*lw, cw=12.9e-15*lw)
