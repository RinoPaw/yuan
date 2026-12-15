import pathlib,csv,json,numpy as np,statistics as st
O=pathlib.Path(__file__).resolve().parent;N=1024;rows=[]
for rate in (4,16):
 rr=list(csv.DictReader((O/f'40583_r{rate}.csv').open(encoding='utf-8-sig')))
 for s in range(136,144):
  z=[v for v in rr if int(v['seed'])==s];assert len(z)==7
  old=None
  for v in z:
   a,t=int(v['arm']),int(v['t']);n,b,e,l=[int(v[k]) for k in ('occ','bound','energy','links')]
   start=old if a else (int(z[0]['occ']),0,2*N,0)
   assert n==start[0]+int(v['birth'])-int(v['death']) and b==start[1]+int(v['fold'])-int(v['unfold'])-int(v['bounddeath']) and l==start[3]+int(v['linkbirth'])-int(v['linkdeath'])
   assert int(v['charge0'])==start[2] and e+int(v['use'])+int(v['heat'])==start[2]+int(v['feed'])
   assert int(v['use'])==sum(int(v[k]) for k in ('opcost','bindcost','birthcost','movecost','releasecost','linkcost','signal_cost','freightcost'))
   assert int(v['freight'])==int(v['freightcost'])
   if a==10:assert int(v['freight'])==0
   if t==0:continue
   raw=(O/f'flux_{rate if a else 1}_3_2_2_0_2_32_5_4_0_{s}_{a}_{t}.bin').read_bytes();assert len(raw)==20*N
   if a in (0,10):assert raw==(O/f'net_3_2_2_0_2_32_5_4_0_{s}_{a}_{t}.bin').read_bytes()
   f,H,link=np.frombuffer(raw,dtype='u1',offset=N,count=3*N).reshape(3,N);g=np.frombuffer(raw,dtype='<u4',offset=4*N,count=N);A,B,C=np.frombuffer(raw,dtype='<i4',offset=8*N).reshape(3,N)
   cnt=np.array([i.bit_count() for i in range(16)])[link];ok=g!=0xffffffff
   assert n==ok.sum() and b==H.sum() and e==f.sum() and f.max()<=4 and l==cnt.sum() and not np.any(H[~ok])
   assert min(A.min(),B.min(),C.min())>=0 and n+b+l+A.sum()+C.sum()==n+b+l+B.sum()+C.sum()==N
   if a==0:old=(n,b,e,l)
   if a:rows.append(dict(rate=rate,seed=s,arm=a,occ=n,links=l,freight=int(v['freight']),birth=int(v['birth']),energy=e,source_stock=float(np.mean((A+B+2*C)[link>0])) if np.any(link) else 0))
(O/'40583_metrics.json').write_text(json.dumps(rows,indent=2))
for rate in (4,16):
 for a in (1,10,11,12,13):
  z=[v for v in rows if (v['rate'],v['arm'])==(rate,a)]
  print(rate,a,{k:round(st.mean(v[k] for v in z),3) for k in ('occ','links','freight','birth','energy','source_stock')})
for rate in (4,16):
 z=[v for v in rows if v['rate']==rate]
 for a in (10,11,12,13):
  d=[next(v['occ'] for v in z if v['seed']==s and v['arm']==1)-next(v['occ'] for v in z if v['seed']==s and v['arm']==a) for s in range(136,144)]
  print('paired',rate,a,d,st.mean(d))
print('events',80*640*1792+16*1024*1792)

