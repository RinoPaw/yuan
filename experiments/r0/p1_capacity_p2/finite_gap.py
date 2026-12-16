#!/usr/bin/env python3
"""L2 EQ comparison certificate. Run: OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 python3 -B finite_gap.py
Float Cholesky proposes integer factors only. All acceptance tests are integer/rational.
Requires GCC/G++ with OpenMP, NumPy, SciPy; assert statements must not be disabled.
"""
import os, subprocess, ctypes, tempfile
from itertools import product
from fractions import Fraction as F
from math import factorial, sqrt
from collections import Counter
from functools import lru_cache
import numpy as np
import scipy.sparse as sp
from scipy.linalg import cholesky
if not __debug__: raise RuntimeError("assertions required")
i64=np.int64
S=1<<30
assert np.dtype(i64).itemsize==8
lo,hi=F(1051271,1000000),F(1051272,1000000)
part=sum(F(1,(20**k)*factorial(k)) for k in range(7))
assert lo<part<part+F(1,20**7*factorial(7))*F(160,159)<hi

def fiber_check():
 ncases=0
 for v in (2,3):
  for b in range(4):
   for c in range(b,4):
    states=[(p,q) for p in range(-1,v*b) for q in range(-1,v*c) if p<0 or q<0 or p%v!=q%v]
    n=len(states)
    if n<2:continue
    M=[[1-int(i==j) for i in range(n)] for j in range(n)]
    for i,(p,q) in enumerate(states):
     for j,(r,s) in enumerate(states[:i]):
      if (p==r and (q<0)!=(s<0)) or (q==s and (p<0)!=(r<0)):
       M[i][i]+=4;M[j][j]+=4;M[i][j]-=4;M[j][i]-=4
    prev=1
    for k in range(n):
     pivot=M[k][k]; assert pivot>0
     for i in range(k+1,n):
      for j in range(k+1,n):
       M[i][j],rem=divmod(M[i][j]*pivot-M[i][k]*M[k][j],prev); assert rem==0
     prev=pivot
    ncases+=1
 assert ncases==18
 print("PASS: 18 nontrivial port-fiber integer tests")
