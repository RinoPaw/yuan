import pathlib,json,numpy as np,statistics as st
O=pathlib.Path(__file__).resolve().parent
rng=np.random.default_rng(40542)
# Exact frozen 3x3 patch under a valid local schedule of collinear gate events.
schedules=[]
acts=[(i,j,k) for i in range(9) for j,k in ((i-1,i+1),(i+1,i-1),(i-3,i+3),(i+3,i-3)) if 0<=j<9 and 0<=k<9 and ((i//3==j//3==k//3) or (i%3==j%3==k%3))]
for _ in range(8):schedules.append([acts[n] for n in rng.integers(0,len(acts),24)])
I=np.arange(512,dtype=np.uint16)
def assay(patches):
 # shape (world, patch, 9) -> exact permutation of 512 states
 v=np.broadcast_to(I,(len(patches),8,512)).copy()
 for k in range(24):
  for p in range(8):
   i,j,l=schedules[p][k]
   a=((v[:,p]>>i)&1)|(((v[:,p]>>j)&1)<<1)|(((v[:,p]>>l)&1)<<2)
   b=(patches[:,p,i,None]>>(3*a))&7
   mask=(1<<i)|(1<<j)|(1<<l)
   v[:,p]=(v[:,p]&(~mask&511))|((b&1)<<i)|(((b>>1)&1)<<j)|(((b>>2)&1)<<l)
 assert np.all(np.sort(v,axis=2)==I)
 # expected number of affected output bits after single input bit flip, exact.
 out=np.stack([(v>>j)&1 for j in range(9)],axis=-1)
 effects=np.stack([(out!=out[:,:,I^(1<<i),:]).mean(axis=2) for i in range(9)],axis=2)
 essential=(effects>0).sum(axis=2).mean(axis=(1,2))
 remote=np.array([[abs(i//3-j//3)+abs(i%3-j%3)>=3 for j in range(9)] for i in range(9)])
 far=effects[:,:,remote].mean(axis=(1,2))
 return essential,far
rows=[]
for L in (16,32):
 pos=rng.integers(0,L,(8,8,2))
 coords=np.array([[(dy,dx) for dy in range(3) for dx in range(3)]])
 idx=((pos[:,:,None,0]+coords[None,:,:,0])%L)*L+(pos[:,:,None,1]+coords[None,:,:,1])%L
 for m in range(6):
  for rate in (16,128):
   def read(a,t):
    return np.stack([np.fromfile(O/f'perm_{L}_{m}_{rate}_{s}_{a}_{t*L*L}.bin',dtype='<u4',offset=L*L,count=L*L) for s in range(8)])
   init,early,late=[read(0,t) for t in (0,64,256)]
   null=np.stack([rng.permutation(v) for v in late])
   for label,g in [('initial',init),('early',early),('late',late),('shuffle',null),('intact',read(1,384)),('rewind',read(2,384)),('shuffled_fork',read(3,384)),('uncoupled',read(4,384))]:
    p=g[np.arange(8)[:,None,None],idx]
    d,f=assay(p)
    for s in range(8):rows.append(dict(L=L,mode=m,rate=rate,seed=s,arm=label,essential=float(d[s]),far=float(f[s])))
(O/'40542_patch_probe.json').write_text(json.dumps(rows,indent=2))
for L in (16,32):
 for rate in (16,128):
  for m in (0,2,3,4,5):
   a=[r for r in rows if (r['L'],r['rate'],r['mode'])==(L,rate,m)]
   print(L,rate,m,{k:[round(st.mean(r[v] for r in a if r['arm']==k),4) for v in ('essential','far')] for k in ('initial','early','late','shuffle','intact','uncoupled')})

