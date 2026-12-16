import math,random,json,time,statistics
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
def sim(job):
 L,mu,k,seed,mode,T=job;N=L*L;r=random.Random(seed)
 edges=[(i,((i//L+1)%L)*L+i%L) for i in range(N)]+[(i,i//L*L+(i%L+1)%L) for i in range(N)]
 adj=[[] for i in range(N)]
 for i,j in edges:adj[i].append(j);adj[j].append(i)
 x=[0]*N
 for i in (0,1,L,L+1):x[i]=3
 nb=[set() for i in x];O=4;P=A=4;B=0;E=20
 rates=[1,.25,k,1,2,2];M=N*sum(rates);burn=math.ceil(80*M);block=math.ceil(T*M/4);steps=burn+4*block
 limits=[];q=0
 for v in rates:q+=v;limits.append(q)
 def h(w,de):return 1/(1+math.exp(de-w))
 # precompute all possible acceptance rates, fuel affinity chosen at phase transition
 H={(w,de):h(w,de) for w in set([0,2,-2,4,-4,mu,-mu]) for de in range(-6,7)}
 ins=rem=sp=sm=sf=sr=born=dead=W=Q=0
 old=set();oldedge=set();initial=None;blocks=[];v=[0.]*7;cutE=0;calN=calD=0;scale=0.;prefix=None
 for t in range(steps):
  if t==burn:
   old={i for i in range(N) if x[i]>=2};oldedge={e for e in edges if e[1] in nb[e[0]]}
   initial=dict(material=len(old),active=A,edges=B,sp=sp,sm=sm,sf=sf,sr=sr,born=born,dead=dead)
   prefix=dict(x=x.copy(),edges=sorted(oldedge),counters=[ins,rem,sp,sm,sf,sr,born,dead,W,Q],rng=str(r.getstate()))
   # match average accessible local catalyst factor on eligible sites at intervention
   for i in range(N):
    if x[i] in (1,2) and not nb[i]:
     calN+=sum(len(nb[j]) for j in adj[i] if x[j]==3)/8
     calD+=sum(x[j]==3 for j in adj[i])/4
   scale=calN/calD if calD else 0.
   if mode=='nobond':
    cutE=sum(-1+3*int(x[i]==x[j]==3) for i,j in oldedge);W+=cutE;E+=cutE;dead+=B;B=0;nb=[set() for i in x];oldedge.clear()
  u=r.random()*limits[-1];typ=next(i for i,z in enumerate(limits) if u<z);ok=False;de=w=0
  off=t>=burn and mode=='nofuel'
  if typ==5:
   i,j=edges[r.randrange(2*N)];s=-1 if j in nb[i] else 1
   if x[i]>=2 and x[j]>=2 and (s==-1 or (len(nb[i])<2 and len(nb[j])<2 and not(t>=burn and mode=='nobond'))):
    de=s*(1-3*int(x[i]==x[j]==3))
    if r.random()<H[0,de]:
     if s==1:nb[i].add(j);nb[j].add(i);born+=1
     else:nb[i].remove(j);nb[j].remove(i);dead+=1;oldedge.discard((i,j))
     B+=s;ok=True
  else:
   i=r.randrange(N);z=x[i]
   if typ==0 and z in (0,1):
    s=1 if z==0 else -1;w=2*s
    if r.random()<H[w,0]:
     x[i]+=s;O+=s;ins+=s==1;rem+=s==-1;ok=True
   elif typ in (1,2) and z in (1,2) and not nb[i]:
    s=1 if z==1 else -1;de=3*s;w=(mu*s if typ==2 and not off else 0)
    f=1.
    if typ==2:
     if t>=burn and mode=='matched':f=scale*sum(x[j]==3 for j in adj[i])/4
     else:f=sum(len(nb[j]) for j in adj[i] if x[j]==3)/8
    if r.random()<f*H[w,de]:
     x[i]+=s;P+=s;sp+=s==1;sm+=s==-1
     if typ==2:sf+=s==1;sr+=s==-1
     if s==-1:old.discard(i)
     ok=True
   elif typ in (3,4) and z>=2:
    s=1 if z==2 else -1;de=s*(2-3*sum(x[j]==3 for j in nb[i]));w=4*s if typ==4 and not off else 0
    f=math.exp(-len(nb[i])) if typ==4 else 1.
    if r.random()<f*H[w,de]:x[i]+=s;A+=s;ok=True
  if ok:E+=de;W+=w;Q+=w-de
  if t>=burn:
   v[0]+=P/N;v[1]+=A/N;v[2]+=B/N;v[3]+=O/N
   if ok:v[4]+=w-de;v[5]+=w;v[6]+=1
   if (t-burn+1)%block==0:
    blocks.append(dict(material=v[0]/block,active=v[1]/block,bonds=v[2]/block,occupancy=v[3]/block,medium=v[4]*M/block/N,work=v[5]*M/block/N,synthesis=sp-init