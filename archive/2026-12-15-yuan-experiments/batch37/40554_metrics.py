import pathlib,json,csv,numpy as np,statistics as st
O=pathlib.Path(__file__).resolve().parent
rr=list(csv.DictReader((O/'40554_L32.csv').open(encoding='utf-8-sig')));rows=[]
for m in (3,4,5,6):
 for d in (1,4):
  for h in (50,85):
   for s in range(32,40):
    z=[v for v in rr if tuple(int(v[k]) for k in ('mode','decay','density','seed'))==(m,d,h,s)]
    assert len(z)==6
    for a,t in [(0,512),(1,768),(2,768),(3,768)]:
     v=next(v for v in z if int(v['arm'])==a and int(v['t'])==1024*t)
     p=O/f'complex_32_{h}_32_{m}_{d}_{s}_{a}_{t*1024}.bin';b=p.read_bytes();assert len(b)==17*1024
     g=np.frombuffer(b,dtype='<u4',offset=1024,count=1024);A,B,C=np.frombuffer(b,dtype='<i4',offset=5120).reshape(3,1024)
     ok=g!=0xffffffff;n=int(ok.sum());assert min(A.min(),B.min(),C.min())>=0 and n+A.sum()+C.sum()==n+B.sum()+C.sum()==1024
     if a==0:pre=n;start=int(z[0]['occupied'])
     else:start=pre
     assert n==start+int(v['births'])-int(v['deaths'])
     gs=g[ok];p=sum(int(np.count_nonzero(((gs>>(3*u))^(gs>>(3*(u^1))))&4)) for u in range(8));assert p==int(v['propensity_sum'])
     rows.append(dict(mode=m,dissociation=d,hetero=h==85,seed=s,arm=a,occ=n/1024,paired=float(C.sum()/max(1,A.sum()+C.sum())),p=p/max(1,8*n),co=float((np.minimum(A,B).sum()+C.sum())/max(1,A.sum()+C.sum())),flux=(int(v['fluxA'])+int(v['fluxB']))/(2*int(v['eligible'])),births=int(v['births']),bound=int(v['linked']),types=len(set(gs))))
(O/'40554_metrics.json').write_text(json.dumps(rows,indent=2))
for h in (False,True):
 for d in (1,4):
  for m in (3,4,5,6):
   a=[v for v in rows if (v['hetero'],v['dissociation'],v['mode'])==(h,d,m)]
   print(h,d,m,{arm:[round(st.mean(v[k] for v in a if v['arm']==arm),4) for k in ('occ','paired','p','co','flux','types')] for arm in (0,1,2,3)})

