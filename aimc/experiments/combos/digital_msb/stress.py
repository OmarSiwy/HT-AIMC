import sys, json; from concurrent.futures import ThreadPoolExecutor
import msb
d = msb.best(1, 8, 64, 2, msb.c7.BASE, 1.7); ch = d['Ch']
cases = {'base': (), 'all noise +25 %': ('nscale=1.25',), 'offset x3': (), 'unit mismatch 3 %': ('scu=0.03',), 'slope 1.0/V': ('nl=1.0',), 'line gain 1 %': ('gerr=0.01',), 'C_h -20 %': (f'ch={ch*0.8}',), '27 C': ('T=300.15',)}
def one(k):
    e = list(cases[k])
    if k == 'offset x3':
        # offset is the 2nd numeric arg: pass 3x via a modified dict
        dd = dict(d); dd['unit'] = d['unit']*3; return k, msb.accuracy(dd, 'nd1_stress', 192, 4)[:2]
    return k, msb.accuracy(d, 'nd1_stress', 192, 4, e)[:2]
with ThreadPoolExecutor(4) as ex:
    r = dict(ex.map(one, cases))
for k, v in r.items(): print(k, v)
json.dump(r, open('stress.json', 'w'), indent=1)
