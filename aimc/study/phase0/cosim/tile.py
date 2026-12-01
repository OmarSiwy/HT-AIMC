"""Rows 4 and 5: the repository's own testbench and tile, ideal, in one ngspice transient with sky130 transistors.
  tile.py mono  [VIEW[:FMT] ...]   tb_aimc_tile.va (tile inside it) as one OSDI device, beside a sky130 inverter
  tile.py port  [tmax ...]         bench and tile as two OSDI devices, sky130 buffer in the start path, 1.8 V
Add --patched to build through VerA with boundstep.diff (DIAGNOSIS ONLY: VerA is not changed here).
Codes are checked against the format golden of lib/aimc_defs.vh by chk.py; $strobe output does not reach ngspice."""
import glob, os, re, shutil, subprocess, sys, tempfile, time
from acc import slim, HERE
A = os.path.abspath(HERE + '/../../..')
FMT = {'D01_DIG_TREE': 'Q', 'C01_TALL_SEG': 'Q', 'C03_LOG_RAMP': 'L'}   # c04 adds the LoRA delta: no golden here
INV = '.subckt inv i o vdd\nXP o i vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15\nXN o i 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15\n.ends\n'
def build(src, view, out, patched, extra=()):
    inc = [x for d in ('lib', 'arch', 'tb') for x in ('-I', f'{A}/{d}')] + [f'-D', f'ARCH_{view}', '-D', 'AIMC_IDEAL', *extra]
    if not patched:
        return subprocess.run(['vera', '--emit-osdi', '-o', out, *inc, src], capture_output=True, text=True)
    if not os.path.isdir('lib'):
        subprocess.run(['vera', '--emit-osdi', '--work-dir', 'w0', '-o', 'x.osdi', *inc, src], capture_output=True)
        shutil.copytree('w0/vera-src/lib', 'lib')
        subprocess.run(['patch', '-p0', '-i', HERE + '/boundstep.diff'], check=True)
    w = 'w_' + out
    p = subprocess.run(['vera', '--emit-so', '--dyn', 'lib/osdi_dyn.zig', '--work-dir', w, *inc, src], capture_output=True, text=True)
    shutil.copy(glob.glob(w + '/lib*.so')[0], out); return p
def sim(deck, fmt, pre):
    open('t.sp', 'w').write(deck); t = time.time()
    if os.path.exists('o.raw'): os.remove('o.raw')
    o = subprocess.run(['ngspice', '-b', 't.sp'], capture_output=True, text=True, timeout=300); o = o.stdout + o.stderr
    e = re.search(r'Timestep too small[^\n]*', o); w = time.time() - t
    c = subprocess.run([sys.executable, HERE + '/chk.py', 'o.raw', pre, fmt], capture_output=True, text=True).stdout.splitlines()
    return f'{w:.2f} s  {c[-1] if c else "no raw"}  {"" if not e else e.group(0)[:60]}'
def mono(view, fmt, patched):
    build(f'{A}/tb/tb_aimc_tile.va', view, 'tb.osdi', patched)
    return sim(f'''d\n{slim('tt')}Vdd vdd 0 pulse(0 0.8 0 0.2n 0.2n 1)\n.model m tb_aimc_tile\nN1 vdd 0 m
Vin in 0 pulse(0 0.8 2n 100p 100p 5n 10n)\n{INV}X1 in o vdd inv
.control\npre_osdi tb.osdi\nsave all\ntran 10p 400n 0 10p uic\nwrite o.raw\nquit\n.endc\n.end\n''', fmt, 'n1#')
def port(tmax, patched, view='A05_CAP_SRAM'):
    s = open(f'{A}/tb/tb_aimc_tile.va').read()                        # the rewrite a swap needs: 4 edits
    s = s.replace('module tb_aimc_tile(vdd, vss);', 'module tb_port(vdd, vss, vddi, en, ib, start, rdy, done, x, y);')
    s = s.replace('  inout vdd, vss;', '  inout vdd, vss, vddi, en, ib, start, rdy, done; inout [0:`NR-1] x; inout [0:`NC-1] y;', 1)
    s = re.sub(r'  aimc_tile dut[^;]*;\n', '', s).replace('`include "views.vh"\n', '')
    open('tb_port.va', 'w').write(s)
    build('tb_port.va', view, 'tbp.osdi', patched, ('-D', 'ARCH_NAME="port"')); build(f'{A}/arch/a05_cap_sram.va', view, 'tile.osdi', patched)
    X, Y = ' '.join(f'x{i}' for i in range(16)), ' '.join(f'y{i}' for i in range(4))
    return sim(f'''d\n{slim('tt')}Vdd vdd 0 1.8\n.model tb tb_port\n.model tile aimc_tile
Ntb vdd 0 vddi en ib start0 rdy done {X} {Y} tb\nNdut {X} startb rdy {Y} done ib en vddi 0 tile
{INV}X1 start0 m vdd inv\nX2 m startb vdd inv\nCl startb 0 5f
.control\npre_osdi tbp.osdi\npre_osdi tile.osdi\nsave all\ntran {tmax} 45n 0 {tmax}\nwrite o.raw\nquit\n.endc\n.end\n''', 'A', '')
if __name__ == '__main__':
    patched = '--patched' in sys.argv; a = [x for x in sys.argv[1:] if x != '--patched']
    os.chdir(tempfile.mkdtemp()); shutil.copy(HERE + '/.spiceinit', '.')
    if a[0] == 'mono':
        for v in a[1:] or [os.path.basename(f)[:-3].upper() for f in sorted(glob.glob(A + '/arch/*.va')) if 'c04' not in f]:
            print(v, mono(v, FMT.get(v, 'A'), patched), flush=True)
    else:
        for m in a[1:] or ['1p', '10p', '50p']: print('port tmax', m, port(m, patched), flush=True)