@lru_cache(None)
def enclose(h,k,r):
 def val(a,b):return ((a if h>=0 else b)**h)*(a**6+a**10)**r*S/(2**k)
 lower=val(lo,hi)//1
 upper=-((-val(hi,lo))//1)
 insert=(lower*(1+hi**(-4)))//1
 assert lower>0 and upper>=lower and insert>0
 return lower,upper,insert
E=((0,1,0),(2,3,0),(0,2,1),(1,3,1))
def repl(x,i,s):return x[:i]+(s,)+x[i+1:]
def occ(s,t):return s>=2 and (s-2)%3!=t
def deg(e):
 D=[0]*4;Z=[0]*4
 for h,(i,j,t) in zip(e,E):
  if h>0:D[i]+=1;D[j]+=1;Z[i]+=int(h in (2,4));Z[j]+=int(h in (3,4))
 return D,Z
def weights(x):
 m=sum(s>=2 for s in x); a=sum(s>=5 for s in x);r=x.count(1)
 h=-20*m-12*a;k=0
 for i,j,t in E:
  s,q=x[i],x[j]
  if s>=2 and q>=2:
   h+=3
   if occ(s,t) and occ(q,t):h+=13+12*(s>=5 and q>=5);k+=1
  elif (s>=2 and q==1) or (q>=2 and s==1):h+=2
 return h,k,r

def construct(model):
 idmap={};area=[];base={};g=[];aux=[]
 for x in product(range(8),repeat=4):
  h,k,r=weights(x); base[x]=enclose(h,k,r)
  opts=[]
  for i,j,t in E:
   if occ(x[i],t) and occ(x[j],t):
    opts.append([0]+[1+d+2*b for d in range(1+int(model==0 and x[i]>=5)) for b in range(1+int(model==0 and x[j]>=5))])
   else:opts.append([0])
  for e in product(*opts):
   D,Z=deg(e)
   if max(Z)>1:continue
   mass=2**sum(s in (4,7) for s in x)
   for i in range(4):mass*=((1,3,6) if model==2 else (1,2,2))[D[i]-Z[i]]
   idmap[x,e]=len(area)
   area.append(base[x][1]*mass);g.append(mass);aux.append((D,Z))
 I=[];J=[];V=[]
 for (x,e),i in idmap.items():
  def add(y,k,q,rr=False):
   j=idmap.get((y,k))
   if j is None:return
   w=q*g[i]*(base[x][2] if rr else min(base[x][0],base[y][0]))
   assert i!=j and w>0 and type(w)==int
   I.append(i);J.append(j);V.append(w)
  for b,s in enumerate(x):
   if s>=2:
    for target in range(s+1,5 if s<5 else 8):add(repl(x,b,target),e,189*(1+(target in (4,7))))
    if s<5:add(repl(x,b,s+3),e,756)
   elif s==0:
    for target in (2,3,4):add(repl(x,b,target),e,108*(1+(target==4)))
    add(repl(x,b,1),e,108,True)
  for k,z in enumerate(e):
   if z:add(x,repl(e,k,0),42)
 # The global entrywise sum bounds every intermediate signed sparse reduction.
 assert 16*sum(V)+41*sum(area)<2**63
 A=sp.csr_matrix((V,(I,J)),shape=(len(area),len(area)),dtype=i64);A=A+A.T
 mass=np.array(area,dtype=i64)
 C=sp.diags(4*A.sum(axis=1).A1-41*mass,dtype=i64,format="csr")-4*A
 assert C.dtype==i64 and len(area)==(23072,10000,10000)[model]
 assert (C-C.T).nnz==0 and np.array_equal(C.sum(axis=1).A1,-41*mass)
 print("model",model,"states",len(area),"mass",sum(area),"edge_weight",sum(V),flush=True)
 return idmap,mass,C

# V4 of independent row/column flips, and the transpose interchanging them.
def geometry(idmap,mass,C):
 def action(g):
  out=[]
  for x,e in idmap:
   X=[0]*4;B=[0]*4
   for i,s in enumerate(x):
    if g==4:
     j=(0,2,1,3)[i];s=(0,1,3,2,4,6,5,7)[s]
    else:j=i^g
    X[j]=s
   for k,z in enumerate(e):
    if g==4:h=k^2
    else:
     h=k^(int(bool(g & (2 if k<2 else 1))))
     if g & (1 if k<2 else 2):z=(0,1,3,2,4)[z]
    B[h]=z
   out.append(idmap[tuple(X),tuple(B)])
  p=np.array(out)
  assert np.array_equal(p[p],np.arange(len(p))) and np.array_equal(mass[p],mass)
  assert (C[p][:,p]-C).nnz==0
  return p
 P=[action(g) for g in range(5)]
 assert np.array_equal(P[1][P[2]],P[3]) and np.array_equal(P[4][P[1]][P[4]],P[2])
 return P

def sector(P,a,t):
 n=len(P[0]);I=[];J=[];V=[];seen=set();col=0
 for i in range(n):
  if i in seen:continue
  signs={};bad=False
  for tr in range(1+int(t!=0)):
   seed=P[4][i] if tr else i
   for g in range(4):
    r=P[g][seed];sign=(-1)**((a&g).bit_count())*(t if tr else 1)
    if r in signs and signs[r]!=sign:bad=True
    signs[r]=sign
  seen.update(signs)
  if bad:continue
  for r,v in signs.items():I.append(r);J.append(col);V.append(v)
  col+=1
 U=sp.csr_matrix((V,(I,J)),shape=(n,col),dtype=i64)
 assert np.max(np.diff(U.indptr))<=1
 for k in (1,2):
  assert (U[P[k]]-((-1)**((a&k).bit_count()))*U).nnz==0
 if t:assert (U[P[4]]-t*U).nnz==0
 return U

# Cholesky generates a dyadic witness; this CPU routine checks its exact Gram.
GRAM=r"""
#include <stdint.h>
extern "C" int gram(int n, const int32_t *r, int64_t *out){
 for(int i=0;i<n;i++){
  __int128 z=0;
  for(int j=0;j<n;j++){
   int64_t x=r[(int64_t)n*i+j]; if(j>i && x) return 1;
   z+=x*x;
  }
  if(z>((__int128)1<<60)) return 2;
 }
 // By Cauchy-Schwarz every partial dot product has magnitude <= 2^60.
 #pragma omp parallel for schedule(dynamic,8)
 for(int i=0;i<n;i++){
  const int32_t *a=r+(int64_t)n*i;
  for(int j=0;j<=i;j++){
   const int32_t *b=r+(int64_t)n*j; int64_t z=0;
   #pragma omp simd reduction(+:z)
   for(int k=0;k<=j;k++)z+=(int64_t)a[k]*b[k];
   out[(int64_t)n*i+j]=z;out[(int64_t)n*j+i]=z;
  }
 }
 return 0;
}
"""
def compiler():
 with tempfile.TemporaryDirectory() as d:
  path=os.path.join(d,"gram.so")
  subprocess.run(["g++","-std=c++17","-O3","-march=native","-fopenmp","-fPIC","-shared","-o",path,"-x","c++","-"],input=GRAM.encode(),check=True)
  lib=ctypes.CDLL(path);gram=lib.gram;gram.argtypes=[ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p];gram.restype=ctypes.c_int
 return gram

def proof(C,mass,U,rank,gram):
 n=U.shape[1]
 assert 0<n<8192
 m=abs(U).T@mass; B=(U.T@C@U).tocsr()
 assert m.dtype==i64 and B.dtype==i64 and (B-B.T).nnz==0 and min(m)>0
 k=np.array([((int(v)-1).bit_length()+1)//2 for v in m],dtype=i64)
 assert min(k)>=0 and max(k)<=22
 # B=4*L_int - 41*mass; normalize by 4*2^14 and diagonal powers of 2.
 # Exact units 2^-60 yield exponent 60-16-k_i-k_j=44-k_i-k_j.
 d=np.exp2(-k.astype(float)); rank_v=np.zeros(n,dtype=i64)
 if rank:
  rank_v=np.rint((1<<30)*d*m*sqrt(82/(2**16*int(m.sum())))).astype(i64)
 assert np.max(np.abs(rank_v))<1<<29
 # Float proposal (no trust in LAPACK needed).
 T=B.toarray(order="F").astype(float)
 T*=d[None,:];T*=d[:,None];T*=2.**(-16)
 if rank:T+=np.outer(rank_v,rank_v)*2.**(-60)
 T[np.diag_indices(n)]-=2.**(-15)
 T=cholesky(T,lower=True,overwrite_a=True)
 T*=2.**30;np.rint(T,out=T)
 assert np.isfinite(T).all() and T.max()<=2**30 and T.min()>=-(2**30)
 R=np.ascontiguousarray(T,dtype=np.int32);del T
 G=np.empty((n,n),dtype=i64)
 assert gram(n,R.ctypes.data,G.ctypes.data)==0
 del R
 margin=1<<62
 for start in range(0,n,128):
  stop=min(n,start+128);rows=slice(start,stop)
  shift=44-k[rows,None]-k[None,:]
  H=B[rows].toarray()
  assert (np.abs(H)<=np.right_shift(i64(1<<60),shift)).all()
  H<<=shift
  H+=np.outer(rank_v[rows],rank_v)
  H-=G[rows]
  ids=np.arange(start,stop);diag=H[ids-start,ids].copy()
  H[ids-start,ids]=0
  assert (diag>0).all() and np.max(np.abs(H))<1<<49
  delta=diag-np.abs(H).sum(axis=1,dtype=i64)
  margin=min(margin,int(min(delta)))
 assert margin>0
 return margin

def check(model,gram):
 idmap,mass,C=construct(model)
 P=geometry(idmap,mass,C)
 n=0
 for a,t in [(0,1),(0,-1),(3,1),(3,-1),(1,0)]:
  U=sector(P,a,t);mult=2 if a==1 else 1
  if a==1:assert sector(P,2,0).shape==U.shape
  n+=mult*U.shape[1]
  margin=proof(C,mass,U,a==0 and t==1,gram)
  print("  PASS sector",a,t,"dim",U.shape[1],"copies",mult,"margin/2^60",margin,flush=True)
 assert n==len(mass)
 print("PASS model",model,"gap > 41/96768",flush=True)
if __name__=="__main__":
 fiber_check();gram=compiler()
 for model in (1,2,0):check(model,gram)

