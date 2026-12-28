from summary import *
import gzip,json
import yuan as y
A={(s,m,k):L for s,m,k,L in map(json.loads,gzip.open('action.jsonl.gz','rt'))}
def rows():
 for i in range(48):
    seed=61243001+i;r=np.random.default_rng(seed)
    env=np.random.default_rng(seed*43);env.integers(90,151)
    u=env.uniform(.25,.75);w=env.choice([-1,1],2)*[u,1-u]
    ax=i%2;d=(-1)**((i//2)%2);c=np.random.default_rng(seed*83).uniform(-.35,.35)
    for t in range(360):
        X=r.uniform(-1,1,(4,2));dist=r.uniform(.2,1.4,4);noise=r.normal(0,.035,4);dice=r.random(2);explore=r.random()<.22;rp=r.integers(4)
        if t<240:continue
        for k in ['noise','patch','flip']:
            a=X@w
            v={'noise':.75*np.sin(np.pi*X[:,1]),'patch':a*np.where(d*(X[:,ax]-c)>0,-1.,1.),'flip':-a}[k]
            true=np.clip(v+noise*(4 if k=='noise' else 1),-1,1)
            sealed=np.array([False,False,True,True]);scores=y.utilities(v,dist,sealed)
            h,b=[A[seed,m,k][t-240] for m in ('hybrid','blend')]
            for orig in [h,b,A[seed,'five',k][t-240]]:
                net,q,e,obs,p,allow=orig
                ok=(q<2 or max(dice)<.90)
                assert e==explore and (q==rp if e else q==np.argmax(np.where(allow,p,-np.inf)))
                assert abs(net-(ok*(5+4*true[q]+(q>=2)*3)-dist[q]-.65*(q>=2)))<1e-10
            dif=b[0]-h[0]
            yield dict(seed=seed,kind=k,step=t-239,changed=int(h[1]!=b[1]),sameallow=int(b[5]==h[5]),
                plus=max(0.,dif),minus=min(0.,dif),gain=dif,scoreGain=scores[b[1]]-scores[h[1]],
                mseH=np.mean((np.array(h[4])-scores)**2),mseB=np.mean((np.array(b[4])-scores)**2))
D=list(rows());export('rank',D)
for kind in ['noise','patch','flip','all']:
    L=[a for a in D if kind=='all' or a['kind']==kind]
    C=[a for a in L if a['changed']]
    print(kind,len(C),sum(a['sameallow']==0 for a in C),sum(a['gain']>0 for a in C),
           sum(a['gain']<0 for a in C),*[round(sum(a[x] for a in L)/(len(L)/120),4) for x in ['plus','minus','gain','scoreGain']],
           *[round(np.mean([a[x] for a in L]),6) for x in ['mseH','mseB']])
