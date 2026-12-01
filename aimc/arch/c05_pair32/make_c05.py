"""Builds asap7/arch/c05_pair32.va from c01p_onepass.va (study/sota/digit/onepass.patch) by declared edits; every edit must hit exactly once. usage: make_c05.py C01P_VA OUT"""
import re, sys
s = open(sys.argv[1]).read()
def par(name, default, rng, text, kind='real', extra=''):
    global s
    s, k = re.subn(rf'^  parameter {kind} +{name} += .*$', f'  parameter {kind:7s} {name:9s} = {default:15s} from {rng};   // {text}'.replace('\\', '\\\\') + extra, s, flags=re.M); assert k == 1, (name, k)
def sub(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
i, j = s.index('// aimc_tile, view'), s.index('module aimc_tile')
s = s[:i] + '''// aimc_tile, view c05_pair32  (ASAP7, 0.7 V: c01's charge cell, one pass per 6-bit word, two 32-row lines per conversion)
// Format Q5: x sign-magnitude, 31 levels, one pass (row DAC on a level bus); w 4-bit sign-magnitude mantissa.
// A block of 64 rows is two lines of 32 rows. Line A carries rows 0..31, line B rows 32..63 with the opposite cell
// polarity; they sit on the two inputs of one converter, which sees the sum. No dummy line, no stage between lines.
// Each line is sampled on its own converter node c_h, and the opening switch leaves kT/C on it (sig_smp).
// Cell capacitors are MOS capacitors (gate on the line, D/S/B on the row wire), kept in strong inversion. Their
// level-dependent error is removed by the row levels; cv1 (1/V of the line's own excursion) is the part left.
// Nothing here is silicon or a layout. Every default is listed in asap7/README.md as simulated, derived or assumed.
//   line h: p_h = sum m[i][j] x[i],  v_h = +- v_ref c_u p_h / (XFS C_line),  C_line = 32 (7 c_u + c_w) + c_fix
//   d = v_A - v_B + offset + comparator noise + two sampler kT/C + two line kT/C;  q = round(d / (v_unit lsb_seg))
//   y[j] = sum_blocks 2^e lsb_seg q,  code[j] = round(y[j] / YLSB);  t_iss = n_avg max(t_dac + t_sh, nbit t_bit / n_il)
''' + s[j:]
par('c_u', '64f', '(0:inf)', 'F, unit capacitor; a cell holds |m| units (ASSUMED MOS capacitor, PMOS)')
par('sigma_cu', '`NI(0.008, 0)', '[0:inf)', 'sigma dC/C of one unit (ASSUMED 0.8 %: many short gates)')
par('c_tp', '1p', '[0:inf)', 'F, fixed line capacitance: samplers, reset switch, converter inputs (ASSUMED)')
sub('c_tp      ', 'c_fix     ')
par('v_ref', '0.137', '(0:inf)', 'V, row DAC full scale (|x| = `XFS); limited by the flat region of the MOS capacitor')
par('sigma_cmp', '`NI(83u, 0)', '[0:inf)', 'V rms, comparator noise referred to the converter input')
par('sigma_osv', '`NI(20u, 0)', '[0:inf)', 'V, offset per conversion after calibration (ASSUMED)')
par('n_il', '8', '[1:8]', 'interleaved ADCs per block and column', 'integer')
par('t_dac', '65p', '(0:inf)', 's, row DAC and row line settling (ASSUMED split)'); par('t_sh', '65p', '(0:inf)', 's, charge share'); par('t_bit', '207p', '(0:inf)', 's per SAR bit cycle')
sub('  parameter real    dac_inl', '''  parameter real    c_w       = 4f              from [0:inf);   // F per row, wire of one line (ASSUMED)
  parameter real    c_h       = 1.6p            from (0:inf);   // F, converter node per line; the opening switch leaves kT/C
  parameter real    cv1       = `NI(0.36, 0)    from [0:inf);   // 1/V, capacitor voltage coefficient left on the line excursion
  parameter real    sigma_gl  = `NI(0.003, 0)   from [0:inf);   // gain spread of one line, fraction (ASSUMED)
  parameter real    dac_inl''')
sub('gpe[0:`NW/`BLK-1], os[0:`NW/`BLK-1];', 'gpe[0:2*(`NW/`BLK)-1], gl[0:2*(`NW/`BLK)-1], os[0:`NW/`BLK-1];')
sub('real    q, vl, vd, u, f, e_sw, csum;', 'real    qa, qb, va, vb, vc, u, f, e_sw, csum, sig_smp;')
sub('          gpe[sg * `NC + j] = sigma_cp * $rdist_normal(s, 0, 1);', '''          for (r = 0; r < 2; r = r + 1) begin
            gpe[2 * (sg * `NC + j) + r] = sigma_cp * $rdist_normal(s, 0, 1);
            gl[2 * (sg * `NC + j) + r]  = sigma_gl * $rdist_normal(s, 0, 1);
          end''')
sub('      c_line = `BLK * (`WMAX * c_u + c_tp);', '''      c_line  = (`BLK / 2) * (`WMAX * c_u + c_w) + c_fix;      // one line: half of the block
      sig_smp = ktc_on * sqrt(`P_K * $temperature * c_line / (c_h * (c_line + c_h)));''')
a, b = s.index('          q    = 0;'), s.index('          csum = 0;')
s = s[:a] + '''          qa   = 0;
          qb   = 0;
          e_sw = 0;
          for (i = sg * `BLK; i < (sg + 1) * `BLK; i = i + 1) begin
            m  = i * `NC + j;
            pr = xs[i] * mant[m];
            if (i - sg * `BLK < `BLK / 2) begin
              if (pr > 0) qa = qa + cw[m] * xm[i];
              if (pr < 0) qa = qa - cw[m] * xm[i] * (1 + cd[i]);
            end else begin
              if (pr > 0) qb = qb - cw[m] * xm[i] * (1 + cd[i]);   // line B: opposite polarity
              if (pr < 0) qb = qb + cw[m] * xm[i];
            end
            if (pr != 0)
              e_sw = e_sw + cw[m] * c_u * (xm[i] * v_ref) * (xm[i] * v_ref);
          end
''' + s[b:]
a, b = s.index('            vl = v_ref * c_u * q /'), s.index('            cr = floor(u + 0.5);')
s = s[:a] + '''            vc = (`BLK / 2) * c_w;
            va = v_ref * c_u * qa * (1 + gl[2 * (sg * `NC + j)]) / (c_line + vc * gpe[2 * (sg * `NC + j)]);
            vb = v_ref * c_u * qb * (1 + gl[2 * (sg * `NC + j) + 1]) / (c_line + vc * gpe[2 * (sg * `NC + j) + 1]);
            va = va * (1 - cv1 * va) + sig_kt * $rdist_normal(s, 0, 1) + sig_smp * $rdist_normal(s, 0, 1);
            vb = vb * (1 - cv1 * vb) + sig_kt * $rdist_normal(s, 0, 1) + sig_smp * $rdist_normal(s, 0, 1);
            u  = (va - vb + os[sg * `NC + j] + sigma_cmp * $rdist_normal(s, 0, 1)) / (v_unit * lsb_seg);
''' + s[b:]
assert 'c_tp' not in s.replace('c_tp)', ''), [l for l in s.splitlines() if 'c_tp' in l]
open(sys.argv[2], 'w').write(s)
