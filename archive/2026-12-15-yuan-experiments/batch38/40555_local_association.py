import pathlib,json,numpy as np,statistics as st
O=pathlib.Path(__file__).resolve().parent;B=O.parent/'batch37';rng=np.random.default_rng(40555)
def prop(g):
 z=np.zeros(g.shape)
 for u in range(8):z+=(((g>>(3*u))^(g>>(3*(u^1))))&4)!=0
 return z/8
def neigh(x):return sum(np.roll(x,d,axis=a) for a in (0,1) for d in (-1,1))
def score(g,C,A,B):
 occ=g!=0xffffffff;p=np.where(occ,prop(g),0);n=neigh(occ.astype(int));x=neigh(p)/np.maximum(1,n)
 # Match exact neighbor occupancy and binned local total free resources.
 total=A+B+2*C;y=2*C/np.maximum(1,total);ok=(n>0)&(total>0)
 xx=[];yy=[]
 for k in range(1,5):
  for j in (1,2,3,4,5):
   mask=ok&(n==k)&(np.minimum(total,5)==j)
   if mask.sum()>1:
    a,b=x[mask],y[mask];xx.extend(a-a.mean());yy.extend(b-b.mean())
 xx=np.array(xx);yy=np.array(yy);den=np.linalg.norm(xx)*np.linalg.norm(yy)
 return float(xx@yy/den) if den else 0.
rows=[]
for m in (4,5):
 for d in (1,4):
  for h in (50,85):
   for s in range(32,40):
    for arm,t in ((0,512),(1,768),(2,768),(3,768)):
     p=B/f'complex_32_{h}_32_{m}_{d}_{s}_{arm}_{t*1024}.bin';raw=p.read_bytes()
     g=np.frombuffer(raw,dtype='<u4',count=1024,offset=1024).reshape(32,32);A,D,C=np.frombuffer(raw,dtype='<i4',offset=5120).reshape(3,32,32)
     obs=score(g,C,A,D);null=[];ok=g!=0xffffffff
     for _ in range(16):
      q=g.copy();q[ok]=rng.permutation(q[ok]);null.append(score(q,C,A,D))
     rows.append(dict(mode=m,decay=d,layout=h,seed=s,arm=arm,obs=obs,null=float(np.mean(null)),excess=obs-float(np.mean(null))))
(O/'40555_local_association.json').write_text(json.dumps(rows,indent=2))
for m in (4,5):
 for a in (0,1,2,3):
  z=[r for r in rows if r['mode']==m and r['arm']==a];print(m,a,round(st.mean(r['obs'] for r in z),6),round(st.mean(r['null'] for r in z),6),round(st.mean(r['excess'] for r in z),6))

