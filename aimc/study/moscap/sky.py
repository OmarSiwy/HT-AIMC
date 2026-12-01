import sys, re, subprocess, tempfile, os
sys.path.insert(0, sys.argv[1]+'/flow'); import flow
from pathlib import Path; L = Path(os.environ['PDK_ROOT'])/'sky130A/libs.tech/ngspice/sky130.lib.spice'
import inspect
sec = flow.section_text(L, 'tt') if 'section_text' in dir(flow) else None
def cv(line, Vs, pre=''):
    out = {}
    for v in Vs:
        d = tempfile.mkdtemp(); open(d+'/.spiceinit','w').write('set ngbehavior=hsa\nset skywaterpdk\nset ng_nomodcheck\noption noinit\noption klu\n')
        open(d+'/a.sp','w').write(f"moscap\n{sec}\n.temp 27\nvg g 0 dc {v} ac 1\n{line}\n.control\nac lin 1 1e6 1e6\nlet c=imag(-i(vg))/(2*3.14159265*1e6)\nprint c\n.endc\n.end\n")
        r = subprocess.run(['ngspice','-b','a.sp'], cwd=d, capture_output=True, text=True, timeout=250); t = r.stdout+r.stderr
        m = re.search(r'c\s*=\s*([-\d.eE+]+)', t); out[v] = float(m.group(1)) if m else t[-300:]
    return out
for name, line, area in (('nfet_01v8 W=10 L=10 (D=S=B=0)', 'xn 0 g 0 0 sky130_fd_pr__nfet_01v8 w=10 l=10', 100.), ('nfet_01v8_lvt W=10 L=10', 'xn 0 g 0 0 sky130_fd_pr__nfet_01v8_lvt w=10 l=10', 100.), ('pfet_01v8 W=10 L=10 (D=S=B=0)', 'xn 0 g 0 0 sky130_fd_pr__pfet_01v8 w=10 l=10', 100.)):
    r = cv(line, (-1.8, -0.9, 0.0, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8))
    print(name, {v: (round(c*1e15/area, 2) if isinstance(c, float) else c[:80]) for v, c in r.items()}, 'fF/um2')
