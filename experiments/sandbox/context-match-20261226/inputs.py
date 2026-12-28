"""Reconstruct only external observations and check against archived development logs."""
from pathlib import Path
import hashlib,numpy as np,json,gzip,csv
BASE=Path(__file__).resolve().parent
OLD=BASE.parent/'survival-20261221'
R=OLD/'11-reversible'
F=OLD/'17-observe'
TAGS=['stable','noise','shrink','flip','patch','delay']
CASES=['noise','patch','flip']
def check(p,sha):
 assert hashlib.sha256(p.read_bytes()).hexdigest()==sha, p
def lines(f):
 with gzip.open(f,'rt') as stream:yield from map(json.loads,stream)
def passive():
 check(R/'new.jsonl.gz','6c31020395f56d4c66b6eafa4cab3953da36388f3bcca5c74632b91ef1cc6b20')
 rows={(s,k):(t,start,np.asarray(L)) for s,k,t,start,tr,L in lines(R/'new.jsonl.gz')}
 assert len(rows)==288
 out=[]
 for i in range(48):
  s=61242001+i;r=np.random.default_rng(s);t=int(r.integers(72,121))
  x=r.uniform(-1.,1.,(t+120,2));noise=r.normal(size=t+120)
  g=np.random.default_rng(s*43);u=g.uniform(.25,.75);w=g.choice([-1,1],2)*[u,1-u]
  a=x@w;axis=i%2;direction=(-1)**((i//2)%2)
  c=np.random.default_rng(s*83).uniform(-.35,.35)
  for k in TAGS:
   tp,j,L=rows[s,k];assert t==tp and j==12*(k=='delay')
   mask=np.zeros(len(x),bool);y=a.copy();sd=np.full(len(x),.035)
   if k in ('patch','delay'):
    mask[t+j:]=direction*(x[t+j:,axis]-c)>0
    y[mask]*=-1
   if k=='flip':y[t:]*=-1
   if k=='shrink':y[t:]*=.5
   if k=='noise':sd[t:]=.14
   observed=np.clip(y+sd*noise,-1,1)
   assert np.max(abs(L[:,0]-y[t:]))<1e-12 and np.max(abs(L[:,1]-observed[t:]))<1e-12
   out.append((s,k,t,j,x,observed,y,axis,mask,L))
 return out
def mine():
 check(R/'action.jsonl.gz','69b1f0c4b034bf2f98a8a2653691ca1c4879031920528359cdf0127263f12dcf')
 A={(s,m,k):L for s,m,k,L in lines(R/'action.jsonl.gz')}
 assert len(A)==432
 out=[];count=0
 for i in range(48):
  s=61243001+i;r=np.random.default_rng(s)
  g=np.random.default_rng(s*43);switch=g.integers(90,151);u=g.uniform(.25,.75)
  w=g.choice([-1,1],2)*[u,1-u];axis=i%2;direction=(-1)**((i//2)%2)
  cut=np.random.default_rng(s*83).uniform(-.35,.35)
  x,dist,noise,dice,coin,rand=map(np.array,zip(*[(r.uniform(-1,1,(4,2)),r.uniform(.2,1.4,4),r.normal(0,.035,4),r.random(2),r.random()<.22,r.integers(4)) for _ in range(360)]))
  a=x@w;b=.75*np.sin(np.pi*x[:,:,1])
  for k in CASES:
   v=a.copy();v[switch:240]=b[switch:240]
   n=noise.copy()
   if k=='noise':v[240:]=b[240:];n[240:]*=4
   if k=='flip':v[240:]*=-1
   if k=='patch':v[240:]*=np.where(direction*(x[240:,:,axis]-cut)>0,-1.,1.)
   obs=np.clip(v+n,-1,1);ref={}
   for m in ['hybrid','blend','five']:
    ret=[];picked=[]
    for t,(net,q,e,seen,p,allowed) in enumerate(A[s,m,k],240):
     assert e==coin[t] and q==(rand[t] if e else np.argmax(np.where(allowed,p,-np.inf)))
     ok=q<2 or np.all(dice[t]<.9)
     assert (ok and seen is not None and abs(obs[t,q]-seen)<1e-12) or (not ok and seen is None)
     assert abs(net-(ok*(5+4*obs[t,q]+3*(q>=2))-dist[t,q]-.65*(q>=2)))<1e-10
     count+=1;ret.append(net);picked.append(q)
    ref[m]=np.asarray(ret),np.asarray(picked)
   out.append((s,k,x,dist,dice,coin,rand,obs,ref))
 assert count==51840
 return out
def fruit():
 check(F/'fruit.csv.gz','2cb051958a5a2fbd073e6fd78523acec74caa45407a373446f0886bdc7f3b2ca')
 check(F/'choices.npz','fb052692ca452de3d3f4e7adba4dfbad4172cd6c1ec53eaac4c3431f72fa12d0')
 A=np.loadtxt(F/'fruit.csv.gz',skiprows=1,delimiter=',').reshape(256,432,20)
 s,t,d,e,q,day,dt,storm,p,b,age,taken,tie,access,y,seen,no,yes,home,go=A.transpose(2,0,1)
 assert np.array_equal(y,np.where(taken,yes,no)) and np.all(s==np.arange(380000,380256)[:,None]) and np.all(t==np.arange(432)[None,:])
 assert np.abs(go).max()<=6 and np.abs(home).max()<=6
 X=np.stack([d/12,e/12,q/6,dt/12,p>=2,taken],axis=-1)
 with np.load(F/'choices.npz',allow_pickle=False) as z:stored={a:z['absolute_'+a+'_both'].astype(bool) for a in ['roll','common']}
 # Independently validate historical linear decisions with cumulative normal equations.
 for mode,record in stored.items():
  G=np.tile(np.eye(7),(256,1,1));h=np.zeros((256,7))
  for j in range(432):
   f=np.column_stack([np.ones(256),X[:,j]])
   score=(np.linalg.solve(G,h[:,:,None])[:,:,0]*f).sum(1)-home[:,j]
   take=np.where(score==0,tie[:,j],score>0).astype(bool)
   assert np.array_equal(take,record[:,j])
   obs=take if mode=='roll' else access[:,j].astype(bool)
   G[obs]+=f[obs,:,None]*f[obs,None,:];h[obs]+=f[obs]*go[obs,j,None]
 return X,home,go,tie.astype(bool),access.astype(bool),stored
if __name__=='__main__':
 print('11B',len(passive()),'x120 clean + noisy ok')
 print('11C',len(mine()),'x3x120 original choices and rewards ok')
 print('17C',fruit()[0].shape,'both choice logs ok')
