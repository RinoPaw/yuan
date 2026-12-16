import sys,pathlib,json,numpy as np,statistics as st
O=pathlib.Path(__file__).resolve().parent;B=O.parent/'batch35';rng=np.random.default_rng(40547)
I=np.arange(512,dtype=np.uint16);ident=sum(i<<(3*i) for i in range(8));EMPTY=0xffffffff
acts=[(i,j,k) for i in range(9) for j,k in ((i-1,i+1),(i+1,i-1),(i-3,i+3),(i+3,i-3)) if 0<=j<9 and 0<=k<9 and ((i//3==j//3==k//3) or (i%3==j%3==k%3))]
schedule=[acts[k] for k in rng.integers(0,len(acts),24)]
# 16 predefined patches per half; identical schedules on every branch.
pos=np.concatenate([np.stack([rng.integers(h,h+14,16),rng.integers(0,32,16)],1) for h in (0,16)])
idx=np.array([[(int(y)+dy)*32+(int(x)+dx)%32 for dy in range(3) for dx in range(3)] for y,x in pos])
def assay(g):
 g=np.where(g==EMPTY,ident,g).astype(np.uint32)[idx]
 v=np.tile(I,(len(idx),1))
 for i,j,k in schedule:
  a=((v>>i)&1)|(((v>>j)&1)<<1)|(((v>>k)&1)<<2)
  b=(g[:,i,None]>>(3*a))&7;mask=(1<<i)|(1<<j)|(1<<k)
  v=((v&(~mask&511))|((b&1)<<i)|(((b>>1)&1)<<j)|(((b>>2)&1)<<k)).astype(np.uint16)
 assert np.all(np.sort(v,axis=1)==I)
 out=((v[:,:,None]>>np.arange(9))&1).astype(bool)
 e=np.stack([(out!=out[:,I^(1<<i)]).mean(1) for i in range(9)],axis=1)
 return v,e
rows=[]
for m in (int(sys.argv[1]),):
 for dens in (50,85):
  for s in range(8,16):
   def read(a,t):return np.fromfile(B/f'long_32_{dens}_32_{m}_1_{s}_{a}_{t*1024}.bin',dtype='<u4',offset=1024,count=1024)
   g=read(0,512);v,e=assay(g)
   for a in (1,2,3,4):
    for t in (640,1024):
     q=read(a,t);w,f=assay(q);null=[]
     for _ in range(4):
      r=q.copy()
      # shuffle gate identity only within each half, keeping vacancies unchanged
      for half in (r[:512],r[512:]):
       k=half!=EMPTY;half[k]=rng.permutation(half[k])
      u,z=assay(r);null.append((np.mean(v[:16]==u[:16]),np.mean(np.abs(e[:16]-z[:16]))))
     rows.append(dict(mode=m,seed=s,dens=dens,arm=a,t=t,density=float(np.mean(q[:512]!=EMPTY)),exact=float(np.mean(v[:16]==w[:16])),effect_error=float(np.mean(np.abs(e[:16]-f[:16]))),null_exact=float(np.mean([x[0] for x in null])),null_error=float(np.mean([x[1] for x in null])),dependency=float(np.mean((f[:16]>0).sum(1)))))
(O/f'40547_recovery_{sys.argv[1]}.json').write_text(json.dumps(rows,indent=2))
for m in (int(sys.argv[1]),):
 for a in (1,2,3,4):
  for t in (640,1024):
   z=[r for r in rows if (r['mode'],r['arm'],r['t'])==(m,a,t)]
   print(m,a,t,{k:round(st.mean(r[k] for r in z),5) for k in ('density','exact','null_exact','effect_error','null_error','dependency')})


