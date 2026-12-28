import numpy as np
from summary import *
a=table('audit')
def val(env,mode,col):
    rows=[r for r in a if r['env']==env and r['name']==mode]
    vals={}
    for r in rows:vals.setdefault(int(r['seed']),[]).append(float(r[col]))
    return np.array([np.mean(vals[k]) for k in sorted(vals)])
S=Study(192)
for m in ('uniform','blind','sealed','clock','last','Yuan'):
    for col in ['total','net','survive','back']:
        v=val('source',m,col)
        assert len(v)==192
        if m!='Yuan':S.compare(m+'-Yuan',v,val('source','Yuan',col),col)
        print(m,col,round(v.mean(),4))
export('source-effects',S.pairs)
for env in ['product','additive']:
    for m in ['last','clock','blind']:
        print(env,m,np.mean(val(env,m,'net')),np.mean(val(env,m,'back')))
