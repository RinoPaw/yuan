"""Exact finite local certificates. No seed, solver tolerance or stochastic run."""
from itertools import combinations_with_replacement, product

def fibre(v, b, c):
    states=[(p,q) for p in range(-1,v*b) for q in range(-1,v*c)
            if p<0 or q<0 or p%v!=q%v]
    n=len(states)
    M=[[1-(i==j) for j in range(n)] for i in range(n)] # J - I
    for i,(p,q) in enumerate(states):
        for j in range(i):
            r,s=states[j]
            if (p==r and (q<0)!=(s<0)) or (q==s and (p<0)!=(r<0)):
                M[i][i]+=4;M[j][j]+=4;M[i][j]-=4;M[j][i]-=4
    return M

def exact_sylvester(M):
    n=len(M); prev=1
    for k in range(n-1):
        pivot=M[k][k]; assert pivot>0
        for i in range(k+1,n):
            left=M[i][k]
            for j in range(k+1,n):
                M[i][j], rem=divmod(pivot*M[i][j]-left*M[k][j],prev)
                assert rem==0
        prev=pivot
    assert M[-1][-1]>0
    return M[-1][-1]

mx=()
for v in (2,3):
    for b,c in combinations_with_replacement(range(4),2):
        M=fibre(v,b,c); n=len(M)
        if n==1:
            print(v,b,c,n,"trivial zero-mean subspace")
        else:
            det=exact_sylvester(M)
            print(v,b,c,n,det)
            mx=max(mx,(n,det))

# Exact size of the simultaneous port-invariant block: no lattice D4 quotient.
E=[(0,1,0),(0,2,3),(1,3,3),(2,3,0)]
N=[0,0,0];M=[0,0,0]
for x in product(range(11),repeat=4):
    edges=[(i,j) for i,j,d in E if 1<=x[i]<=8 and 1<=x[j]<=8 and (x[i]-1)%4!=d and (x[j]-1)%4!=(d+2)%4]
    for k in range(1<<len(edges)):
        deg=[0]*4
        for b,(i,j) in enumerate(edges):
            if k&(1<<b):
                deg[i]+=1;deg[j]+=1
        tagged=1
        for i in range(4):
            if x[i] in (5,6,7,8):
                tagged*=1+deg[i]
        for m in range(3):
            M[m]+=1
            N[m]+=tagged if m==0 else 1
print("max_dimension_determinant",mx)
print("macro_counts",M,"invariant_block_counts",N)
assert M==[43553,43553,43553] and mx[0]==73 and N==[120311,43553,43553]
