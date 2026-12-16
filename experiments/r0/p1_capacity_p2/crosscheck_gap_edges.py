"""Independent L2 check: expand actual cells/port assignments, use tighter integer enclosures on each microscopic weight. Conditional on the stated comparison definition."""
# The first, discarded audit draft reversed N/S when collapsing top and bottom rows and stopped at a missing-key assertion on cells (0,1,0,1). Top-row inward vertical is S=3; bottom-row is N=1. No certificate code or input kernel was changed.
import finite_gap as fg
from fractions import Fraction as F
from functools import lru_cache
from collections import defaultdict,Counter
from itertools import product,permutations
from math import factorial
if not __debug__: raise RuntimeError("assertions required")
U=1<<80
assert U%fg.S==0
FCTR=U//fg.S
low=sum(F(1,20**i*factorial(i)) for i in range(12))
high=low+F(2,20**12*factorial(12))
assert fg.lo<low<high<fg.hi
@lru_cache(None)
def box(h,k):
 a=((low if h>=0 else high)**h)*U/(1<<k)
 b=((high if h>=0 else low)**h)*U/(1<<k)
 return a//1,-((-b)//1)
# Native orientation E,N,W,S. 0 top-left,1 top-right,2 lower-left,3 lower-right.
pairs=((0,1,0),(2,3,0),(0,2,3),(1,3,3))
def mat(s):return 1<=s<=8
def act(s):return 5<=s<=8
def contact(a,b,d):return mat(a) and mat(b) and (a-1)%4!=d and (b-1)%4!=(d+2)%4
def compact(i,s):
 if not mat(s):return int(s!=0)
 b=(s-1)%4
 return (5 if act(s) else 2)+(0 if b==(2 if i%2 else 0) else 1 if b==(3 if i<2 else 1) else 2)
@lru_cache(None)
def cells(x):
 E=sum(12*act(s)-4*(s==10) for s in x)
 mu=sum(6*(s>=9)-20*mat(s) for s in x)
 geom=0
 for k,(i,j,d) in enumerate(pairs):
  s,t=x[i],x[j]
  if contact(s,t,d):
   E-=16+12*(act(s) and act(t));geom|=1<<k
  elif mat(s) and mat(t):E-=3
  elif mat(s) and t>=9 or mat(t) and s>=9:E-=2
 return tuple(compact(i,s) for i,s in enumerate(x)),geom,box(mu-E,geom.bit_count()),box(mu-E-4,geom.bit_count())[0]
@lru_cache(None)
def variants(model,chem,geom):
 out=[]
 for mask in range(16):
  if mask&~geom:continue
  incid=[[] for i in range(4)]
  for k,(i,j,d) in enumerate(pairs):
   if mask>>k&1:incid[i].append((k,1));incid[j].append((k,2))
  choices=[]
  for i in range(4):
   cap=3 if (model==2 or model==0 and chem[i]) else 2
   choices.append(Counter(tuple(k for k,a in zip(incid[i],P) if model==0 and a==2) for P in permutations(range(cap),len(incid[i]))))
  for sel in product(*(q.items() for q in choices)):
   e=[(mask>>k)&1 for k in range(4)]; mult=1
   for use,m in sel:
    mult*=m
    for k,h in use:e[k]+=h
   out.append((tuple(e),mult,mask))
 return out
def check(model):
 idx,mass,C=fg.construct(model);n=len(idx)
 caps=[0]*n;lower=defaultdict(int);micro=0;coverage=0;counts=Counter()
 for x in product(range(11),repeat=4):
  xx,geom,(a,b),fbound=cells(x)
  moves=[]
  for i,s in enumerate(x):
   if s==0:opts=[(t,108,4) for t in (1,2,3,4,9,10)]
   elif mat(s):
    opts=[(t,189,1) for t in range(s+1,9 if act(s) else 5)]
    if not act(s):opts.append((s+4,756,2))
   else:opts=[]
   for t,q,slot in opts:
    y=x[:i]+(t,)+x[i+1:];yy,allowed,(d,_),_=cells(y)
    if xx==yy:continue
    moves.append((yy,allowed,q*(fbound if slot==4 and t==9 else min(a,d)),slot))
  for e,mult,mask in variants(model,tuple(map(act,x)),geom):
   i=idx[xx,e];caps[i]+=b*mult;micro+=mult;coverage+=1
   for yy,allowed,q,slot in moves:
    if mask&~allowed:continue
    j=idx[yy,e]
    lower[min(i,j),max(i,j)]+=q*mult;counts[slot]+=mult
   for k,z in enumerate(e):
    if z:
     j=idx[xx,e[:k]+(0,)+e[k+1:]]
     lower[min(i,j),max(i,j)]+=42*a*mult;counts[6]+=2*mult
 assert micro==(679127,217457,1801825)[model]
 assert all(0<k<=int(m)*FCTR for k,m in zip(caps,mass))
 checked=0
 for i in range(n):
  for r in range(C.indptr[i],C.indptr[i+1]):
   j=int(C.indices[r]);v=int(C.data[r])
   if j<=i:continue
   assert (v<0 and v%4==0 and -v*FCTR//4<=lower.pop((i,j)))
   checked+=1
 assert not lower
 print(model,'PASS concrete micro',micro,'port orbits',coverage,'mass certs',n,'conductance certs',checked,'slot multiplicities',dict(sorted(counts.items())),flush=True)
for m in (0,1,2):check(m)

