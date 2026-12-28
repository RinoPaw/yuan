from summary import *
import json,gzip,collections
L=collections.defaultdict(list)
with gzip.open('cal.jsonl.gz','rt') as f:
    for line in f:
        i,m,strat,k,t=json.loads(line)
        L[m,strat,k].append([r[0] for r in t])
S=Study(144)
out=[];d={}
for charge in [5.,5.25,5.5]:
    for (m,s,k),u in L.items():
        assert np.shape(u)==(144,480 if k=='full' else 120)
        e=(np.array(u)-charge).cumsum(axis=1)+24
        alive=(e.min(axis=1)>0).astype(float)
        d[m,s,k]=alive
        out.append(dict(cost=charge,model=m,arm=s,stage=k,alive=int(alive.sum()),pct=100*alive.mean(),failed24=int((e[:,:24].min(axis=1)<=0).sum())))
    for m in 'YR':
        for s in ['scale','shape','plain']:
            d[m,s,'mix']=(d[m,s,'A']+d[m,s,'C'])/2
            if m=='Y' and s!='plain':d[m,s,'samemix']=(d[m,s,'sameA']+d[m,s,'sameC'])/2
        for k in ['A','B','C','mix','full','last']+(['sameA','sameB','sameC','samemix'] if m=='Y' else []):
            for s in ['scale','shape']:
                S.compare('_'.join([m,s+'-plain',k]),100*d[m,s,k],100*d[m,'plain',k.replace('same','')],str(charge))
    for s in ['scale','shape','plain']:
        for k in ['A','C','full','mix']:
            S.compare('_'.join(['Y-R',s,k]),100*d['Y',s,k],100*d['R',s,k],str(charge))
export('budget-means',out)
export('budget-effect',S.pairs)
