"""Row 2: wall time of a 10 ns ngspice transient (one thread) of sky130 inverters, split into load and analysis."""
import re, subprocess, sys, time, os
from acc import slim, HERE
import shutil, tempfile
INV = '.subckt inv i o vdd\nXP o i vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15\nXN o i 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15\n.ends\n'
CK = 'Vi i 0 pulse(0 1.8 0.5n 50p 50p 0.45n 1n)\n'
PAR = lambda n: CK + ''.join(f'X{k} i o{k} vdd inv\nC{k} o{k} 0 2f\n' for k in range(n))           # n inverters, 1 GHz, all switching
CHAIN = lambda n: CK + ''.join(f'X{k} {"i" if k == 0 else "o%d" % (k-1)} o{k} vdd inv\n' for k in range(n))
def run(name, body, tran='tran 10p 10n', extra=''):
    open('s.sp', 'w').write(f'd\n{slim("tt")}Vdd vdd 0 1.8\n{INV}{body}.control\n{extra}save i\n{tran}\nquit\n.endc\n.end\n')
    t = time.time(); o = subprocess.run(['ngspice', '-b', 's.sp'], capture_output=True, text=True, timeout=600).stdout
    w = time.time() - t
    pts = re.search(r'Rows : (\d+)', o)
    print(f'{name:34s} wall {w:7.2f} s   points {pts.group(1) if pts else o[-200:]}', flush=True)
if __name__ == '__main__':
    os.chdir(tempfile.mkdtemp()); shutil.copy(HERE + '/.spiceinit', '.')
    run('0 inverters (load only)', CK + 'R1 i 0 1k\n')
    for n in (1, 64, 250): run(f'{n} parallel inverters ({2*n} fets)', PAR(n))
    run('250-inverter chain (500 fets)', CHAIN(250))
    run('250-inverter chain, tmax 1p', CHAIN(250), 'tran 1p 10n 0 1p')
