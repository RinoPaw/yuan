import sys,pathlib,numpy as np,json
O=pathlib.Path(__file__).resolve().parent;B=O.parent/'batch31';sys.path.insert(0,str(B))
import engine
from graphlib_yuan import graph,components
engine.O=O
mode,seed=map(int,sys.argv[1:]);d=O/'40533'/f'{mode}_{seed}';d.mkdir(parents=True,exist_ok=True)
# fixed sample of 32 worlds; one site chosen independently of the outcome.
src=B/'cohort'/f'{mode}_{seed}'/f'state_{seed}_{mode}_128_131072.bin'
a=engine.read(src,128)[:32].copy();rng=np.random.default_rng(seed+40533)
N=32;R=8;A=4;nodes=rng.integers(0,64,N);seeds=rng.integers(1,2**32,(N,R),dtype=np.uint32)
x=np.tile(a[:,None,None,:],(1,R,A,1));x[:,:,:,0]=seeds[:,:,None]
for j,i in enumerate(nodes):
 k=8+9*i
 # external intervention, not an internally available actuator
 x[j,:,1,k]^=1;x[j,:,2,k]^=2;x[j,:,3,k]^=3
inp=d/'input.bin';x.reshape(N*R*A,584).T.copy().tofile(inp)
prev=inp;rows=[]
def mi(y):
 # uniform-action empirical channel MI; subtract permutation bias later
 v=np.unique(y,return_inverse=True)[1].reshape(R,A)
 cnt=np.zeros((A,int(v.max())+1))
 np.add.at(cnt,(np.broadcast_to(np.arange(A),v.shape),v),1)
 p=cnt/(R*A);q=p.sum(0);u=p>0
 return float(np.sum(p[u]*np.log2((p/(np.maximum(q,1e-30)[None,:]/A))[u])))
for dt in (1024,7168,57344):
 prev=engine.evolve(d,N*R*A,mode,seed,dt,prev)
 z=engine.read(prev,N*R*A).reshape(N,R,A,584)[:,:,:,8:].reshape(N,R,A,64,9)
 for j,i in enumerate(nodes):
  ids=[(i//8*8+(i%8+1)%8),(((i//8+1)%8)*8+i%8)]
  y=((z[j,:,:,ids[0],0]&1)+2*(z[j,:,:,ids[1],0]&1))
  obs=mi(y);null=[]
  for _ in range(32):
   q=np.stack([r[rng.permutation(A)] for r in y]);null.append(mi(q))
  rows.append(dict(world=j,node=int(i),t=int(prev.stem.split('_')[-1])-131072,mi=obs,null=float(np.mean(null)),paired_diff=float(np.mean(y[:,1:]!=y[:,:1]))))
 engine.save(d/'results.json',rows)
print(mode,seed,[(t,round(float(np.mean([r['mi']-r['null'] for r in rows if r['t']==t])),6)) for t in (1024,8192,65536)])

