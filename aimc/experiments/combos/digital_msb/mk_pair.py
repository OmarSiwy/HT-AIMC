"""pair_msb.py = pair.py + declared edits (so the difference is visible). usage: mk_pair.py"""
import os
H = os.path.dirname(os.path.abspath(__file__)); s = open(H+'/../../charge_cell/pair.py').read()
def r(a, b):
    global s
    assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
r("bits=8, share=1", "bits=8, nd=0, stat=0, share=1")
r("cl = seg*(7*o['cu']+o['cw'])+o['cfix']", "nd = int(o['nd']); wm = 7 >> nd; cl = seg*(wm*o['cu']+o['cw'])+o['cfix']")
r("rnd, gpe, os_, ge = mm[name]; w = m + o['scu']*np.sign(m)*np.sqrt(np.abs(m))*rnd; Y = np.zeros((len(c), N))", "rnd, gpe, os_, ge = mm[name]; ma = np.sign(m)*(np.abs(m) & wm); w = ma + o['scu']*np.sign(ma)*np.sqrt(np.abs(ma))*rnd; Y = (c@(m-ma)).astype(float)")
r("y = (d[:, B*b:B*b+B]@m[B*b:B*b+B]).astype(float)", "ma = np.sign(m)*(np.abs(m) & wm); y = (d[:, B*b:B*b+B]@ma[B*b:B*b+B]).astype(float); ya.append((y.std(), np.abs(y).max()))")
r("    yl = {}\n", "    yl = {}; ya = []\n")
r("    D, mn = [], []\n", "    if o['stat']:\n        a_ = np.array(ya); mag = np.concatenate([np.abs(v[0][1]).ravel() for v in caps.values()]); xx = np.concatenate([np.abs(a[0]).ravel() for v in caps.values() for a in v]); print('analog partial sums of %d rows: rms mean %.1f max %.1f, worst |y| %.0f' % (B, a_[:, 0].mean(), a_[:, 0].max(), a_[:, 1].max())); print('|m| histogram', [round(float((mag == k).mean()), 3) for k in range(8)], 'mean |x code| %.1f rms %.1f' % (xx.mean(), math.sqrt((xx.astype(float)**2).mean()))); sys.exit()\n    D, mn = [], []\n")
r('"""Orchestrator\'s independent check', '"""VARIANT of experiments/charge_cell/pair.py, written by mk_pair.py: nd = number of weight bits, from the top, summed exactly outside the array (the array holds |w| & (7 >> nd)); nd=0 is pair.py (6fe231e). Original docstring:\nOrchestrator\'s independent check')
open(H+'/pair_msb.py', 'w').write(s)
