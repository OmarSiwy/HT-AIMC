"""Inclusive area of one 16 x 4 n03_tdac instance, the eight lines of study/AREA.md. um^2 per line; every line is `included` (counted from kit cells) or
`estimated` (method in the string). Cell areas come from the kit liberty ($PDK_ROOT, tt_025C_1v80, the nearest VDD to 1.8 V). Nothing is laid out."""
import math, os, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'flow'))
import sim_stage
NR, NC, INST = 16, 4, 1024
UTIL_DIG, UTIL_AN, OVERHEAD = 0.70, 0.80, 1.10                  # ASSUMED; digital utilisation is AREA.md's, analog and overhead are mine
ENGINE_UM2 = 70000.0                                             # shared calibration engine: paper figure (see record.md), once per 256 x 256 tile
def lib():
    t = (Path(os.environ['PDK_ROOT']) / 'sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib').read_text()
    out = {}
    for c in ('fa_1', 'dfxtp_1', 'nand2_1', 'inv_1', 'mux2_1', 'clkbuf_4'):
        m = re.search(r'cell \("sky130_fd_sc_hd__' + c + r'"\) \{(.*?)\n    cell ', t, re.S)
        out[c] = float(re.search(r'\n\s*area : ([\d.]+)', m[1])[1])
    return out
L = lib() if 'PDK_ROOT' in os.environ else {}
def inclusive(p, info, sz, card, n_coarse=None, n_fine=None):
    P = sim_stage.cell_parts(sz, card, 6)
    nc, nf = n_coarse or info['n_coarse'], n_fine or info['n_fine']
    F, D, N2, INV, M2, CB = L['fa_1'], L['dfxtp_1'], L['nand2_1'], L['inv_1'], L['mux2_1'], L['clkbuf_4']
    d = lambda x: x / UTIL_DIG; a = lambda x: x / UTIL_AN
    cells = NR * NC
    taps = p['n_tdc'] * (nc + nf)
    lines = {
     '1 weight storage (4 b x 6 T per weight)': ('estimated: device footprints', d(cells * P['sram'])),
     '2 delay lines and AND gates': ('estimated: device footprints, analog util %.2f' % UTIL_AN, a(cells * 2 * P['line']) + d(cells * 2 * P['nand'])),
     '3 row registers, control drivers': ('included: 64 dfxtp_1 + 64 clkbuf_4', d(NR * 4 * (D + CB))),
     '4 TDC, start/stop lines, arbiters, encoder, references': ('estimated: %d taps x %d per column, hd cells' % (taps, NC), NC * taps * d(4 * INV + 2 * N2 + D + M2)),
     '5 range control: 8 x 8 gain/LSB multiplier + constants + pipe': ('included: 64 fa_1, 64-bit constants, 48 dff per column', NC * d(64 * F + 48 * D + 64 * 6 * P['dev'](P['wm'], P['lm']))),
     '6 block adders, recombination, pipeline registers': ('included: 16 b adder+reg per column, 22 b accumulator shared by 16 instances', NC * d(16 * (F + D) + 22 * (F + D) / 16)),
     '7 calibration, trim, timing, clock': ('estimated: 4 b trim per tap, shared engine, replica line per row, offset add per column, 15 % clock',
         d(NC * taps * 4 * 6 * P['dev'](P['wm'], P['lm'])) + ENGINE_UM2 / INST + a(NR * P['line']) + NC * d(12 * (F + D)) + 0.15 * d(NR * 4 * D)),
    }
    sub = sum(v for _, v in lines.values())
    lines['8 overhead (%d %%)' % round(100 * (OVERHEAD - 1))] = ('estimated', sub * (OVERHEAD - 1))
    tot = sub * OVERHEAD
    return dict(lines={k: dict(status=s, um2=v) for k, (s, v) in lines.items()}, instance_um2=tot, tile_mm2=INST * tot / 1e6,
                bare_cells_mm2=INST * cells * P['cell'] / 1e6)
