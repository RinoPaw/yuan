import pathlib,json,numpy as np,statistics as st
O=pathlib.Path(__file__).resolve().parent;rows=[];rng=np.random.default_rng(40578)
for L in (16,32):
 N=L*L
 for pol in (1,2,3):
  for s in range(120,128):
   for a,t in ((0,512),(1,768)):
    raw=(O/f'link_{pol}_0_2_{L}_5_4_0_{s}_{a}_{t*N}.bin').read_bytes()
    f,H,l=np.frombuffer(raw,dtype='u1',offset=N,count=3*N).reshape(3,L,L)
    g=np.frombuffer(raw,dtype='<u4',offset=4*N,count=N).reshape(L,L)
    A,B,C=np.frombuffer(raw,dtype='<i4',offset=8*N).reshape(3,L,L)
    occ=g!=0xffffffff;res=((A>0)&(B>0)|(C>0))&(f>=2)
    shifts=((0,1),(0,-1),(1,1),(1,-1))
    adj=[np.roll(occ,-d,axis=ax) for ax,d in shifts]
    far=[np.roll(occ,-2*d,axis=ax) for ax,d in shifts]
    def probe(mask):
     rem=[((mask>>k)&1).astype(bool)&far[k] for k in range(4)]
     n=np.sum(rem,axis=0);add=0;replace=0;eligible=0;remote=0
     for j,(ax,d) in enumerate(shifts):
      valid=occ&~adj[j]&np.roll(res,-d,axis=ax)
      local=np.any([adj[k] for k in range(4) if k!=j],axis=0)
      eligible+=int(valid.sum());remote+=int((valid&(n>0)).sum())
      add+=int((valid&~local&(n>0)).sum());replace+=int((valid&local&(n>0)).sum())
     return np.array([eligible,remote,add,replace,int(np.sum((mask>0)&~occ))])
    obs=probe(l);null=[]
    for _ in range(16):
     q=rng.integers(0,4,l.shape,dtype=np.uint8);r=((l<<q)|(l>>(4-q)))&15;null.append(probe(r))
    rows.append(dict(L=L,policy=pol,seed=s,arm=a,obs=obs.tolist(),null=np.mean(null,axis=0).tolist()))
(O/'40578_opportunity.json').write_text(json.dumps(rows,indent=2))
for L in (16,32):
 for pol in (1,2,3):
  for a in (0,1):
   z=[r for r in rows if (r['L'],r['policy'],r['arm'])==(L,pol,a)]
   print(L,pol,a,'eligible remote additive overlap empty_source',np.sum([r['obs'] for r in z],axis=0).tolist(),'rotated',np.round(np.sum([r['null'] for r in z],axis=0),3).tolist())

