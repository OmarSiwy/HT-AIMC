"""Row 3: one module per Verilog-A feature, in one ngspice transient with a sky130 inverter (tt, 10 ps step, 10 ns).
Clock edges cross 0.9 V at 1.05, 3.05, 5.05, 7.05, 9.05 ns. Each row prints: first 0.5 V crossing of q, q at 1.95 ns,
q at 9.5 ns, for openvaf-r and VerA. Expected values in EXP."""
import os, re, shutil, subprocess, sys, tempfile
from acc import slim, HERE
H = '`include "disciplines.vams"\nmodule f_%s(a,q);\ninout a,q; electrical a,q;\n'
O = 'I(q)<+(V(q)-v);'
E = 'analog begin @(initial_step) begin %s end %s ' + O + ' end'
F = {  # name: (body, expected)
 'ddt': ('analog I(a,q)<+ddt(1p*V(a,q));', 't05 1.0278n: divider into 1 MOhm'),
 'idt': ('real v; analog begin v=idt(V(a),0)*1e8; ' + O + ' end', 'q99 = 0.801 (1e8 * integral of V(a))'),
 'init': ('real v; ' + E % ('v=0.5;', ''), '0.5, 0.5'),
 'real_array': ('real v,w[0:3]; integer i; ' + E % ('for(i=0;i<4;i=i+1) w[i]=0.1*i;', 'v=w[3];'), '0.3'),
 'int_array': ('real v; integer w[0:3],i; ' + E % ('for(i=0;i<4;i=i+1) w[i]=i;', 'v=w[3];'), '3'),
 'cross': ('real v; ' + E % ('v=0;', '@(cross(V(a)-0.9,+1)) v=$abstime*1e8;'), 'q2 = 0.105 (edge 1.05n), q99 = 0.905'),
 'int_state': ('integer n; real v; ' + E % ('n=0;', '@(cross(V(a)-0.9,+1)) n=n+1; v=n;'), 'q2 = 1, q99 = 5 edges'),
 'timer': ('real v; ' + E % ('v=0;', '@(timer(2n)) v=0.7;'), 'q2 = 0 (fires at 2n), q99 = 0.7'),
 'timer_state': ('real v,t; ' + E % ('v=0;t=1.0;', '@(cross(V(a)-0.9,+1)) t=$abstime+200p; @(timer(t)) begin v=0.7;t=1.0; end'), 'q2 = 0.7 after 1.25n'),
 'transition': ('real v; integer n; ' + E % ('n=0;', '@(cross(V(a)-0.9,+1)) n=1; v=transition(n,0,100p);'), 't05 = 1.10n'),
 'transition_delay': ('real v; integer n; ' + E % ('n=0;', '@(cross(V(a)-0.9,+1)) n=1; v=transition(n,300p,100p);'), 't05 = 1.40n'),
 # transition on its own: driven by V(a) directly, no @(cross), so a broken cross cannot decide it
 'transition_only': ('real v; analog begin v=transition(V(a)>0.9?1.0:0.0,300p,100p); ' + O + ' end', 't05 = 1.40n'),
 'rdist_normal': ('real v; integer s; ' + E % ('s=11; v=$rdist_normal(s,0,1);', ''), '-1.314359 (what vera --run prints for seed 11)'),
 'strobe': ('analog begin $strobe("seen %g",V(a)); I(q)<+(V(q)-V(a)); end', 'one printed line per point'),
}
DECK = '''d
{lib}
Va a 0 pulse(0 1.8 1n 100p 100p 0.9n 2n)
Vdd vdd 0 1.8
XP o a vdd vdd sky130_fd_pr__pfet_01v8 w=2 l=0.15
XN o a 0 0 sky130_fd_pr__nfet_01v8 w=1 l=0.15
.model dm f_{k}
N1 a q dm
Rq q 0 1e6
.control
pre_osdi {c}_{k}.osdi
tran 10p 10n
meas tran t05 when v(q)=0.5 rise=1
meas tran q2 find v(q) at=1.95n
meas tran q99 find v(q) at=9.5n
quit
.endc
.end
'''
if __name__ == '__main__':
    os.chdir(tempfile.mkdtemp()); shutil.copy(HERE + '/.spiceinit', '.')
    for k in sys.argv[1:] or F:
        open(k + '.va', 'w').write(H % k + F[k][0] + '\nendmodule\n'); print(f'{k}: expected {F[k][1]}')
        for c, cmd in (('openvaf', ['openvaf-r', k + '.va', '-o', f'openvaf_{k}.osdi']), ('vera', ['vera', '--emit-osdi', '-o', f'vera_{k}.osdi', k + '.va'])):
            p = subprocess.run(cmd, capture_output=True, text=True)
            if p.returncode: print('  ', c, 'COMPILE:', next((l for l in (p.stdout + p.stderr).splitlines() if 'error' in l or 'crashed' in l), '?')); continue
            open('d.sp', 'w').write(DECK.format(lib=slim('tt'), k=k, c=c))
            o = subprocess.run(['ngspice', '-b', 'd.sp'], capture_output=True, text=True, timeout=120); o = o.stdout + o.stderr
            m = lambda n: next(iter(re.findall(r'^%s\s+=\s+(\S+)' % n, o, re.M)), 'none')
            err = re.search(r'Timestep too small[^\n]*', o)
            print(f'   {c:8s} t05 {m("t05")}  q2 {m("q2")}  q99 {m("q99")}', err.group(0)[:60] if err else '', f'printed lines: {len(re.findall("seen ", o))}' if k == 'strobe' else '')
