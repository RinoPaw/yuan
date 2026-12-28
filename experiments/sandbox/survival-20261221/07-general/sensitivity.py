"""Post hoc paired sensitivity audit. Uses same 07 environment and same update."""
import run, numpy as np, time, gzip
from models import Online,RLSLinearHead
from summary import *
class Reduced(Online):
    def __init__(self):
        super().__init__()
        self.h=RLSLinearHead(2 if method=='two' else 5,False)
    def observe(self,xz,target):
        x,z=xz; u=np.array([x,z]) if method=='two' else np.array([x,z,x*x,x*z,z*z])
        self.h.observe(u,u,u,target)
    def predict(self,F):
        x,z=F[:,1:3].T
        u=F[:,1:3] if method=='two' else np.column_stack((x,z,x*x,x*z,z*z))
        return self.h.predict(u,None,None)
run.Online=Reduced
S=Study(96);out=[]
with gzip.open('reduced.jsonl.gz','xt',compresslevel=2) as log:
    for env in ['product','additive']:
        run.name=env
        D={};arr=table(env+'/sample')
        for method in ['two','five','online','lean']:
            if method in ('two','five'):
                rows=[]
                for seed in range(91483001,91483097):
                    for r in run.one(seed,'online',log):
                        r['mode']=method;r['world']=env;rows.append(r)
                out.extend(rows)
            else:rows=[r for r in arr if r['mode']==method]
            vec=[]
            for seed in range(91483001,91483097):
                b=[r for r in rows if int(r['seed'])==seed and r['scene']!='prefix']
                assert len(b)==4
                vec.append(dict(seed=seed,**{c:np.mean([float(u[c]) for u in b]) for c in ['net','survival','cpu']}))
            D[method]=S.vector(vec,env+'-'+method,['net','survival','cpu'])
            print(env,method,S.desc[-1],flush=True)
        for x,z in [('five','online'),('two','online'),('lean','five'),('five','two')]:
            for c in ('net','survival'):S.compare(env+'_'+x+'-'+z,D[x][c],D[z][c],c)
export('reduced',out);export('reduced-means',S.desc);export('reduced-effects',S.pairs)
