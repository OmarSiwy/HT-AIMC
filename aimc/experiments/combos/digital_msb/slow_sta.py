"""Digital half at the slow corner from the SS liberty (0.63 V, 100 C) instead of the card's FO4 ratio. usage: slow_sta.py LIBDIR"""
import sys, dig, msb
D = sys.argv[1]; r_ss = msb.FO4({'corner': 'SS/-40/0.63'}); r_hot = msb.c7.C7['SS/125/0.63']['fo4_s']/msb.c7.C7['TT/27/0.7']['fo4_s']; print('card FO4 ratio to TT: SS/-40/0.63 %.3f, SS/125/0.63 %.3f, FF/125/0.77 %.3f' % (r_ss, r_hot, msb.FO4({'corner': 'FF/125/0.77'})))
for fl in ('RVT', 'LVT'):
    T, S = dig.lib(D, 'TT', fl), dig.lib(D, 'SS', fl)
    for N, lv in ((128, 2), (128, 3), (64, 2)):
        nt, o, W, _ = dig.build(N, (2,), lv, 2); w = dig.place(nt, dig.PITCH); a, b, c = dig.sta(nt, T, w), dig.sta(nt, S, w), dig.sta(nt, S, 5.); print(fl, N, lv, 'TT %.0f  SS liberty %.0f ps, ratio %.2f (5 fF flat: %.0f)' % (a, b, b/a, c), flush=True)
