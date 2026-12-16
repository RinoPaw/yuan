import numpy as np,json,collections,sys
from engine import O,W,evolve,read,save,sha
from graphlib_yuan import graph,components
mode,seed=map(int,sys.argv[1:]);d=O/'cohort'/f'{mode}_{seed}'
files=sorted(d.glob('state_*.bin'),key=lambda p:int(p.stem.split('_')[-1]))
assert len(files)==4
a=read(files[-1],W).copy();z=a[:,8:].reshape(W,64,9);rng=np.random.default_rng(seed+mode*100)
rows=[];selected=[];cuts=[]
def cut(s,edges):
 q=s[8:].reshape(64,9)
 for i,k in edges:
  src=int(q[i,1+k]);slots=np.flatnonzero(q[src,4:6]==i);assert len(slots)==1
  q[src,4+slots[0]]=64;q[i,1+k]=64;q[i,6+k]=0;s[3]+=1
for j in range(W):
 g=graph(z[j]);cs=components(g);nodes={i for m in cs for i in range(64) if m>>i&1}
 deg=[(v.bit_count(),sum(bool(u>>i&1) for u in g)) for i,v in enumerate(g)]
 pairs=[(i,k) for i in sorted(nodes) for k in range(64) if k not in nodes and deg[k]==deg[i]]
 row=dict(world=j,cyclic_nodes=len(nodes),sccs=len(cs),eligible=bool(pairs));rows.append(row)
 if not pairs:continue
 i=int(rng.choice(sorted({i for i,k in pairs})));k=int(rng.choice([b for a,b in pairs if a==i]));m=next(v for v in cs if v>>i&1)
 internal=[(u,p) for u in range(64) for p in range(3) if m>>u&1 and int(z[j,u,p+1])<64 and m>>int(z[j,u,p+1])&1]
 outside=[(u,p) for u in range(64) for p in range(3) if int(z[j,u,p+1])<64 and (u,p) not in internal]
 if len(outside)<len(internal):row['eligible']=False;continue
 selected.append((j,i,k,m));cuts.append((internal,[outside[l] for l in rng.choice(len(outside),len(internal),replace=False)]))
 row.update(cycle=i,control=k,component=m)
save(d/'census.json',rows)
if not selected:sys.exit(0)
n=len(selected);x=np.empty((n,5,2,584),dtype='<u4')
for l,(j,i,k,m) in enumerate(selected):
 x[l]=a[j];x[l,0,1,8+9*i]^=1;x[l,1,1,8+9*k]^=1
 for arm,edges in zip((2,3),cuts[l]):
  for v in range(2):cut(x[l,arm,v],edges)
  x[l,arm,1,8+9*i]^=1
 dest=O/'fork'/f'{mode}_{seed}';dest.mkdir(parents=True,exist_ok=True)
prev=dest/'input.bin';x.reshape(n*10,584).T.copy().tofile(prev)
out=[]
for delta in (1024,7168,57344):
 prev=evolve(dest,n*10,mode,seed,delta,prev)
 q=read(prev,n*10).reshape(n,5,2,584)[:,:,:,8:].reshape(n,5,2,64,9)
 assert np.array_equal(q[:,4,0],q[:,4,1])
 for l,(j,i,k,m) in enumerate(selected):
  for arm,label in enumerate(('cycle','matched','cut','external','identical')):
   u,v=q[l,arm]
   out.append(dict(world=j,t=int(prev.stem.split('_')[-1])-131072,arm=label,state=float(np.mean((u[:,0]&1)!=(v[:,0]&1))),rule=float(np.mean((u[:,0]&510)!=(v[:,0]&510))),edge=float(np.mean(u[:,1:4]!=v[:,1:4])),scc=m in components(graph(u))))
 save(dest/'results.json',out)
print(mode,seed,'eligible',n,'/',W, {k:sum(r['state']>0 for r in out if r['t']==65536 and r['arm']==k) for k in ('cycle','matched','cut','external','identical')})

