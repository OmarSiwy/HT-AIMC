"""StrongARM of comparator7.py with three things it does not check (converter combo): the coarse comparator's size, reset between decisions, and effective gm/Id of the input pair for the noise formula.
usage: comp_c.py MODELS OSDI OUT.json   Own deck from comparator7.deck: same topology (input pair nmos_lvt ni, tail 2 ni, rvt latch, pmos reset ni/4 on x, y, on, op), ngspice with num_threads=1.
(a) decision time at CINT/fins for the coarse comparator (1/16 of the fine one, same 0.667 fins/fF) and the fine one; (b) two decisions: after a decision with +200 mV input the next one has -20 uV, reset time swept: does the second decide the right way and how late; (c) gm/Id effective: difference at x-y over vid at the moment the common mode has dropped 0.25 V (compare7 assumes 12)."""
import importlib.util, json, os, re, subprocess, sys, tempfile
A7 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'asap7'); MODELS, OSDI, OUT = sys.argv[1:4]; sys.argv = ['x', MODELS, OSDI, '/dev/null']
sp = importlib.util.spec_from_file_location('c7', os.path.join(A7, 'card7.py')); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
def base(vd, ni, ci, rni=0.25, vcm=0.6/0.7):                # rni: reset device fins as a fraction of ni
    return f"""Nt t clk 0 0 nmos_lvt l=20n nfin={2*ni}
Na x ip t 0 nmos_lvt l=20n nfin={ni}
Nb y in t 0 nmos_lvt l=20n nfin={ni}
Nc on op x 0 nmos_rvt l=20n nfin={ni}
Nd op on y 0 nmos_rvt l=20n nfin={ni}
Ne on op vdd vdd pmos_rvt l=20n nfin={ni}
Nf op on vdd vdd pmos_rvt l=20n nfin={ni}
Nr1 x clk vdd vdd pmos_rvt l=20n nfin={max(2, int(rni*ni))}
Nr2 y clk vdd vdd pmos_rvt l=20n nfin={max(2, int(rni*ni))}
Nr3 on clk vdd vdd pmos_rvt l=20n nfin={max(2, int(rni*ni))}
Nr4 op clk vdd vdd pmos_rvt l=20n nfin={max(2, int(rni*ni))}
Cx x 0 {ci}f
Cy y 0 {ci}f
Co on 0 20f
Cp op 0 20f
"""
def go(deck, keys):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.sp', 'w').write(deck); r = subprocess.run(['ngspice', '-b', 'a.sp'], cwd=d, capture_output=True, text=True, timeout=250, env={**os.environ, 'OMP_NUM_THREADS': '1'}); o = r.stdout+r.stderr
    return [float((re.search(rf'^{k}\s*=\s*([-\d.eE+]+)', o, re.M) or [0, 'nan'])[1]) for k in keys], o
def decide(c, T, vd, ci, ni, vid, vcm=0.6/0.7, dsign=False):
    dk = f"c\n{m.lib(c)}\n.temp {T}\nvdd vdd 0 {vd}\nvclk clk 0 pulse(0 {vd} 50p 4p 4p 600p 1200p)\n.option reltol=1e-4\n{base(vd, ni, ci)}vip ip 0 {vcm*vd+vid/2}\nvin in 0 {vcm*vd-vid/2}\n.control\npre_osdi {OSDI}\nset noaskquit\nset num_threads=1\ntran 0.2p 900p\nlet d=abs(v(on)-v(op))\nmeas tran td trig v(clk) val={vd/2} rise=1 targ d val={vd/2} rise=1\nlet xy=v(x)-v(y)\nlet cm=0.5*(v(x)+v(y))\nmeas tran g1 find xy when cm={vd-0.25} fall=1\nlet so=v(on)-v(op)\nmeas tran sgn find so at=600p\nquit\n.endc\n.end\n"
    (td, g1, sg), o = go(dk, ('td', 'g1', 'sgn')); return (sg, td*1e12) if dsign else (td*1e12, abs(g1)/vid)
