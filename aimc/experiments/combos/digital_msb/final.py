"""Final table of the digital-top-bit tile (c06 + nd digital weight bits): RVT, placement wire model, all corners and SWEEP; plus LVT and flat 2 and 5 fF wire sensitivities for the recommended point. Writes compare_msb.json."""
import json, msb
R = {}
for fl, w in (('RVT', 'geo'), ('LVT', 'geo'), ('RVT', 2.0), ('RVT', 5.0)):
    o, dg = msb.table(fl, wire=w); R[f'{fl}_{w}'] = dict(rows=o, digital3=dg)
    print('=====', fl, w)
    for t, r in o.items():
        b = r['TT/27/0.7']; s = r['SS/-40/0.63']; f = r['FF/125/0.77']
        print(f"{t:34s} B {b['B']} / {s['B']} / {f['B']} TOPS/W {b['tw']} A {b['A']}/{s['A']}/{f['A']} area {b['area']} dig {b['area_d']} caps {b['caps']} copies {b['copies']} sweep {min(r['sweep'].values())} to {max(r['sweep'].values())}")
    print('digital 3 bit', {k: (v['B'], v['A'], v['tw']) for k, v in dg.items()})
json.dump(R, open('compare_msb.json', 'w'), indent=1)
