"""Second set, same procedure as sweep.py: metal over the MOS (each block alone and together), c06's window and the wide ones; the smaller excursion allowance (ymax); reference comparison with compare7's ideal capacitor. -> sweep2.json
usage: sweep2.py [filter]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sweep, json
MET = json.load(open(os.path.join(sweep.tile.H_, 'metal.json'))); M47 = 0.85*2*(MET['M4-M5']['fF_um2']+MET['M6-M7']['fF_um2'])          # fF/um2, M4 to M7, 85 % usable (ASSUMED); M1-M3 left to cell and row wires, M8-M9 to power and level bus
C = {}; W0 = dict(tab='TT27', base='hi', top=0.63)
for dev, W in (('pmos_slvt', 0.25), ('nmos_slvt', 0.25), ('nmos_slvt', 0.35), ('nmos_slvt', 0.40), ('nmos_slvt', 0.45), ('pmos_slvt', 0.35)):
    n = f'{dev}/W{W:.2f}'
    for nm, kw in (('all', dict(dm_cell=M47, dm_hold=M47, dm_int=M47)),)+((('cell', dict(dm_cell=M47)), ('hold', dict(dm_hold=M47)), ('hold+M2,M3', dict(dm_hold=M47+0.85*2*MET['M1-M3']['fF_um2']))) if (dev, W) in (('pmos_slvt', 0.25), ('nmos_slvt', 0.40)) else ()):
        C[f'{n}/metal {nm}'] = {**W0, 'dev': dev, 'W': W, 'skw': dict(top=0.63, **kw)}
    if dev == 'nmos_slvt' or W == 0.25: C[f'{n}/ymax5'] = {**W0, 'dev': dev, 'W': W, 'skw': dict(top=0.63, ymax=5.0)}
sweep.CASES.clear(); sweep.CASES.update(C)
for k, kw in (('lin c06 share1', dict(linear=1)),): sweep.CASES['ideal capacitor, W0.25'] = {**W0, 'dev': 'pmos_slvt', 'W': 0.25, 'top': 0.70, 'skw': dict(top=0.70), 'tkw': kw}
sweep.OUT = os.path.join(sweep.tile.H_, 'sweep2.json')
if __name__ == '__main__': sweep.main()
