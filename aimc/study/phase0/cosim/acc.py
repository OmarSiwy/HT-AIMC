"""Row 1: one sky130 inverter and an RC, with native C/R and with the same two written in Verilog-A
(openvaf-r and VerA), at five corners. RC answer: v(x) at 1 ns after the step = 1 - exp(-1) = 0.632121."""
import os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
PDK = os.environ['PDK_ROOT'] + '/sky130A/libs.tech/ngspice/'
REF = os.environ['PDK_ROOT'] + '/sky130A/libs.ref/sky130_fd_pr/spice/'
def slim(c):
    "the two 1.8 V devices of one corner; the full .lib takes 45-100 s to parse, this takes 0.6 s"
    inc = [l for l in open(PDK + f'corners/{c}.spice') if re.search(r'/sky130_fd_pr__[np]fet_01v8__(%s|mismatch)\.' % c, l)]
    return ('.option scale=1.0u\n.param mc_mm_switch=0 mc_pr_switch=0 lv_dlc_rotweak=0\n'
            '.param sky130_fd_pr__nfet_01v8__dlc_rotweak=0 sky130_fd_pr__pfet_01v8__dlc_rotweak=0\n'
            f'.include "{PDK}parameters/lod.spice"\n.include "{PDK}parameters/invariant.spice"\n'
            + ''.join('.include "%s"\n' % os.path.normpath(PDK + 'corners/' + l.split('"')[1]) for l in inc))
DECK = '''d
{lib}
Vdd vdd 0 1.8
Vi i 0 pulse(0 1.8 0.2n 20p 20p 2n 4n)
XP o i vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15
XN o i 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15
.model mc vcap
.model mr vres
{load}
Vs s 0 pulse(0 1 0.1n 1f 1f 1 2)
Cx x 0 1p
.control
pre_osdi {k}cap.osdi
pre_osdi {k}res.osdi
tran 1p 5n 0 1p
meas tran tphl trig v(i) val=0.9 rise=1 targ v(o) val=0.9 fall=1
meas tran rc find v(x) at=1.1n
quit
.endc
.end
'''
def run(name, **kw):
    open(name + '.sp', 'w').write(DECK.format(**kw))
    o = subprocess.run(['ngspice', '-b', name + '.sp'], capture_output=True, text=True, timeout=300).stdout
    return [re.search(r'^%s\s+=\s+(\S+)' % m, o, re.M).group(1) if re.search(r'^%s\s+=' % m, o, re.M) else o[-300:] for m in ('tphl', 'rc')]
va = lambda: [subprocess.run(a, check=True, capture_output=True) for m in ('cap', 'res') for a in
   (['openvaf-r', f'v{m}.va', '-o', f'o{m}.osdi'], ['vera', '--emit-osdi', f'v{m}.va', '-o', f'v{m}.osdi'])]
NAT, VA = 'Cl o 0 5f\nRx s x 1k', 'Nl o 0 mc\nNx s x mr'
if __name__ == '__main__':
    os.chdir(tempfile.mkdtemp(dir=os.environ.get('TMPDIR'))); [shutil.copy(HERE + '/' + f, '.') for f in ('vcap.va', 'vres.va', '.spiceinit')]
    va()
    for c in sys.argv[1:] or ['tt', 'ss', 'ff', 'sf', 'fs']:
        for n, k, load in (('native', 'o', NAT), ('openvaf', 'o', VA), ('vera', 'v', VA)):
            print(c, n, *run('d', lib=slim(c), load=load, k=k))
    if not sys.argv[1:]:
        print('tt full .lib', *run('d', lib=f'.lib {PDK}sky130.lib.spice tt', load=NAT, k='o'))
