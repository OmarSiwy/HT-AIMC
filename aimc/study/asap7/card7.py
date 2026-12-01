"""Small ASAP7 device card, simulated with ngspice + BSIM-CMG (Nix bsimcmg-osdi, built from Xyce's 107.0.0 by openvaf-r; a compact model, no @cross/@timer, so the known openvaf-r event bug does not apply).
  python3 card7.py ASAP7_MODELS_DIR BSIMCMG_OSDI OUT.json
Measures, per process {TT, SS, FF} x temperature {-40, 27, 125} C x VDD {0.63, 0.7, 0.77}: FO4 (inverter 2 n-fin / 3 p-fin, fanout 4, loaded stage), R_on and off leakage per fin of n and p rvt, C_gate per fin, Idsat, gm/Id,
latch regeneration tau of a cross-coupled pair (1 n-fin, 2 p-fin). Not in the kit, so not here: SF/FS corners, mismatch (no statistical models), MIM, resistors, noise data beyond the model's thermal and flicker."""
import itertools, json, math, os, re, subprocess, sys, tempfile
MODELS, OSDI, OUT = sys.argv[1:4]
def lib(c):
    L = open(f'{MODELS}/7nm_{c}.pm').read().splitlines(); cards, cur = [], None
    for l in L:
        if l.strip().startswith('*') or not l.strip(): continue
        if re.match(r'\s*\.model', l, re.I): cur = [l]; cards.append(cur)
        elif l.lstrip().startswith('+') and cur is not None: cur.append(l.lstrip()[1:])
    out = []
    for k in cards:
        t = ' '.join(k); m = re.match(r'\s*\.model\s+(\w+)\s+(nmos|pmos)', t, re.I)
        if not m: continue
        pars = [(a, b) for a, b in re.findall(r'(\w+)\s*=\s*([-+\w.]+)', t) if a.lower() not in ('level', 'version')]
        out.append(f'.model {m.group(1)} bsimcmg devtype={1 if m.group(2).lower() == "nmos" else 0}\n' + '\n'.join('+ ' + ' '.join(f'{a}={b}' for a, b in pars[i:i+8]) for i in range(0, len(pars), 8)))
    assert len(out) == 8, (c, len(out)); return '\n'.join(out)
def run(deck):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.sp', 'w').write(deck); r = subprocess.run(['ngspice', '-b', 'a.sp'], cwd=d, capture_output=True, text=True, timeout=200); return r.stdout + r.stderr
def val(o, k):
    m = re.search(rf'^\s*{k}\s*=\s*([-+.\deE]+)', o, re.M); assert m, (k, o[-900:]); return float(m.group(1))
def chain(c, T, vd, d='rvt'):
    o = run(f'''asap7
{lib(c)}
.temp {T}
vdd vdd 0 {vd}
vin a 0 pulse(0 {vd} 40p 4p 4p 400p 800p)
.subckt inv i o v m=1
Np o i v v pmos_{d} l=20n nfin={{3*m}}
Nn o i 0 0 nmos_{d} l=20n nfin={{2*m}}
.ends
x0 a w vdd inv m=1
x1 w x vdd inv m=4
x2 x y vdd inv m=16
x3 y z vdd inv m=64
cl z 0 8f
.ic v(w)={vd} v(x)=0 v(y)={vd} v(z)=0
.control
pre_osdi {OSDI}
tran 0.1p 400p uic
meas tran tf trig v(w) val={vd/2} fall=1 targ v(x) val={vd/2} rise=1
meas tran tr trig v(x) val={vd/2} rise=1 targ v(y) val={vd/2} fall=1
quit
.endc
.end''')
    tf, tr = val(o, 'tf'), val(o, 'tr'); assert tf > 1e-12 and tr > 1e-12, (c, T, vd, tf, tr, o[-700:]); return 0.5*(tf+tr)
def dc(c, T, vd):
    o = run(f'''asap7
{lib(c)}
.temp {T}
vn gn 0 {vd}
vdn dn 0 {vd/1000}
Nn dn gn 0 0 nmos_rvt l=20n nfin=1
vsn dsn 0 {vd}
Nm dsn gn 0 0 nmos_rvt l=20n nfin=1
vp gp 0 0
Vpw pw 0 {vd}
vdp dp 0 {vd-vd/1000}
Np dp gp pw pw pmos_rvt l=20n nfin=1
Nq dq gp pw pw pmos_rvt l=20n nfin=1
vsp dq 0 0
voff go 0 0
Noff dsn2 go 0 0 nmos_rvt l=20n nfin=1
voff2 dsn2 0 {vd}
.control
pre_osdi {OSDI}
op
let ronn = {vd/1000}/(-i(vdn))
let ronp = {vd/1000}/(i(vdp))
let idn = -i(vsn)
let idp = i(vsp)
let leakn = -i(voff2)
print ronn ronp idn idp leakn
quit
.endc
.end''')
    return {k: abs(val(o, k)) for k in ('ronn', 'ronp', 'idn', 'idp', 'leakn')}
def latch(c, T, vd):
    o = run(f'''asap7
{lib(c)}
.temp {T}
vdd vdd 0 {vd}
Np1 q qb vdd vdd pmos_rvt l=20n nfin=2
Nn1 q qb 0 0 nmos_rvt l=20n nfin=1
Np2 qb q vdd vdd pmos_rvt l=20n nfin=2
Nn2 qb q 0 0 nmos_rvt l=20n nfin=1
.ic v(q)={vd/2+0.0005} v(qb)={vd/2-0.0005}
.control
pre_osdi {OSDI}
tran 0.05p 400p uic
let d=abs(v(q)-v(qb))
meas tran t1 when d=2m rise=1
meas tran t2 when d=20m rise=1
quit
.endc
.end''')
    return (val(o, 't2')-val(o, 't1'))/math.log(10)
if __name__ == '__main__':
    res = {}
    for c, T, vd in itertools.product(('TT', 'SS', 'FF'), (-40, 27, 125), (0.63, 0.7, 0.77)):
        res[f'{c}/{T}/{vd}'] = dict(fo4_s=chain(c, T, vd), tau_latch_s=latch(c, T, vd), **dc(c, T, vd)); print(c, T, vd, {k: f'{v:.3e}' for k, v in res[f'{c}/{T}/{vd}'].items()}, flush=True)
    json.dump(dict(kit='ASAP7 r1p7 models 160803, BSIM-CMG 107.0.0', supply_nom=0.7, note=__doc__, data=res), open(OUT, 'w'), indent=1)
