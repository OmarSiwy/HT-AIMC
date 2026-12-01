"""Energy of the two cells a carry-save digital column is made of, from the extracted ASAP7 RVT netlist (TT, 0.7 V, 27 C). usage: energy.py CELLS_SP MODELS OSDI OUT.json
DFF: energy per clock cycle with D held, and with D toggling every cycle. FA: energy per random input change (24 changes of a fixed sequence), outputs loaded with 1 fF each."""
import importlib.util, json, os, re, subprocess, sys, tempfile
SP, MODELS, OSDI, OUT = sys.argv[1:5]; sys.argv = ['x', MODELS, OSDI, '/dev/null']
spec = importlib.util.spec_from_file_location('c7', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'card7.py')); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
L = open(SP).read().split('\n')
def fix(l): return l.replace('%', '_')
def block(i):
    j = next(k for k in range(i, len(L)) if L[k].lower().startswith('.ends')); out = []
    for l in L[i:j+1]:
        l = fix(re.sub(r'\$.*', '', l).rstrip())
        if l.startswith('*') or not l: continue
        if l.startswith('+') and out: out[-1] += ' '+l[1:]; continue
        out.append(l)
    r = []
    for l in out:
        if l[0] in 'Mm': t = l.split(); nf = re.search(r'nfin=(\d+)', l, re.I); r.append(f"N{t[0]} {' '.join(t[1:5])} {t[5]} l=20n nfin={nf.group(1)}")
        else: r.append(l)
    return '\n'.join(r)
def cell(name):
    ids = [k for k, l in enumerate(L) if l.lower().startswith(f'.subckt {name.lower()} ') or l.lower().startswith(f'.subckt pm_{name.lower()}%')]
    return '\n'.join(block(k) for k in ids)
def run(body, tend):
    d = f"e\n{m.lib('TT')}\n.temp 27\n{body}\n.control\npre_osdi {OSDI}\nset noaskquit\ntran 0.2p {tend}p uic\nmeas tran q integ i(vdd) from=800p to={tend}p\nprint q\nquit\n.endc\n.end\n"
    with tempfile.TemporaryDirectory() as t:
        open(t+'/a.sp', 'w').write(d); o = subprocess.run(['ngspice', '-b', 'a.sp'], cwd=t, capture_output=True, text=True, timeout=250); o = o.stdout+o.stderr
    v = re.findall(r'\bq\s*=\s*([-\d.eE+]+)', o); assert v, o[-700:]; return abs(float(v[-1]))*0.7
P = 'Vdd VDD 0 pwl(0 0 60p 0.7)\n'
def dff(toggle, n=14, per=400):
    dpwl = ' '.join(f'{k*per+10+10}p {0.7*(k%2) if toggle else 0}' for k in range(n)) ; dl = []
    v = 0
    for k in range(n): nv = (0.7*(k%2) if toggle else 0); dl += [f'{k*per+100}p {v}', f'{k*per+104}p {nv}']; v = nv
    body = P+cell('DFFHQNx1_ASAP7_75t_R')+f"\nX1 0 VDD clk d qn DFFHQNx1_ASAP7_75t_R\nVclk clk 0 pulse(0 0.7 20p 5p 5p {per/2-5}p {per}p)\nVd d 0 pwl(0 0 {' '.join(dl)})\nCl qn 0 1f"
    return run(body, n*per)/(n-2)
def fa(n=40, per=200):
    import random; random.seed(3); seq = [[random.randint(0, 1) for _ in range(3)] for _ in range(n)]; src = []
    for k, nm in enumerate('ABC'):
        pts, v = [], 0
        for i, s in enumerate(seq): pts += [f'{i*per+820}p {v}', f'{i*per+824}p {0.7*s[k]}']; v = 0.7*s[k]
        src.append(f"V{nm} {nm.lower()} 0 pwl(0 0 {' '.join(pts)})")
    ch = sum(1 for a, b in zip(seq[4:], seq[5:]) if a != b)
    body = P+cell('FAx1_ASAP7_75t_R')+'\nX1 0 VDD a b ci con sn FAx1_ASAP7_75t_R\n'+'\n'.join(src).replace('c 0 pwl', 'ci 0 pwl').replace('VC c', 'VC ci')+'\nC1 con 0 1f\nC2 sn 0 1f'
    body = body.replace('VC ci 0', 'VC ci 0'); return run(body, n*per)/max(1, ch)
if __name__ == '__main__':
    r = dict(dff_hold_fJ=dff(False)*1e15, dff_toggle_fJ=dff(True)*1e15, fa_per_change_fJ=fa()*1e15, note='TT 0.7 V 27 C, extracted netlists, 1 fF loads'); print(r); json.dump(r, open(OUT, 'w'), indent=1)
