import pathlib,json,csv,numpy as np,statistics as st
O=pathlib.Path(__file__).resolve().parent;rows=[]
rng=np.random.default_rng(40557)
def prop(g,bit,out):
 p=np.zeros(g.shape,dtype=np.int32)
 for u in range(8):p+=(((g>>(3*u))^(g>>(3*(u^bit))))&out)!=0
 return p
def role(g):
 p=prop(g,1,4);q=prop(g,2,1);ok=g!=0xffffffff
 if ok.sum()<2:return 0.,0.,0.
 a,b=p[ok]/8,q[ok]/8
 corr=np.corrcoef(a,b)[0,1] if min(a.std(),b.std())>0 else 0.
 # fraction with high propensity in only one channel; descriptive engineered channels
 spec=np.mean(((a>=.5)&(b<.5))|((b>=.5)&(a<.5)))
 joint=[]
 for ax in (0,1):
  v=np.roll(ok,1,axis=ax)&ok;d=np.abs(p-np.roll(p,1,axis=ax))+np.abs(q-np.roll(q,1,axis=ax))
  joint.extend(d[v]/16)
 return float(corr),float(spec),float(np.mean(joint)) if joint else 0.
for L in (16,32):
 r=list(csv.DictReader((O/f'40556_L{L}.csv').open(encoding='utf-8-sig')))
 for m in range(4):
  for h in (50,85):
   for s in range(40,48):
    z=[v for v in r if tuple(int(v[k]) for k in ('mode','density','seed'))==(m,h,s)];assert len(z)==8
    for a,t in [(0,512)]+[(a,768) for a in range(1,6)]:
     v=next(v for v in z if int(v['arm'])==a and int(v['t'])==t*L*L)
     raw=(O/f'mobile_32_{h}_{L}_{m}_1_{s}_{a}_{t*L*L}.bin').read_bytes();N=L*L;assert len(raw)==17*N
     g=np.frombuffer(raw,dtype='<u4',count=N,offset=N).reshape(L,L);A,B,C=np.frombuffer(raw,dtype='<i4',offset=5*N).reshape(3,L,L);ok=g!=0xffffffff;n=int(ok.sum())
     assert min(A.min(),B.min(),C.min())>=0 and n+A.sum()+C.sum()==n+B.sum()+C.sum()==N
     if a==0:pre=n;start=int(z[0]['occupied'])
     else:start=pre
     assert n==start+int(v['births'])-int(v['deaths'])
     p=prop(g[ok],1,4).sum();q=prop(g[ok],2,1).sum()
     assert p==int(v['propensity_sum']) and q==int(v['mobility_sum'])
     corr,spec,dist=role(g);null=[]
     for _ in range(8):
      y=g.copy();y[ok]=rng.permutation(y[ok]);null.append(role(y)[2])
     rows.append(dict(L=L,mode=m,layout=h,seed=s,arm=a,occ=n/N,bindp=float(p/max(1,8*n)),movep=float(q/max(1,8*n)),bindrate=int(v['linked'])/max(1,int(v['bind_try'])),moverate=int(v['gate_moves'])/max(1,int(v['move_try'])),moves=int(v['gate_moves'])/N,pairs=float(C.sum()/max(1,A.sum()+C.sum())),types=len(set(g[ok])),corr=corr,spec=spec,role_dist=dist,null_dist=float(np.mean(null))))
(O/'40557_mobile_metrics.json').write_text(json.dumps(rows,indent=2))
for L in (16,32):
 for h in (50,85):
  for m in range(4):
   z=[r for r in rows if (r['L'],r['layout'],r['mode'])==(L,h,m)]
   print(L,h,m,{a:[round(st.mean(r[k] for r in z if r['arm']==a),4) for k in ('occ','bindp','movep','bindrate','moves','pairs','spec','role_dist','null_dist')] for a in (0,1,2,3,4,5)})

