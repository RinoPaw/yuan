from calibrate import *
from summary import Study,export
def run(seed,f):
    for m in 'YR':
        s=y.Experiment(seed)
        if m=='R':s.brain=y.Learner(rich=True)
        for _ in range(240):take(s,'scale')
        for scene,t in [('A',240),('C',360)]:
            for arm in ['normal','guard']:
                q=copy.deepcopy(s)
                q.t=t
                E=24.;L=[];n=0
                for i in range(120):
                    lo=arm=='guard' and E<=5.25
                    if lo:q.skills.ready=lambda:False
                    v=take(q,'scale')
                    if lo:
                        del q.skills.ready
                        n+=1
                        assert v[8] or v[1]<2
                    post=E+v[0]-5.25
                    L.append([E,post,int(lo)]+v)
                    E=post
                    if E<=0:break
                f.write(json.dumps([seed,m,scene,arm,L],allow_nan=False,separators=(',',':'))+'\n')
                yield dict(seed=seed,m=m,scene=scene,arm=arm,alive=int(E>0),steps=len(L),gates=n,end=E)
with gzip.open('risk.jsonl.gz','xt',compresslevel=2) as f:
    a=[]
    for seed in range(74395001,74395121):
        a.extend(run(seed,f))
        if seed%10==0:print(seed,time.ctime(),flush=True)
export('risk',a)
S=Study(120);D={}
for m in 'YR':
    for arm in ['normal','guard']:
        for k in 'AC':
            rows=[r for r in a if (r['m'],r['scene'],r['arm'])==(m,k,arm)]
            D[m,arm,k]=100*S.vector(rows,m+'-'+arm+'-'+k,['alive','steps','gates','end'])['alive']
        D[m,arm,'mix']=(D[m,arm,'A']+D[m,arm,'C'])/2
    for k in ['A','C','mix']:
        S.compare(m+'_'+k,D[m,'guard',k],D[m,'normal',k],'pct')
for arm in ['normal','guard']:
    for k in ['A','C','mix']:
        S.compare('Y-R_'+arm+'_'+k,D['Y',arm,k],D['R',arm,k],'pct')
S.save()
