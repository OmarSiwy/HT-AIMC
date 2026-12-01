"""ASAP7 StrongARM at transistor level (BSIM-CMG, TT and SS/-40/0.63): decision time against input difference for a given integration capacitance, to check compare7's t_bit. usage: comparator7.py MODELS OSDI CINT_fF [NFIN_IN] [VCM]
nmos_lvt input pair and tail, rvt latch and reset; clock edge to |op - on| = VDD/2. Not checked here: noise (formula only), offset, kickback."""
import importlib.util, math, os, re, subprocess, sys, tempfile
MODELS, OSDI, CI = sys.argv[1], sys.argv[2], float(sys.argv[3]); NI = int(sys.argv[4]) if len(sys.argv) > 4 else 0; VCMF = float(sys.argv[5]) if len(sys.argv) > 5 else 0.6/0.7
sys.argv = ['x', MODELS, OSDI, '/dev/null']; sp = importlib.util.spec_from_file_location('c7', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'card7.py')); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
def deck(c, T, vd, ni, vids):
    b = f"cmp\n{m.lib(c)}\n.temp {T}\nvdd vdd 0 {vd}\nvclk clk 0 pulse(0 {vd} 50p 4p 4p 600p 1200p)\n.option reltol=1e-4\n"
    for k, v in enumerate(vids):
        n = f'{k}'; b += f"Nt{n} t{n} clk 0 0 nmos_lvt l=20n nfin={2*ni}\nNa{n} x{n} ip{n} t{n} 0 nmos_lvt l=20n nfin={ni}\nNb{n} y{n} in{n} t{n} 0 nmos_lvt l=20n nfin={ni}\n"
        b += f"Nc{n} on{n} op{n} x{n} 0 nmos_rvt l=20n nfin={ni}\nNd{n} op{n} on{n} y{n} 0 nmos_rvt l=20n nfin={ni}\nNe{n} on{n} op{n} vdd vdd pmos_rvt l=20n nfin={ni}\nNf{n} op{n} on{n} vdd vdd pmos_rvt l=20n nfin={ni}\n"
        b += ''.join(f"Nr{n}{i} {q}{n} clk vdd vdd pmos_rvt l=20n nfin={max(2, ni//4)}\n" for i, q in enumerate(('x', 'y', 'on', 'op')))
        b += f"Cx{n} x{n} 0 {CI}f\nCy{n} y{n} 0 {CI}f\nCo{n} on{n} 0 20f\nCp{n} op{n} 0 20f\nvip{n} ip{n} 0 {VCMF*vd+v/2}\nvin{n} in{n} 0 {VCMF*vd-v/2}\n"
    b += ".control\npre_osdi "+OSDI+"\nset noaskquit\ntran 0.2p 900p\n"
    for k, _ in enumerate(vids): b += f"let d{k}=abs(v(on{k})-v(op{k}))\nmeas tran td{k} trig v(clk) val={vd/2} rise=1 targ d{k} val={vd/2} rise=1\n"
    return b+"quit\n.endc\n.end\n"
def run(c, T, vd, ni, vids):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.sp', 'w').write(deck(c, T, vd, ni, vids)); r = subprocess.run(['ngspice', '-b', 'a.sp'], cwd=d, capture_output=True, text=True, timeout=250); o = r.stdout+r.stderr
    g = {k: (re.search(rf'td{k}\s*=\s*([-\d.eE+]+)', o) or [None, 'nan'])[1] for k in range(len(vids))}; return [float(g[k])*1e12 for k in range(len(vids))]
if __name__ == '__main__':
    vids = (20e-3, 2e-3, 0.4e-3, 0.1e-3, 0.02e-3)
    for ni in ([NI] if NI else (50, 100, 200, 400, 800)):
        for c, T, vd in (('TT', 27, 0.7), ('SS', -40, 0.63), ('SS', 125, 0.63), ('FF', 125, 0.77), ('TT', 27, 0.63)):
            print(f'C_int {CI:.0f} fF, {ni} fins, {c} {T} C {vd} V: decision ps at 20, 2, 0.4, 0.1, 0.02 mV:', [round(x) if x == x else None for x in run(c, T, vd, ni, vids)], flush=True)
