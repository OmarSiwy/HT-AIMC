"""tile_nd.py = combos/capacitor/tile.py + nd digital weight bits (analog array holds |w| & (7>>nd)); declared edits, every one must hit once. nd = 0 must reproduce tile.py."""
import os
H = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(H, '..', 'combos', 'capacitor', 'tile.py')).read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
r("nseq=192, draws=4, T=398.15, linear=0, nscale=1.0)", "nseq=192, draws=4, T=398.15, linear=0, nscale=1.0, nd=0, sd=0)")
r("s.clTT = 64*(7*o['cu']+o['cw'])+o['cfix']", "s.U = 7 >> int(o['nd']); s.clTT = 64*(s.U*o['cu']+o['cw'])+o['cfix']")
r("ctot = 448*s.c[0]+s.ext", "ctot = 64*s.U*s.c[0]+s.ext")
r("+(448-tot)*t[0]", "+(64*s.U-tot)*t[0]")
r("w = m+o['scu']*np.sign(m)*np.sqrt(np.abs(m))*rnd; Y = np.zeros((len(c), N)); ng", "ma = np.sign(m)*(np.abs(m) & (7 >> int(o['nd']))); w = ma+o['scu']*np.sign(ma)*np.sqrt(np.abs(ma))*rnd; Y = (c@(m-ma)).astype(float); ng")
r("L = yl[(name, 0, b)]; exb = (c[:, b*128:b*128+128]@m[b*128:b*128+128]).astype(float)", "L = yl[(name, 0, b)]; exb = (c[:, b*128:b*128+128]@ma[b*128:b*128+128]).astype(float)")
r("y = (c[:, 128*b:128*b+128]@m[128*b:128*b+128]).astype(float)", "y = (c[:, 128*b:128*b+128]@(np.sign(m)*(np.abs(m) & (7 >> ND)))[128*b:128*b+128]).astype(float)")
r("_YL = {}\ndef ranges():", "_YL = {}; ND = 0\ndef ranges():")
r("np.random.default_rng(11+k)); rng = np.random.default_rng(100+k)", "np.random.default_rng(11+k+1000*int(o['sd']))); rng = np.random.default_rng(100+k+1000*int(o['sd']))")
r("ek = (k, o['nseq'])", "ek = (k, o['nseq'], o['sd'])")
r("def run(o):\n    o = {**BASE, **o}; ", "def run(o):\n    global ND\n    o = {**BASE, **o}\n    if ND != int(o['nd']): ND = int(o['nd']); _YL.clear()\n    ")
r("EXP = os.path.join(H_, '..', '..')", "EXP = os.path.join(H_, '..')")
open(os.path.join(H, 'tile_nd.py'), 'w').write(s)
