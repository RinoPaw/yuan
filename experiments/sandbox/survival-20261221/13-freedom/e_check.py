from core import *
import ast,collections,gzip,json
R=list(csv.DictReader(open('E.csv')))
def status(row,f):
    if row[f]=='()': return 'bias'
    return 'truth' if int(row['hit' if f=='old' else 'hit2']) else 'other'
with gzip.open('E.jsonl.gz','rt') as F:
    for r,log in it.zip_longest(R,F):
        s,tag,k,t,ops=json.loads(log)
        assert s==int(r['seed']) and tag==r['tag'] and k==int(r['k'])
        assert (t in ops)==bool(int(r['offered'])) and float(r['cost'])<=500
        if tag!='deep':continue
        rng=np.random.default_rng(s);A=rng.uniform(-1.1,1.1,(286,6));g=rng.permutation(6).tolist()
        assert sorted(g[:k])==t
        f=A[:,t].prod(axis=1);y=f[:30]+.04*rng.normal(size=30)
        def risk(op,norm):
            B=np.ones((286,1))
            if op:
                z=A[:,op].prod(axis=1)
                if norm:z=z/np.sqrt((z[:30]@z[:30])/30)
                B=np.column_stack((B,z))
            w=nig_log_evidence(B[:30],y)[1]
            return np.mean((B[30:]@w-f[30:])**2)
        for fld,m,norm in [('oldloss','old',False),('refit','new',False),('loss','new',True)]:
            assert abs(float(r[fld])-risk(ast.literal_eval(r[m]),norm))<1e-10
        r['target']=tuple(t)
        r['state']=status(r,'old')+'->'+status(r,'new')
print('paired check 3072, direct MSE 512 x 3')
for tag in ('deep','repeat','mix','sign','low'):
    rows=[r for r in R if r['tag']==tag]
    a,b=[np.array([float(r[f]) for r in rows]) for f in ['oldloss','loss']]
    print(tag,'changed',sum(r['old']!=r['new'] for r in rows),'better/same/worse',sum(b<a-1e-12),sum(abs(b-a)<=1e-12),sum(b>a+1e-12))
    print('p95 p99 max',np.quantile([a,b],[.95,.99,1],axis=1))
    if tag=='deep':
        print('worst',rows[np.argmax(b)])
        for state in sorted(set(r['state'] for r in rows)):
            q=np.array([r['state']==state for r in rows])
            print(state,sum(q),'delta / N',sum((b-a)[q])/len(rows))
