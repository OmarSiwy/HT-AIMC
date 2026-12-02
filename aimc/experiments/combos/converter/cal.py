"""Calibrate n of a converter combination: size with compare_c, accuracy with the original pair.py (192 x 4), D <= 0.033 and worst layer >= 26.6. usage: cal.py NAME SEG H CORES MODE CF(0|1) OUT.json n1 n2 ...
The accuracy call is compare7.accuracy on the sized tile (noise once per conversion; coarse-fine equivalence checked separately in pair_sar.py)."""
import json, os, re, sys; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); import compare_c as X
name, seg, H, cores, mode, cf, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], bool(int(sys.argv[6])), sys.argv[7]; X.load_row(); os.environ.setdefault('NSEQ', '192'); os.environ.setdefault('DRAWS', '4')
hist = []
for n in map(float, sys.argv[8:]):
    d = X.best(seg, H, cores, dict(X.C.BASE), n, mode, cf); d = {**d, 'passes': 1}; a = X.C.accuracy(os.path.abspath(os.path.join(H_, '..', '..', 'accuracy_floor')), d, name); m = re.search(r'D ([+-][\d.]+) worst layer ([\d.]+)', a); hist.append((n, float(m.group(1)), float(m.group(2)))); ok = float(m.group(1)) <= 0.033 and float(m.group(2)) >= 26.6; print(name, n, hist[-1], 'OK' if ok else 'fail', 'C_line %.0f C_h %.0f unit %.1f uV' % (d['C_line_fF'], d['C_h_fF'], d['unit_uV']), flush=True); json.dump(hist, open(out, 'w'))
