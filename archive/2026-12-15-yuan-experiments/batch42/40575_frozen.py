import pathlib,json,numpy as np,statistics as st
O=pathlib.Path(__file__).resolve().parent;N=1024;rng=np.random.default_rng(40575);rows=[]
def assay(g,f,A,B,C):
 occ=g!=0xffffffff;g=g.reshape(32,32);occ=occ.reshape(32,32);f=f.reshape(32,32);res=(C>0)|((A>0)&(B>0));res=res.reshape(32,32)
 adj=[np.roll(occ,-d,axis=a) for a,d in ((0,1),(0,-1),(1,1),(1,-1))]
 out=[]
 for d in range(4):
  p=[adj[d^1],adj[d^2],adj[d^3]];v=p[0].astype(np.uint32)+2*p[1]+4*p[2];k=sum(a.astype(int) for a in p)
  mask=occ&~adj[d]&(k>0)
  qualified=mask&np.roll(res,-(1 if d%2==0 else -1),axis=d//2)&(np.roll(f,-(1 if d%2==0 else -1),axis=d//2)>=2)
  def calc(w):
   z=(g>>(3*w))&7
   return np.where(z>=6,k/3,np.where(z<2,p[0],np.where(z<4,p[1],p[2])))
  native=calc(v);rot=sum(calc(((v<<r)|(v>>(3-r)))&7) for r in (0,1,2))/3
  for name,ok in [('geometric',mask),('resource_qualified',qualified)]:
   out.append((name,int(ok.sum()),float(native[ok].sum()),float(rot[ok].sum()),float((k[ok]/3).sum())))
 return {name:np.sum([r[1:] for r in out if r[0]==name],axis=0).tolist() for name in ('geometric','resource_qualified')}
for o in (5,6):
 for s in range(112,120):
  for a,t in ((0,512),(20,1024),(21,1536)):
   raw=(O/f'evolved_{o}_{o}_32_5_4_0_{s}_{a}_{t*N}.bin').read_bytes()
   f,H=np.frombuffer(raw,dtype='u1',offset=N,count=2*N).reshape(2,N);g=np.frombuffer(raw,dtype='<u4',offset=3*N,count=N);A,B,C=np.frombuffer(raw,dtype='<i4',offset=7*N).reshape(3,N)
   obs=assay(g,f,A,B,C);ok=g!=0xffffffff;null=[]
   for _ in range(16):
    q=g.copy()
    for h in (0,1):
     mask=ok&(H==h);q[mask]=rng.permutation(q[mask])
    null.append(assay(q,f,A,B,C))
   for name,v in obs.items():
    rows.append(dict(origin=o,seed=s,arm=a,probe=name,count=v[0],actual=v[1],rotated=v[2],uniform=v[3],shuffle=float(np.mean([r[name][1] for r in null]))))
(O/'40575_frozen.json').write_text(json.dumps(rows,indent=2))
for o in (5,6):
 for a in (0,20,21):
  for name in ('geometric','resource_qualified'):
   z=[r for r in rows if (r['origin'],r['arm'],r['probe'])==(o,a,name)];c=sum(r['count'] for r in z)
   print(o,a,name,'n',c,{k:round(sum(r[k] for r in z)/max(1,c),5) for k in ('actual','rotated','uniform','shuffle')})

