import pathlib,json,numpy as np,statistics as st
O=pathlib.Path(__file__).resolve().parent;N=1024;rng=np.random.default_rng(40599);rows=[]
def assay(r,raw):
 occ=raw[:,:,0]>=0
 scores=np.zeros(5,float)
 a=r&3;b=4*((r>>3)&3)+((r>>6)&3);c=4*((r>>9)&3)+((r>>12)&3)
 novelact=(a>=2);newb=~np.isin(b,[3,4,6,9,12,14]);newc=~np.isin(c,[3,4,6,9,12,14])
 for ax in (0,1):
  for d in (-1,1):
   q=np.roll(raw,d,axis=ax);f=q[:,:,2:6];v=q[:,:,6:10]
   def take(x,i):return np.take_along_axis(x,i.astype(int)[...,None],axis=-1)[...,0]
   ac=occ&(q[:,:,1]>0)&(take(f,a)>0)
   bb=occ&(q[:,:,0]<0)&(take(v,b//4)>0)&(take(f,b%4)>0)
   cc=occ&(q[:,:,0]<0)&(take(v,c//4)>0)&(take(f,c%4)>0)
   scores+=np.array([ac.sum(),(ac&novelact).sum(),(bb.sum()+cc.sum())/2,((bb&newb).sum()+(cc&newc).sum())/2,occ.sum()])
 return scores
for m in (2,3):
 for s in range(160,168):
  for a,t in ((0,512),(1,768)):
   raw=np.fromfile(O/f'dyn_32_16_{s}_{m}_4_{a}_{t*N}.bin',dtype='<i4').reshape(32,32,11)
   r=raw[:,:,10].astype('uint32');obs=assay(r,raw);null=[];groups=[]
   for i in range(16):groups.append(raw[:,:,0]==i)
   for _ in range(32):
    rr=r.copy()
    for g in groups:rr[g]=rng.permutation(rr[g])
    null.append(assay(rr,raw))
   rows.append(dict(mode=m,seed=s,arm=a,actual=obs.tolist(),shuffle=np.mean(null,axis=0).tolist()))
(O/'40599_frozen.json').write_text(json.dumps(rows,indent=2))
for m in (2,3):
 for a in (0,1):
  z=[v for v in rows if (v['mode'],v['arm'])==(m,a)]
  print(m,a,'actual',np.sum([v['actual'] for v in z],0),'shuffle',np.sum([v['shuffle'] for v in z],0))

