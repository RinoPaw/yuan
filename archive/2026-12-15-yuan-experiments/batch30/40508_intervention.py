from pathlib import Path
import numpy as np,json
from importlib import import_module
m=import_module('40506_scc');B=m.B;O=m.O
def run(z,flip,seed):
 rng=np.random.default_rng(seed)
 n=len(z);g=z[:,:,0];e=z[:,:,1:4];idx=np.arange(n)[:,None,None];safe=np.minimum(e,63)
 a=(g&1).copy();b=a.copy();b[np.arange(n),flip]^=1
 diff=[]
 for t in range(256):
  ext=rng.integers(0,2,size=(1,64,3),dtype=np.uint32)
  q=rng.integers(0,64,size=(n,8))
  sel=np.zeros((n,64),bool);sel[np.arange(n)[:,None],q]=True
  def step(v):
   u=np.where(e==64,ext,v[idx,safe]);v2=(np.where(u[:,:,2],(g>>5)&15,(g>>1)&15)>>(u[:,:,0]+2*u[:,:,1]))&1
   return np.where(sel,v2,v)
  a=step(a);b=step(b);diff.append((a!=b).mean(axis=1))
 return np.array(diff)
def main():
 rng=np.random.default_rng(40508);rows=[]
 for d in sorted(B.iterdir(),key=lambda p:int(p.name)):
  w=(d/'initial.bin').stat().st_size//2336
  f=max((d/'native').glob('*.bin'),key=lambda p:int(p.stem.split('_')[-1]))
  z=np.array(m.read(f,w));ids=[];cy=[];ac=[]
  for i in range(w):
   c=m.components(m.graph(z[i]));nodes=set(j for mask in c for j in range(64) if mask>>j&1);other=set(range(64))-nodes
   if nodes and other:ids.append(i);cy.append(rng.choice(sorted(nodes)));ac.append(rng.choice(sorted(other)))
  if not ids:continue
  x=run(z[ids],cy,40508);y=run(z[ids],ac,40508)
  for k,i in enumerate(ids):
   rows.append(dict(lineage=int(d.name),world=i,cycle_node=int(cy[k]),control_node=int(ac[k]),cycle_late=float(x[-64:,k].mean()),control_late=float(y[-64:,k].mean()),cycle_auc=float(x[:,k].mean()),control_auc=float(y[:,k].mean())))
 (O/'40508_frozen_intervention.json').write_text(json.dumps(rows,indent=2))
 print(json.dumps(dict(n=len(rows),cycle_late=float(np.mean([r['cycle_late'] for r in rows])),control_late=float(np.mean([r['control_late'] for r in rows])),cycle_nonzero=sum(r['cycle_late']>0 for r in rows),control_nonzero=sum(r['control_late']>0 for r in rows),cycle_auc=float(np.mean([r['cycle_auc'] for r in rows])),control_auc=float(np.mean([r['control_auc'] for r in rows])))))
if __name__=='__main__':main()

