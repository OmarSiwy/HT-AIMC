"""ASAP7 gate-capacitor C-V at every corner, temperature and device, gate swept, D=S=B tied to 0; one ngspice run per device set (ac at 1 GHz per point). usage: cv7.py MODELS OSDI OUT.json
Reports, per device/corner/T, the widest gate window [Vlo, 0.70] V in which C stays within +-2 %, +-5 %, +-10 % of its midpoint; C at 0.70 V per 100 fins; the gate leakage at 0.70 V (dc)."""
import importlib.util, json, os, re, subprocess, sys, tempfile
MODELS, OSDI, OUT = sys.argv[1:4]
H = os.path.dirname(os.path.abspath(__file__))
sys.argv = ['x', MODELS, OSDI, '/dev/null']; sp = importlib.util.spec_from_file_location('c7', os.path.join(H, '..', 'asap7', 'card7.py')); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
VS = [round(0.05*k, 2) for k in range(15)]                                    # 0 .. 0.70
def cv(dev, c, T):
    s = '-' if dev.startswith('p') else ''
    deck = f"cv\n{m.lib(c)}\n.temp {T}\nvg g 0 dc 0 ac 1\nNx 0 g 0 0 {dev} l=20n nfin=100\n.control\npre_osdi {OSDI}\nset noaskquit\n"
    for v in VS:
        deck += f"alter vg dc = {s}{v}\nac lin 1 1e9 1e9\nlet c=imag(-i(vg))/(2*3.14159265358979*1e9)\nprint c\nop\nlet ig=abs(i(vg))\nprint ig\n"
    deck += "quit\n.endc\n.end\n"
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.sp', 'w').write(deck); r = subprocess.run(['ngspice', '-b', 'a.sp'], cwd=d, capture_output=True, text=True, timeout=250); t = r.stdout+r.stderr
    C = [abs(float(x)) for x in re.findall(r'^\s*c\s*=\s*([-+\d.eE]+)', t, re.M)]; I = [float(x) for x in re.findall(r'^\s*ig\s*=\s*([-+\d.eE]+)', t, re.M)]
    assert len(C) == len(VS) and len(I) == len(VS), (dev, c, T, len(C), t[-500:])
    return C, I
def window(C, tol):
    for lo in range(len(VS)):                                                   # lowest start so that [lo, 0.70] spans C within +-tol of its midrange
        seg = C[lo:]; mid = (max(seg)+min(seg))/2
        if (max(seg)-min(seg))/2/mid <= tol: return VS[lo]
    return None
def cv_comp_rvt(c, T, vdd=0.70):
    """Complementary grounded MOSCAP: nmos_rvt (D=S=B=0) || pmos_rvt (D=S=B=vdd) across [0, vdd]."""
    deck = (
        f"cv_comp\n{m.lib(c)}\n.temp {T}\nvdd vdd 0 {vdd}\nvg g 0 dc 0 ac 1\n"
        f"Nn 0 g 0 0 nmos_rvt l=20n nfin=100\nNp vdd g vdd vdd pmos_rvt l=20n nfin=100\n"
        f".control\npre_osdi {OSDI}\nset noaskquit\n"
    )
    for v in VS:
        deck += f"alter vg dc = {v}\nac lin 1 1e9 1e9\nlet c=imag(-i(vg))/(2*3.14159265358979*1e9)\nprint c\nop\nlet ig=abs(i(vg))\nprint ig\n"
    deck += "quit\n.endc\n.end\n"
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.sp', 'w').write(deck); r = subprocess.run(['ngspice', '-b', 'a.sp'], cwd=d, capture_output=True, text=True, timeout=250); t = r.stdout+r.stderr
    C = [abs(float(x)) for x in re.findall(r'^\s*c\s*=\s*([-+\d.eE]+)', t, re.M)]; I = [float(x) for x in re.findall(r'^\s*ig\s*=\s*([-+\d.eE]+)', t, re.M)]
    assert len(C) == len(VS) and len(I) == len(VS), ('comp_rvt', c, T, len(C), t[-500:])
    return C, I
if __name__ == '__main__':
    out = {}
    for dev in ('nmos_rvt', 'nmos_lvt', 'nmos_slvt', 'pmos_rvt', 'pmos_lvt', 'pmos_slvt'):
        for c in ('TT', 'SS', 'FF'):
            for T in (-40, 27, 125):
                C, I = cv(dev, c, T); out[f'{dev}/{c}/{T}'] = dict(C_fF_per_100fins=[x*1e15 for x in C], Ig_A_at_0p7=I[-1], win2=window(C, .02), win5=window(C, .05), win10=window(C, .10))
        k = [f'{dev}/{c}/{T}' for c in ('TT', 'SS', 'FF') for T in (-40, 27, 125)]
        print(dev, 'C at 0.7 V, fF per 100 fins:', [round(out[x]['C_fF_per_100fins'][-1], 2) for x in k], '| flat window start (+-2%, +-5%, +-10%):', [(out[x]['win2'], out[x]['win5'], out[x]['win10']) for x in k], '| Ig A:', [f"{out[x]['Ig_A_at_0p7']:.1e}" for x in k], flush=True)
    for c in ('TT', 'SS', 'FF'):
        vdd = 0.63 if c == 'SS' else (0.77 if c == 'FF' else 0.70)
        for T in (-40, 27, 125):
            C, I = cv_comp_rvt(c, T, vdd); mid = (max(C)+min(C))/2; flat_pct = (max(C)-min(C))/(2*mid)*100
            out[f'comp_rvt/{c}/{T}'] = dict(C_fF_per_200fins=[x*1e15 for x in C], Ig_A_at_0p7=I[-1], full_rail_flat_pct=flat_pct, win5=window(C, .05), win10=window(C, .10))
    json.dump(dict(vs=VS, data=out), open(OUT, 'w'), indent=1)
