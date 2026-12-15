# Additional CPU-side exploratory substrate: mobile conserved rule material
# Each site holds 4-bit rule, 1-bit signal, 4-bit movable resource pool.
# Exchange conserves rule-bit population and resource sum, no reward.
import random,collections,time
def material(job):
 seed,mode,steps,L=job;r=random.Random(seed);N=L*L
 rules=[r.randrange(16) for _ in range(N)];x=[r.randrange(2) for _ in range(N)];resource=[r.randrange(5) for _ in range(N)]
 total=sum(resource);ones=sum(a.bit_count() for a in rules);events=collections.Counter();hist=[]
 nb=[[(i//L*L+(i+1)%L),i//L*L+(i-1)%L,(i+L)%N,(i-L)%N] for i in range(N)]
 for t in range(steps):
  i=r.randrange(N);j=nb[i][r.randrange(4)];k=nb[i][r.randrange(4)]
  old=x[i];x[i]=(rules[i]>>(x[j]+2*x[k]))&1;events['flips']+=x[i]!=old
  if r.randrange(4)==0:
   if resource[i]>0:resource[i]-=1;resource[j]+=1
  elif r.randrange(3)==0:
   bit=1<<r.randrange(4);a,b=rules[i]&bit,rules[j]&bit
   if a==b:continue
   ok=mode==0 or (mode==1 and x[i]!=x[j]) or (mode==2 and resource[i]>resource[j]) or (mode==3 and x[i]==x[j]) or (mode==4 and resource[i]>0 and x[i]!=old)
   if ok:
    rules[i]^=bit;rules[j]^=bit;events['exchanges']+=1
    if mode==4:resource[i]-=1;resource[j]+=1
  if (t+1)%(steps//4)==0:
   assert sum(resource)==total and sum(a.bit_count() for a in rules)==ones
   pairs=collections.Counter((rules[i],rules[j]) for i in range(N) for j in nb[i])
   hist.append(dict(t=t+1,rule_hist=dict(collections.Counter(rules)),pairs=len(pairs),state=sum(x),events=dict(events),resource_max=max(resource)))
 assert sum(resource)==total and sum(a.bit_count() for a in rules)==ones
 return dict(seed=seed,mode=mode,steps=steps,L=L,history=hist,final=dict(rules=rules,x=x,resource=resource,rng=r.getstate()))

