"""Result tables. usage: final.py -> final.json and stdout. n: pair 1.6 (the lead's 192 x 4 calibration), quad 64x4 1.8 (cal.py, 192 x 4; 2.0 misses D by 0.0002)."""
import json, os, sys; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); import compare_c as X
P = dict(X.C.BASE); CORN = ('TT/27/0.7', 'SS/-40/0.63', 'FF/125/0.77'); R = {}; FULL = (0.05, 0.1, 0.15, 0.2, 0.3, 0.4)
def row(name, seg, H, cores, n, rowm, cmpm, cf, nils=(1, 2, 3, 4, 6, 8), sweep=False):
    o = {c: X.best(seg, H, cores, dict(P, corner=c), n, rowm, cmpm, cf, nils, rs=FULL if cmpm == 'c7' else (0.15, 0.2, 0.3)) for c in CORN}; R[name] = dict(best=o); t = o[CORN[0]]
    if sweep: R[name]['sweep'] = {k: round(X.best(seg, H, cores, {**P, **kw}, n, rowm, cmpm, cf, nils, rs=(0.15, 0.2, 0.3))['B100']) for k, kw in X.C.SWEEP}; print('   sweep', R[name]['sweep'])
    print(f"{name:40s} B {' / '.join('%.0f' % o[c]['B100'] for c in CORN)} | A {' / '.join('%.0f' % o[c]['A'] for c in CORN)} | W {t['tops_w']:.0f} | area {t['area_mm2']:.2f}: line {t['line']:.2f} hold {t['hold']:.2f} int {t['integ']:.2f} row {t['dac']:.2f} cmp {t['cmp']:.2f} sw {t['switches']:.2f} logic {t['logic']:.2f} | nil {[o[c]['nil'] for c in CORN]} mf {t['m_f']} fr {t['f_rel']} r {t['r']} f {t['f']} t_row {t['t_row_ps']:.0f} t_bit {t['t_bit_ps']:.0f}/{t['t_bit_coarse_ps']:.0f} t_iss {t['t_iss_ps']:.0f} Cint {t['C_int_fF']:.0f} Ch {t['C_h_fF']:.0f} pt {t['pt'] and (t['pt']['kf'], t['pt']['tail'], t['pt']['vcm'], t['pt']['rni'], t['pt']['gmid'])}", flush=True); json.dump(R, open(os.path.join(H_, 'final.json'), 'w'), indent=1)
if __name__ == '__main__':
    q = sys.argv[1] if len(sys.argv) > 1 else 'all'
    row('c06 as compare7', 64, 2, 1, 1.6, 'c7', 'c7', 0, nils=(8,)); row('c06, row sim, comparator c7', 64, 2, 1, 1.6, 'sim', 'c7', 0); row('c06, row c7, comparator sim', 64, 2, 1, 1.6, 'c7', 'sim', 0); row('c06, both sim', 64, 2, 1, 1.6, 'sim', 'sim', 0)
    row('c06, both, coarse-fine own fine', 64, 2, 1, 1.6, 'sim', 'sim', 1); row('c06, both, coarse-fine shared fine', 64, 2, 1, 1.6, 'sim', 'sim', 2, sweep=True)
    for nl in (1, 2, 4, 6, 8): row(f'c06, both, shared fine, n_il {nl}', 64, 2, 1, 1.6, 'sim', 'sim', 2, nils=(nl,))
    row('quad 64x4, both sim', 64, 4, 2, 1.8, 'sim', 'sim', 0); row('quad 64x4, both, shared fine', 64, 4, 2, 1.8, 'sim', 'sim', 2)
