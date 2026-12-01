# C-V of a MOS capacitor (drain=source=body at V=0, gate swept) from the charge-current slope of a slow ramp, and gate leakage. ASAP7 and sky130.
import json, math, os, re, subprocess, sys, tempfile
sys.path.insert(0, sys.argv[1]+'/study/asap7'); OSDI = sys.argv[2]
def run(deck, files=()):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.sp','w').write(deck); open(d+'/.spiceinit','w').write('set ngbehavior=hsa\nset skywaterpdk\nset ng_nomodcheck\noption noinit\noption klu\n')
        r = subprocess.run(['ngspice','-b','a.sp'],cwd=d,capture_output=True,text=True,timeout=280); 
        f = d+'/o.txt'; return (open(f).read() if os.path.exists(f) else ''), r.stdout+r.stderr
def lines(txt): return [list(map(float,l.split())) for l in txt.splitlines() if re.match(r'\s*[-\d]',l)]
def asap(dev, typ, T, vmax):
    import importlib.util; sys.argv = ['x', os.path.expanduser('~/pdks/asap7_pdk_r1p7/models/hspice'), OSDI, '/dev/null']; spec = importlib.util.spec_from_file_location('c7', A7); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    s = 1 if typ=='n' else -1
    deck = f"moscap\n{m.lib('TT')}\n.temp {T}\nvg g 0 dc 0 ac 1\nNx 0 g 0 0 {dev} l=20n nfin=100\n.control\npre_osdi {OSDI}\ndc vg {-vmax} {vmax} 0.05\n" \
           f"let ig = -i(vg)\nwrdata o.txt ig\n.endc\n.end\n"
    o, log = run(deck); ig = lines(o)
    ac = []
    for k in range(int(round(2*vmax/0.05))+1):
        v = -vmax+0.05*k; o2, _ = run(f"moscap\n{m.lib('TT')}\n.temp {T}\nvg g 0 dc {v} ac 1\nNx 0 g 0 0 {dev} l=20n nfin=100\n.control\npre_osdi {OSDI}\nac lin 1 1e8 1e8\nlet c=imag(-i(vg))/(2*3.14159265358979*1e8)\nprint c > o.txt\nprint c\n.endc\n.end\n")
        mm = re.search(r'c\s*=\s*([-\d.eE+]+)', run.__doc__ or '') if False else re.search(r'c\s*=\s*([-\d.eE+]+)', _)
        ac.append((v, float(mm.group(1)) if mm else float('nan')))
    return ac, ig
A7 = sys.argv[1]+'/study/asap7/card7.py'
if __name__ == '__main__':
    for dev, typ in (('nmos_rvt','n'), ('nmos_lvt','n'), ('pmos_rvt','p')):
        ac, ig = asap(dev, typ, 27, 0.7)
        c = {round(v,2): x for v, x in ac}
        print('ASAP7', dev, 'C fF per 100 fins, L 20 nm:', {v: round(x*1e15,2) for v, x in list(c.items())}, flush=True)
        print('   gate leakage A/100 fins at +0.7, -0.7:', [f'{r[-1]:.2e}' for r in (ig[0], ig[-1])], flush=True)
