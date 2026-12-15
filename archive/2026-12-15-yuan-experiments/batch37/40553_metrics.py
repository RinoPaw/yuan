import pathlib,json,csv,numpy as np,statistics as st
O=pathlib.Path(__file__).resolve().parent
def propensity(g):
 v=np.zeros(g.shape,np.int32)
 for u in range(8):v+=(((g>>(3*u))^(g>>(3*(u^1))))&4)!=0
 return v
rows=[]
for exp,prefix,seeds in [(40551,'link',range(16)),(40552,'genlink',range(16,32))]:
 for L in (16,32):
  rr=list(csv.DictReader((O/f'{exp}_L{L}.csv').open(encoding='utf-8-sig')))
  for m in (3,4,5):
   for h in (50,85):
    for s in seeds:
     z=[v for v in rr if tuple(int(v[k]) for k in ('mode','density','seed'))==(m,h,s)]
     assert len(z)==6
     for a,t in [(0,512),(1,768),(2,768),(3,768)]:
      v=next(v for v in z if int(v['arm'])==a and int(v['t'])==t*L*L)
      p=O/f'{prefix}_32_{h}_{L}_{m}_1_{s}_{a}_{t*L*L}.bin'
      raw=p.read_bytes();N=L*L;assert len(raw)==13*N
      g=np.frombuffer(raw,dtype='<u4',offset=N,count=N);A=np.frombuffer(raw,dtype='<i4',offset=5*N,count=N);B=np.frombuffer(raw,dtype='<i4',offset=9*N,count=N)
      ok=g!=0xffffffff;n=int(ok.sum())
      assert np.all(A>=0) and np.all(B>=0) and n+A.sum()==n+B.sum()==N
      if a==0:start=int(z[0]['occupied']);pre=n
      else:start=pre
      assert n==start+int(v['births'])-int(v['deaths'])
      fa,fb,c,elig,lk=[int(v[k]) for k in ('fluxA','fluxB','cotrans','eligible','linked')]
      assert c<=min(fa,fb) and lk<=elig and max(fa,fb)<=elig
      p=propensity(g[ok]);total=int(p.sum())
      if exp==40552:assert total==int(v['propensity_sum']) and n==int(v['occ_check'])
      rows.append(dict(exp=exp,L=L,mode=m,hetero=h==85,seed=s,arm=a,occupancy=n/N,types=len(set(g[ok])),overlap=float(np.minimum(A,B).sum()/max(1,A.sum())),p=float(total/max(1,8*n)),flux=(fa+fb)/(2*elig),cotrans=c/max(1,min(fa,fb)),link=lk/elig,birth_prop=int(v['linkbirth'])/max(1,8*int(v['births'])) if exp==40552 else None))
(O/'40553_metrics.json').write_text(json.dumps(rows,indent=2))
for exp in (40551,40552):
 for L in (16,32):
  for h in (False,True):
   for m in (3,4,5):
    r=[v for v in rows if (v['exp'],v['L'],v['hetero'],v['mode'])==(exp,L,h,m)]
    print(exp,L,h,m, {a:[round(st.mean(v[k] for v in r if v['arm']==a),4) for k in ('occupancy','p','flux','cotrans','link','overlap')] for a in (0,1,2,3)})

