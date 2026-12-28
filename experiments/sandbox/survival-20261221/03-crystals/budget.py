"""Resource thresholds projected onto logged actions, not live survival."""
import gzip,json,numpy as np,csv,collections
from summary import export
D=collections.defaultdict(list);F=collections.defaultdict(list)
for line in gzip.open('crystal.jsonl.gz','rt'):
    seed,kind,m,scene,arm,L=json.loads(line)
    if kind=='game':
        D[m].append([r[1] for r in L])
    elif arm!='refit':
        F[scene+'_'+arm].append([r[1] for r in L])
S=[]
for scope,data in [('all',D),('fork',F)]:
    for m,U in data.items():
        U=np.array(U)
        assert U.shape==(192,480 if scope=='all' else 120)
        for c in [4.5,5.,5.25,5.5,5.75,6.]:
            loss=(U-c).cumsum(axis=1)
            for b in [12,24,48]:
                E=loss+b
                failed=(E<=0)
                ok=~failed.any(axis=1)
                time=np.where(ok,U.shape[1],failed.argmax(axis=1)+1)
                S.append(dict(scope=scope,model=m,charge=c,reserve=b,alive=ok.sum(),mean_time=time.mean(),die24=(time<=24).sum(),die120=((time<=120)&~ok).sum()))
export('resource-grid',S)