def memory(c, T, vd, ci, ni, tr, rni, vid2=-20e-6):
    # decision 1: +200 mV, then reset for tr, then decision 2 with vid2
    e = 50+300+4; dk = f"c\n{m.lib(c)}\n.temp {T}\nvdd vdd 0 {vd}\nvclk clk 0 pulse(0 {vd} 50p 4p 4p 296p {300+tr}p)\n.option reltol=1e-4\n{base(vd, ni, ci, rni)}vd1 ip 0 {0.6/0.7*vd} pwl(0 {0.6/0.7*vd+0.1} 350p {0.6/0.7*vd+0.1} 352p {0.6/0.7*vd+vid2/2})\nvd2 in 0 {0.6/0.7*vd} pwl(0 {0.6/0.7*vd-0.1} 350p {0.6/0.7*vd-0.1} 352p {0.6/0.7*vd-vid2/2})\n".replace(f"vd1 ip 0 {0.6/0.7*vd} pwl", "vd1 ip 0 pwl").replace(f"vd2 in 0 {0.6/0.7*vd} pwl", "vd2 in 0 pwl")
    t2 = 50+300+tr+4; dk += f".control\npre_osdi {OSDI}\nset noaskquit\nset num_threads=1\ntran 0.2p {50+300+tr+300}p\nlet s=v(on)-v(op)\nmeas tran sf find s at={t2+250}p\nlet d=abs(s)\nmeas tran td2 trig v(clk) val={vd/2} rise=2 targ d val={vd/2} rise=2\nquit\n.endc\n.end\n"
    (sf, td2), o = go(dk, ('sf', 'td2')); return sf, (td2*1e12 if td2 == td2 else None)
if __name__ == '__main__':
    res = {}
    for nm, ci, ni in (('fine 4400/2933', 4400, 2933), ('coarse 275/183', 275, 183)):
        for c, T, vd in (('TT', 27, 0.7), ('SS', -40, 0.63), ('FF', 125, 0.77)):
            r = {}
            for vid in (20e-3, 2e-3, 0.4e-3, 0.1e-3, 0.02e-3): td, g = decide(c, T, vd, ci, ni, vid); r[f'{vid*1e6:.0f}uV'] = round(td, 1)
            td, g = decide(c, T, vd, ci, ni, 2e-3); r['xy_gain_at_0.25V_drop'] = round(g, 2); r['gm_over_id_eff'] = round(g/0.25, 2)
            res[f'{nm} {c}'] = r; print(nm, c, T, vd, r, flush=True)
    for nm, ci, ni in (('fine 4400/2933', 4400, 2933), ('coarse 275/183', 275, 183)):
        sgn, t0 = decide('TT', 27, 0.7, ci, ni, -20e-6, dsign=True); res[f'{nm} reference sign for -20 uV'] = sgn; print(nm, 'fresh decision at -20 uV: sign of on-op', sgn, 'time', t0, flush=True)
        for tr in (20, 40, 80, 120, 160, 200, 300):
            for rni in (0.25, 1.0): s, t2 = memory('TT', 27, 0.7, ci, ni, tr, rni); res[f'{nm} reset {tr} ps rni {rni}'] = dict(correct=(s*sgn > 0) if s == s else None, td2_ps=t2, fresh_ps=t0); print(nm, 'reset', tr, 'ps rni', rni, 'second decision', 'correct' if s*sgn > 0 else 'WRONG' if s*sgn < 0 else s, 'td2', t2, 'fresh', t0, flush=True)
    for vcm in (0.35, 0.45, 0.5, 0.55, 0.6, 0.6/0.7*1.0, 0.95):
        for ci, ni in ((4400, 2933),):
            td, g = decide('TT', 27, 0.7, ci, ni, 2e-3, vcm=vcm); t20, _ = decide('TT', 27, 0.7, ci, ni, 20e-6, vcm=vcm); res[f'vcm {vcm:.2f} VDD'] = dict(gm_over_id_eff=round(g/0.25, 2), t20uV_ps=round(t20, 1), t2mV=round(td, 1)); print('vcm %.2f VDD: gm/Id eff %.2f, decision at 20 uV %.1f ps' % (vcm, g/0.25, t20), flush=True)
    json.dump(res, open(OUT, 'w'), indent=1)
