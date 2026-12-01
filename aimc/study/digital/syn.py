"""yosys + abc synthesis on a trimmed copy of the kit's liberty (drc_exclude and non-datapath cells removed, pin capacitance raised by a wire
allowance so abc sizes for wires), equivalence simulation and delay-annotated toggle counting with iverilog."""
import os, re, sys, json, subprocess, hashlib
import sta as S

PDK = os.environ['PDK_ROOT'] + '/sky130A'
LIBD = PDK + '/libs.ref/sky130_fd_sc_hd/lib/'
OL = PDK + '/libs.tech/openlane/sky130_fd_sc_hd/'
LIBF = {'tt_25': 'tt_025C_1v80', 'tt_100': 'tt_100C_1v80', 'ss_m40': 'ss_n40C_1v60', 'ss_100': 'ss_100C_1v60', 'ff_m40': 'ff_n40C_1v95', 'ff_100': 'ff_100C_1v95'}

# delay-oriented abc script: choices, delay mapping, buffering, sizing for the inflated (wire) pin capacitance
ABC = '''strash
ifraig
scorr
dc2
strash
dch -f
map -B 0.9 -D {D}
topo
strash
dch -f
map -B 0.9 -D {D}
buffer -c -N 12
topo
upsize -D {D}
dnsize -D {D}
stime -p
'''

def libpath(c):
    return LIBD + f'sky130_fd_sc_hd__{LIBF[c]}.lib'

def exclude():
    ex = set(open(OL + 'drc_exclude.cells').read().split())
    pat = re.compile(r'sky130_fd_sc_hd__(clk|dly|sdf|sedf|sdl|probe|lpflow|macro|diode|tap|decap|fill|conb|einv|ebuf|edf|dfr|dfs|dfb|dlr|dlxb|dlcl)')
    return ex, pat

def trimmed(corner, cw_pf):
    """liberty for synthesis: cells not excluded, every input pin capacitance + cw_pf"""
    out = os.path.join(S.SCR, f'syn_{corner}_{cw_pf:g}.lib')
    if os.path.exists(out):
        return out
    s = open(libpath(corner)).read()
    ex, pat = exclude()
    i = s.index('\n    cell ("')
    head, parts = s[:i], re.split(r'(?=\n    cell \(")', s[i:])
    tail = parts[-1][parts[-1].rindex('}'):]                     # closing brace of the library group
    parts[-1] = parts[-1][:parts[-1].rindex('}')]
    keep = []
    for p in parts:
        m = re.match(r'\s*cell \("([^"]+)"\)', p)
        if not m:
            keep.append(p)
            continue
        n = m.group(1)
        if n in ex or pat.match(n):
            continue
        # skip clock and flop data pins: only combinational pins get the allowance
        def bump(q):
            return f'{q.group(1)}{float(q.group(2)) + cw_pf:.10f};'
        # only inside input pins: attribute 'capacitance', 'rise_capacitance', 'fall_capacitance' are absent on outputs except max_capacitance
        p = re.sub(r'(\b(?:rise_|fall_)?capacitance : )([\d.]+);', bump, p)
        keep.append(p)
    open(out, 'w').write(head + ''.join(keep) + '\n' + tail)
    return out

def synth(tag, verilog, top, corner, D_ps, cw_pf=0.003, mapping=''):
    """returns yosys json dict (flat, mapped). cached by content."""
    lib = trimmed(corner, cw_pf)
    key = hashlib.sha1(f'{verilog}|{top}|{corner}|{D_ps}|{cw_pf}|{ABC}|{mapping}|v3'.encode()).hexdigest()[:14]
    jf = os.path.join(S.SCR, f'syn_{tag}_{key}.json')
    if not os.path.exists(jf):
        vf = os.path.join(S.SCR, f'{tag}_{key}.v')
        open(vf, 'w').write(verilog)
        cf, af = vf[:-2] + '.constr', vf[:-2] + '.abc'
        open(cf, 'w').write('set_driving_cell sky130_fd_sc_hd__inv_2\nset_load 5.0\n')
        open(af, 'w').write(ABC.format(D=D_ps))
        ys = f'''read_liberty -lib {libpath(corner)}
read_verilog -sv {vf}
hierarchy -top {top}
proc
flatten
opt
alumacc
opt
{mapping}
techmap
opt
dfflibmap -liberty {lib}
abc -liberty {lib} -D {D_ps} -constr {cf} -script {af}
opt_clean -purge
write_json {jf}.tmp
stat -liberty {libpath(corner)}
'''
        yf = vf[:-2] + '.ys'
        open(yf, 'w').write(ys)
        r = subprocess.run(['yosys', '-q', '-l', vf[:-2] + '.log', yf], capture_output=True, text=True)
        if r.returncode or not os.path.exists(jf + '.tmp'):
            raise RuntimeError(r.stdout[-2000:] + r.stderr[-2000:])
        os.replace(jf + '.tmp', jf)
    return json.load(open(jf))
