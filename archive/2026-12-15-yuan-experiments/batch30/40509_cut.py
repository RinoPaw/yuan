import json,numpy as np
from importlib import import_module
m=import_module('40506_scc');O=m.O;B=m.B
cand=[r for r in json.load(open(O/'40508_frozen_intervention.json')) if r['cycle_late']>0]
rows=[]
for c in cand:
 d=B/str(c['lineage']);w=(d/'initial.bin').stat().st_size//2336
 f=max((d/'native').glob('*.bin'),key=lambda p:int(p.stem.split('_')[-1]))
 z=np.array(m.read(f,w)[c['world']]);node=c['cycle_node'];comp=next(v for v in m.components(m.graph(z)) if v>>node&1)
 internal=[(i,k) for i in range(64) if comp>>i&1 for k in range(3) if int(z[i,k+1])<64 and comp>>int(z[i,k+1])&1]
 outside=[(i,k) for i in range(64) for k in range(3) if int(z[i,k+1])<64 and not (comp>>i&1 and comp>>int(z[i,k+1])&1)]
 rng=np.random.default_rng(40509);controls=[outside[j] for j in rng.choice(len(outside),min(len(outside),len(internal)),replace=False)]
 g=z[:,0];orig=z[:,1:4].copy();es=np.stack([orig,orig.copy(),orig.copy()])
 for i,k in internal:es[1,i,k]=64
 for i,k in controls:es[2,i,k]=64
 # Parallel independent schedules, three treatments, common forcing and one node update each.
 S=32;rng=np.random.default_rng(4050900);a=np.tile(g&1,(S,3,1));b=a.copy();b[:,:,node]^=1;ts=[]
 ix=np.arange(S)[:,None,None];jx=np.arange(3)[None,:,None]
 for t in range(8192):
  i=rng.integers(64,size=S);ext=rng.integers(0,2,size=(S,1,3),dtype=np.uint32);e=es[:,i,:].transpose(1,0,2);gi=g[i,None]
  for v in (a,b):
   q=np.where(e==64,ext,v[ix,jx,np.minimum(e,63)]);v[ix[:,:,0],jx[:,:,0],i[:,None]]=(np.where(q[:,:,2],(gi>>5)&15,(gi>>1)&15)>>(q[:,:,0]+2*q[:,:,1]))&1
  if t>=6144 and t%32==0:ts.append((a!=b).mean(axis=2))
 for seed,late in enumerate(np.mean(ts,axis=0)):
  rows.append(dict(lineage=c['lineage'],world=c['world'],seed=seed,component_size=comp.bit_count(),internal_edges=len(internal),control_edges=len(controls),intact=float(late[0]),cycle_cut=float(late[1]),outside_cut=float(late[2])))
(O/'40509_cut_validation.json').write_text(json.dumps(rows,indent=2))
for c in cand:
 a=[r for r in rows if r['lineage']==c['lineage']]
 print(json.dumps(dict(lineage=c['lineage'],world=c['world'],component_size=a[0]['component_size'],internal_edges=a[0]['internal_edges'],means={k:float(np.mean([r[k] for r in a])) for k in ('intact','cycle_cut','outside_cut')},nonzero={k:sum(r[k]>0 for r in a) for k in ('intact','cycle_cut','outside_cut')})))

