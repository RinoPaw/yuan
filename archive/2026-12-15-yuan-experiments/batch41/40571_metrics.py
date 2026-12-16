import pathlib,json,csv,statistics as st,numpy as np
O=pathlib.Path(__file__).resolve().parent;N=1024;rows=[]
for geo in (0,2):
 rr=list(csv.DictReader((O/f'40571_g{geo}.csv').open(encoding='utf-8-sig')))
 for s in range(104,112):
  z=[v for v in rr if int(v['seed'])==s];assert len(z)==19
  hist={}
  for v in z:
   a,t,rel=int(v['arm']),int(v['t'])//N,int(v['release']);n,b,e,act=[int(v[k]) for k in ('occ','bound','energy','active')]
   old=(int(z[0]['occ']),0,2*N) if a==0 else hist[0,512,4][:3] if a==20 else hist[20,1024,4][:3]
   assert n==old[0]+int(v['birth'])-int(v['death']) and b==old[1]+int(v['fold'])-int(v['unfold'])-int(v['bounddeath'])
   assert e+int(v['use'])+int(v['heat'])==int(v['charge0'])+int(v['feed']) and int(v['charge0'])==old[2]
   assert int(v['use'])==sum(int(v[k]) for k in ('opcost','bindcost','birthcost','movecost','releasecost'))
   if a==20:assert int(v['feed'])==0
   if a==22:assert int(v['fold'])==0
   if t==0:continue
   raw=(O/f'activate_{rel}_{geo}_32_2_4_0_{s}_{a}_{t*N}.bin').read_bytes();assert len(raw)==19*N
   if (a==0 or a==20 or (rel==4 and a==22 and t==1536)):
    assert raw==(O/f'native_{geo}_32_2_4_0_{s}_{a}_{t*N}.bin').read_bytes()
   f,H=np.frombuffer(raw,dtype='u1',offset=N,count=2*N).reshape(2,N);g=np.frombuffer(raw,dtype='<u4',offset=3*N,count=N);A,B,C=np.frombuffer(raw,dtype='<i4',offset=7*N).reshape(3,N)
   ok=g!=0xffffffff;aa=ok&(H==0);assert n==ok.sum() and b==H.sum() and e==f.sum() and act==aa.sum() and f.max()<=4 and not np.any(H[~ok])
   assert min(A.min(),B.min(),C.min())>=0 and n+b+A.sum()+C.sum()==n+b+B.sum()+C.sum()==N
   hist[a,t,rel]=(n,b,e,act,int(v['birth']),int(v['unfold']))
   if a==22:rows.append(dict(geom=geo,seed=s,release=rel,t=t-1024,occ=n,bound=b,active=act,birth=int(v['birth']),unfold=int(v['unfold']),extinct=n==0))
(O/'40571_metrics.json').write_text(json.dumps(rows,indent=2))
for g in (0,2):
 for r in (1,4,12,24):
  print(g,r,[(t,{k:round(st.mean(v[k] for v in rows if (v['geom'],v['release'],v['t'])==(g,r,t)),3) for k in ('occ','bound','active','birth','unfold','extinct')}) for t in (16,64,128,512)])
print('rows',len(rows),'total events',390070272+16*3072*1024)

