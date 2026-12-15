from pathlib import Path
import numpy as np
def read(p,w):return np.memmap(p,dtype='<u4',mode='r',shape=(584,w))
def probe(p,w,limit=256):
 # Frozen synchronous probe. Inputs external; no changes to evolving worlds.
 # Four common sequences, collect response variation and delayed-input association.
 a=read(p,w);k=min(limit,w);n=np.array(a[8:,:k].T.reshape(k,64,9))
 g=n[:,:,0];e=n[:,:,1:4];x=(g&1).astype(np.uint32);env=(g>>9)&1
 ix=np.arange(k)[:,None,None];safe=np.minimum(e,63);mask=e==64
 t0=(g>>1)&15;t1=(g>>5)&15
 rng=np.random.default_rng(99201);seq=rng.integers(0,2,size=(128,64,3),dtype=np.uint32)
 def simulate(init,seq):
  v=init.copy();out=[]
  for p in seq:
   val=np.where(mask,p[None,:,:],v[ix,safe])
   addr=val[:,:,0]+2*val[:,:,1];tab=np.where(val[:,:,2],t1,t0)
   v=(tab>>addr)&1;out.append(v.copy())
  return np.stack(out)
 v=simulate(x,seq);op=simulate(x^1,seq)
 # history-dependent response under common forcing, no target selection.
 diff=(v!=op).mean(axis=(1,2))
 return dict(worlds=k,first_difference=float(diff[0]),late_difference=float(diff[-32:].mean()),flips=float((v[1:]!=v[:-1]).mean()),response_diversity=float((v.mean(axis=0)*(1-v.mean(axis=0))*4).mean()),late_per_world=(v[-32:]!=op[-32:]).mean(axis=(0,2)).tolist())
def relation(pa,pb,w):
 a=read(pa,w);b=read(pb,w)
 n=a[8:].reshape(64,9,w);m=b[8:].reshape(64,9,w)
 same=(n[:,1:4]!=64)&(n[:,1:4]==m[:,1:4])&(n[:,6:9]==m[:,6:9])
 return dict(edge_observations=int((n[:,1:4]!=64).sum()),continuous_edges=int(same.sum()),rule_fields_changed=int(((n[:,0]&510)!=(m[:,0]&510)).sum()),env_fields_changed=int(((n[:,0]&512)!=(m[:,0]&512)).sum()),state_difference=float(((n[:,0]&1)!=(m[:,0]&1)).mean()))
def history_probe(pa,pb,w,limit=256):
 # Same external bit sequence, independent from either exposure regime.
 # Compare actual frozen response (structure/rules + state), then common reset.
 k=min(w,limit);a=np.array(read(pa,w)[8:,:k].T.reshape(k,64,9));b=np.array(read(pb,w)[8:,:k].T.reshape(k,64,9))
 rng=np.random.default_rng(99202);inputs=rng.integers(0,2,size=(128,64,3),dtype=np.uint32)
 def simulate(z,reset):
  g=z[:,:,0];e=z[:,:,1:4];v=np.zeros_like(g) if reset else g&1
  safe=np.minimum(e,63);idx=np.arange(k)[:,None,None];out=[]
  for p in inputs:
   q=np.where(e==64,p[None,:,:],v[idx,safe]);v=(np.where(q[:,:,2],(g>>5)&15,(g>>1)&15)>>(q[:,:,0]+2*q[:,:,1]))&1;out.append(v.copy())
  return np.stack(out)
 x,y=simulate(a,False),simulate(b,False);u,v=simulate(a,True),simulate(b,True)
 return dict(worlds=k,actual_difference=float((x[-32:]!=y[-32:]).mean()),reset_difference=float((u[-32:]!=v[-32:]).mean()),topology_difference=float((a[:,:,1:4]!=b[:,:,1:4]).mean()),rule_difference=float(((a[:,:,0]&510)!=(b[:,:,0]&510)).mean()))
