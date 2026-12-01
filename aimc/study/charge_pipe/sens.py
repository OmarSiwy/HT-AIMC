import sys; sys.argv=['x']; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import derive as D
base=dict(D.A)
def worst(v):
    D._D.clear(); De=D.design(v); return max(D.issue(v,r,De['n_il']) for r in De['R'].values())*1e9, De['n_il'], (De['dig'] or {}).get('M'), D.area(v,De['n_il'],De['dig'])[0]
for tag,ch in (('base',{}),('nov 1',dict(nov=1)),('nov 3',dict(nov=3)),('row 1',dict(gates_row=1)),('row 4',dict(gates_row=4)),('nov1 row1',dict(nov=1,gates_row=1)),('nov3 row4',dict(nov=3,gates_row=4)),('cycle gates 2',dict(gates_cycle=2)),('cycle gates 5',dict(gates_cycle=5)),('meta 1e-2',dict(meta=1e-2)),('meta 1e-5',dict(meta=1e-5)),('fo4 1.0',dict(fo4=1.0))):
    D.A.clear(); D.A.update(base); D.A.update(ch)
    print('%-14s'%tag, {v[:3]:'%.2f ns n_il %d M %s TOPS %.1f area %.0f'%(*(w:=worst(v)),) if 0 else '%.2f ns n_il %d M %s %.0f um2, %.1f TOPS'%(*worst(v),131.072/4/worst(v)[0]) for v in D.VIEWS})
