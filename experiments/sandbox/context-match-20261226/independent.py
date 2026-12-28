"""Independent scalar record list replay for the proposed learner. QR/SVD via lstsq,
no reuse of the batched prediction/update implementation."""
from inputs import *
from pathlib import Path
def estimate(x,z,n):
 if not x:return np.zeros(n)
 return np.linalg.lstsq(np.vstack([np.eye(n),np.array(x)]),np.r_[np.zeros(n),z],rcond=None)[0]
class Simple:
 def __init__(self):self.v=[]
 def compute(self,x):
  d=len(x);last=self.v[-36:][::-1];f=np.r_[1,x]
  b=float(np.clip(f@estimate([r[0] for r in last],[r[1] for r in last],d+1),-1,1))
  if last:
   sq=(np.stack([r[0][1:] for r in last])-x)**2
   which=[sq.sum(1).argmin()]+list(sq.argmin(0))
   z=np.array([last[q][1]-b for q in which])
  else:z=np.zeros(d+1)
  g=estimate([r[2] for r in last],[r[3] for r in last],d+1)
  return float(np.clip(b+g@z,-1,1)),(f,z,b)
 def push(self,ev,y):
  f,z,b=ev;self.v.append((f,y,z,y-b))
def verify():
 a=passive();b=mine()
 X,H,G,T,C,_=fruit()
 d=BASE/'results'
 tests=0
 with np.load(d/'passive.npz') as A:
  P=A['learn']
  for i in (0,3,4,5,283,286,287):
   s,k,w,j,x,o,*_=a[i];r=Simple()
   for t,q in enumerate(x):
    p,ev=r.compute(q)
    if t>=w:assert abs(p-P[i,t-w])<1e-10;tests+=1
    r.push(ev,o[t])
  print('11B matched',tests,flush=True)
 with np.load(d/'mine.npz') as A:
  Q=A['learn_pick'];P=A['learn_p'];V=A['learn_net']
  for i in (0,1,2,72,73,74,141,142,143):
   s,k,x,dist,dice,e,rp,y,_=b[i];r=Simple();skill=[[],[]]
   for t in range(360):
    cand=[r.compute(q) for q in x[t]]
    ready=all(len(z)>=2 and sum(z)/len(z)>=.75 for z in skill)
    scores=[(5+4*p+3*int(j>=2))*(.81 if j>=2 else 1)-dist[t,j]-.65*(j>=2) for j,(p,ev) in enumerate(cand)]
    pick=rp[t] if e[t] else max(range(4 if ready else 2),key=scores.__getitem__)
    assert pick==Q[i,t]
    assert all(abs(v[0]-P[i,t,j])<1e-10 for j,v in enumerate(cand));tests+=4
    ok=True
    if pick>=2:
     for edge in (0,1):
      ok=dice[t,edge]<.9;skill[edge].append(int(ok))
      if not ok:break
    if ok:r.push(cand[pick][1],y[t,pick])
    assert abs((5+4*y[t,pick]+3*(pick>=2))*ok-dist[t,pick]-.65*(pick>=2)-V[i,t])<1e-10
  print('11C vectors, own feedback and rewards OK, combined',tests,flush=True)
 with np.load(d/'fruit.npz') as A:
  for m in ('roll','common'):
   P=A[m+'_learn_p'];Q=A[m+'_learn_pick']
   for i in (0,17,173,255):
    r=Simple()
    for t in range(432):
     p,ev=r.compute(X[i,t]);val=6*p
     assert abs(val-P[i,t])<1e-9;tests+=1
     a=T[i,t] if val==H[i,t] else val>H[i,t]
     assert a==Q[i,t]
     if (C[i,t] if m=='common' else a):r.push(ev,G[i,t]/6)
  print('17C OK, total independent predictions checked',tests,flush=True)
if __name__=='__main__':verify()
