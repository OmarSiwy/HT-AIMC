"""area and energy split of the recommended point (nd1, 8 bit, n 1.7)"""
import msb
x = msb.best(1, 8, 64, 2, msb.c7.BASE, 1.7, 'RVT', 'geo')
for k in ('area', 'area_a', 'caps', 'dac', 'logic', 'cmpa', 'area_d'): print(k, round(x[k], 3), 'mm2' if k != 'area' else '')
print('E_analog', round(x['e_a']*1e9, 3), 'nJ  cells', round(x['e_cell']*1e9, 3), 'conv', round(x['e_conv']*1e9, 3), '| E_digital', round(x['e_d']*1e9, 3), 'nJ; e_d/total', round(x['e_d']/(x['e_a']+x['e_d']), 2))
print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in x.items() if k in ('r','nil','f','cu','Cl','Ch','Ci','Vt','unit','nv','scm','t_iss')})
print('W/mm2', round(x['W_mm2'], 1), 'n_hold', x['n'], 'copies', x['copies'], {k: x['dig'][k] for k in ('N', 'lv', 'seg', 'period_ps', 'um2_per_row', 'dff_per_row', 'fa_per_row', 'mean_um', 'p95_um', 'max_um')})
