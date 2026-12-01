"""Builds c06_pair64.va from c05_pair32.va: same model, two 64-row lines (BLK 128), sizes from experiments/asap7/compare7.json. Every edit must hit exactly once. Run from this directory: python3 make_c06.py"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(H, '..', 'c05_pair32', 'c05_pair32.va')).read(); d = json.load(open(os.path.join(H, '..', '..', 'experiments', 'asap7', 'compare7.json')))['variants']['pair 64x2']['calibrated']
cl = d['C_line_fF']*1e-15; cu = (cl*0.94-64*4e-15)/(64*7)
def par(n, v):
    global s
    s, k = re.subn(rf'^(  parameter \w+ +{n} += ).*?( +from [\[(].*)$', lambda m: f'{m.group(1)}{v:15s}{m.group(2)}', s, flags=re.M); assert k == 1, (n, k)
def sub(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
sub('view c05_pair32', 'view c06_pair64'); sub('two 32-row lines per conversion)', 'two 64-row lines per conversion)'); sub('A block of 64 rows is two lines of 32 rows. Line A carries rows 0..31, line B rows 32..63', 'A block of 128 rows is two lines of 64 rows. Line A carries rows 0..63, line B rows 64..127'); sub('C_line = 32 (7 c_u + c_w) + c_fix', 'C_line = 64 (7 c_u + c_w) + c_fix')
par('c_u', f'{cu*1e15:.1f}f'); par('c_fix', f'{0.06*cl*1e12:.2f}p'); par('c_h', f'{d["C_h_fF"]/1000:.2f}p'); par('v_ref', f'{d["Vtop_mV"]*1e-3*32/31:.4f}'); par('sigma_cmp', f'`NI({d["sig_cmp_uV"]:.0f}u, 0)'); par('t_bit', f'{d["t_bit_ps"]:.0f}p'); par('n_il', str(d['n_il'])); par('t_dac', '80p'); par('t_sh', '80p')
open(os.path.join(H, 'c06_pair64.va'), 'w').write(s); print('c06_pair64.va written: c_u %.1f fF, C_line %.0f fF, C_h %.0f fF, v_ref %.1f mV' % (cu*1e15, d['C_line_fF'], d['C_h_fF'], d['Vtop_mV']*32/31))
