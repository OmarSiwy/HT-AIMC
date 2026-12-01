"""Lint every tile view and the testbench with vamini (stand-in for `vera --lint`)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from vamini import load, lint
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INC = [os.path.join(ROOT, d) for d in ('lib', 'arch', 'tb')]
ARCHS = sorted(f for f in os.listdir(os.path.join(ROOT, 'arch')) if os.path.isfile(os.path.join(ROOT, 'arch', f, f + '.va')) and f[0] in 'ancd')
bad = 0
for a in ARCHS:
    for ideal in (False, True):
        d = {'ARCH_' + a.upper(): '1'}
        if ideal:
            d['AIMC_IDEAL'] = '1'
        mods, _ = load(os.path.join(ROOT, 'tb', 'tb_aimc_tile.va'), INC, d)
        errs = []
        for m in mods.values():
            errs += lint(m, mods)
        tag = 'ideal' if ideal else 'typ'
        print(f"{a:18s} {tag:5s} modules={sorted(mods)} {'clean' if not errs else str(len(errs)) + ' errors'}")
        for e in errs:
            print('   ', e)
        bad += len(errs)
sys.exit(1 if bad else 0)
