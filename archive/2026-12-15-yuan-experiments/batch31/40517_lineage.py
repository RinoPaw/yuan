import numpy as np,json,collections,itertools
from engine import O,W,read,save
from graphlib_yuan import graph,components
def shapes(z):
 a=graph(z);out=[]
 for m in components(a):
  ids=[i for i in range(64) if m>>i&1];n=len(ids)
  if n>5:continue
  out.append((m,n,min(sum(int(bool(a[u]>>v&1))<<(i*n+j) for i,u in enumerate(p) for j,v in enumerate(p)) for p in itertools.permutations(ids))))
 return out
rows=[]
for d in sorted((O/'cohort').iterdir()):
 fs=sorted(d.glob('state_*.bin'),key=lambda p:int(p.stem.split('_')[-1]));zs=[read(f,W)[:,8:].reshape(W,64,9) for f in fs]
 for j in range(W):
  prev=None
  for k,zs0 in enumerate(zs):
   z=zs0[j];cur=shapes(z);sig={(n,v) for m,n,v in cur};exact={m for m,n,v in cur}
   if prev:
    old,old_sig,old_exact=prev
    new_edges=(z[:,1:4]!=64)&((old[:,1:4]!=z[:,1:4])|(old[:,6:9]!=z[:,6:9]))
    rows.append(dict(cohort=d.name,world=j,checkpoint=k,new_edges=int(new_edges.sum()),edges=int((z[:,1:4]!=64).sum()),rule_changes=int(np.sum((z[:,0]&510)!=(old[:,0]&510))),shape_matches=len(sig&old_sig),exact_matches=len(exact&old_exact),new_shape_matches=sum((n,v) in old_sig and m not in old_exact for m,n,v in cur)))
   prev=(z,sig,exact)
save(O/'40517_snapshot_lineage.json',rows)
r=[x for x in rows if x['checkpoint']==3]
print('transitions',len(rows),'last', {k:sum(x[k] for x in r) for k in ('new_edges','edges','rule_changes','shape_matches','exact_matches','new_shape_matches')})
# SCC recurrence after initial damage, fixed vertex set only; not proof of construction closure.
f=[x for p in (O/'fork').glob('*/results.json') for x in json.loads(p.read_text()) if x['t']==65536]
v={k:dict(n=sum(x['arm']==k for x in f),scc=sum(x['arm']==k and x['scc'] for x in f)) for k in ('cycle','matched','cut','external','identical')}
save(O/'40518_recurrence.json',v);print('recurrence',v)

