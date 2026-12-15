from pathlib import Path
import numpy as np,json,collections
B=Path(r'D:\yuan-experiments\batch29\night6\lineages')
O=Path(__file__).resolve().parent
def read(p,w):
 return np.memmap(p,dtype='<u4',mode='r',shape=(584,w))[8:].T.reshape(w,64,9)
def graph(z,perm=None):
 g=z[:,0] if perm is None else z[perm,0]
 e=z[:,1:4]
 adj=[0]*64
 for i in range(64):
  t=int(g[i]>>1)&255
  for k,mask in enumerate((0x55,0x33,0x0f)):
   a=int(e[i,k]);sens=(t^(t>>(1<<k)))&mask
   if a<64 and sens:adj[a]|=1<<i
 return adj
def components(adj):
 r=adj.copy()
 for k in range(64):
  bit=1<<k;v=r[k]
  for i in range(64):
   if r[i]&bit:r[i]|=v
 out=[];seen=0
 for i in range(64):
  bit=1<<i
  if seen&bit or not r[i]&bit:continue
  m=sum(1<<j for j in range(64) if r[i]>>j&1 and r[j]&bit)
  seen|=m;out.append(m)
 return out
def size(m):return m.bit_count()
def calc(a,b,rng):
 g=graph(a);h=graph(b);x=components(g);y=components(h)
 null=components(graph(b,rng.permutation(64)))
 overlap=[max((size(v&u)/size(v|u) for u in x),default=0) for v in y]
 return dict(initial_cyclic_nodes=sum(map(size,x)),final_cyclic_nodes=sum(map(size,y)),final_scc=len(y),final_max=max(map(size,y),default=0),null_cyclic_nodes=sum(map(size,null)),null_scc=len(null),max_overlap=max(overlap,default=0),exact_scc=sum(v in x for v in y),edges=sum(map(size,h)),persistent_edges=sum(size(i&j) for i,j in zip(g,h)))
def main():
 rng=np.random.default_rng(40506);rows=[]
 for d in sorted(B.iterdir(),key=lambda p:int(p.name)):
  w=(d/'initial.bin').stat().st_size//2336
  files=sorted((d/'native').glob('*.bin'),key=lambda p:int(p.stem.split('_')[-1]))
  a=read(d/'initial.bin',w);b=read(files[-1],w)
  for i in range(w):rows.append(dict(lineage=int(d.name),world=i,final_t=int(files[-1].stem.split('_')[-1]),**calc(a[i],b[i],rng)))
 (O/'40506_scc.json').write_text(json.dumps(rows,indent=2))
 keys=list(rows[0])[3:]
 print(json.dumps(dict(worlds=len(rows),with_feedback=sum(r['final_scc']>0 for r in rows),null_feedback=sum(r['null_scc']>0 for r in rows),totals={k:sum(r[k] for r in rows) for k in keys},largest=max(r['final_max'] for r in rows))))
if __name__=='__main__':main()

