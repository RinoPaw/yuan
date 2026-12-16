import numpy as np,collections,functools
N=64
@functools.lru_cache(maxsize=16)
def pats(n):
 full=(1<<(1<<n))-1
 return full,[full^(full//((1<<(1<<j))+1)) for j in range(n)]
def components(e):
 adj=[[] for _ in range(N)]
 for i,row in enumerate(e):
  for j in row:
   if j<N:adj[i].append(j);adj[j].append(i)
 seen=set();out=[]
 for i in range(N):
  if i in seen:continue
  c=[i];seen.add(i)
  for j in c:
   for k in adj[j]:
    if k not in seen:seen.add(k);c.append(k)
  out.append(tuple(sorted(c)))
 return out
def compile_dag(c,e,g):
 if len(c)>7:return
 out={i:[] for i in c};deg={i:0 for i in c};ports=[]
 for i in c:
  for k,a in enumerate(e[i]):
   if a==N:ports.append((i,k))
   else:out[a].append((i,k));deg[i]+=1
 if len(ports)>14:return
 order=[i for i in c if deg[i]==0]
 for i in order:
  for j,k in out[i]:
   deg[j]-=1
   if deg[j]==0:order.append(j)
 if len(order)!=len(c):return
 full,pat=pats(len(ports));ext=dict(zip(ports,pat))
 def eval(force=None):
  v={}
  for i in order:
   a,b,s=[(full if force[2] else 0) if force and (i,k)==force[:2] else ext[i,k] if j==N else v[j] for k,j in enumerate(e[i])]
   v0=0;v1=0
   for k in range(4):
    z=(a if k&1 else full^a)&(b if k&2 else full^b)
    if g[i]&(1<<(1+k)):v0|=z
    if g[i]&(1<<(5+k)):v1|=z
   v[i]=(v0&(full^s))|(v1&s)
  return v
 return out,ports,eval(),eval
def functions(snapshot):
 g=snapshot[:,0].tolist();e=snapshot[:,1:4].tolist();b=snapshot[:,6:9].tolist()
 cs=components(e);f={};loop=0
 for c in cs:
  if not 2<=len(c)<=7:continue
  m=compile_dag(c,e,g)
  if not m:loop+=1;continue
  out,ports,v,_=m;full,pat=pats(len(ports))
  for i in c:
   if out[i]:continue
   dep=tuple(p for p,j in zip(ports,range(len(ports))) if (v[i]^(v[i]>>(1<<j)))&(full^pat[j]))
   if len(dep)<3:continue
   # canonical truth table over essential physical input ports, not arbitrary relabeling
   ds=[ports.index(p) for p in dep];tv=0
   for k in range(1<<len(ds)):
    addr=sum(((k>>j)&1)<<d for j,d in enumerate(ds))
    tv|=((v[i]>>addr)&1)<<k
   f[(i,dep,tv)]=(c,tuple((q,k,j,b[q][k]) for q in c for k,j in enumerate(e[q]) if j<N),tuple((q,g[q]&510) for q in c))
 return f,loop,len(cs)
def inspect_job(job):
 paths,w,start,end=job;hist=[]
 for p in paths:
  a=np.memmap(p,dtype='<u4',mode='r',shape=(584,w))
  hist.append(np.array(a[8:,start:end].T.reshape(end-start,64,9)))
 z=collections.Counter();candidates=[]
 for k in range(end-start):
  fs=[];ls=[];ns=[]
  for h in hist:
   f,l,n=functions(h[k]);fs.append(f);ls.append(l);ns.append(n)
  first,last=fs[0],fs[-1];common=first.keys()&last.keys()
  changed=[i for i in common if first[i]!=last[i]]
  new=last.keys()-first.keys()
  z.update(dict(worlds=1,first=len(first),last=len(last),retained=len(common),changed=len(changed),new=len(new),small_unassayed=ls[-1],components=ns[-1],coexist=int(bool(common) and bool(new))))
  if common and new or changed:
   candidates.append(dict(world=start+k,retained=len(common),changed=len(changed),new=len(new),score=4*len(changed)+2*len(common)+len(new)))
 return dict(counts=dict(z),candidates=candidates)
