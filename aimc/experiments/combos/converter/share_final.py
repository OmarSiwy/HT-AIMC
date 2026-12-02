import sys; sys.path.insert(0,'/home/omare/Documents/Projects/Research/HT-AIMC/aimc/experiments/combos/converter'); import compare_c as X, json
P=dict(X.C.BASE); X.ETA='share'; R={}
for nm,add in (('table',0),('worst level +20 ps per half',20)):
    for c in X.ROW: X.ROW[c]={k:v+add for k,v in X.ROW[c].items()}
    for lab,cf in (('c06 both sim',0),('c06 shared fine',2)):
        o=[X.best(64,2,1,dict(P,corner=c),1.6,'sim','sim',cf,rs=(0.15,0.2,0.3)) for c in X.CK]; R[nm+' '+lab]=dict(B=[round(v['B100']) for v in o],A=[round(v['A']) for v in o],W=[round(v['tops_w']) for v in o],area=[round(v['area_mm2'],2) for v in o],nil=[v['nil'] for v in o],t_row=[round(v['t_row_ps']) for v in o],dac=[round(v['dac'],2) for v in o],fr=[v['f_rel'] for v in o]); print(nm,lab,R[nm+' '+lab],flush=True)
json.dump(R,open('/home/omare/Documents/Projects/Research/HT-AIMC/aimc/experiments/combos/converter/share_final.json','w'),indent=1)
