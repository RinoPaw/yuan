import pathlib,csv,json,statistics as st,numpy as np
O=pathlib.Path(__file__).resolve().parent;N=1024;rows=[]
for rate in (4,16):
 rr=list(csv.DictReader((O/f'40584_r{rate}.csv').open(encoding='utf-8-sig')))
 for s in range(144,152):
  z=[v for v in rr if int(v['seed'])==s];assert len(z)==7
  old=None
  for v in z:
   a,t,d=int(v['arm']),int(v['t']),int(v['delivery']);n,b,e,l=[int(v[k]) for k in ('occ','bound','energy','links')]
   start=old if a else (int(z[0]['occ']),0,2*N,0)
   assert n==start[0]+int(v['birth'])-int(v['death']) and b==start[1]+int(v['fold'])-int(v['unfold'])-int(v['bounddeath']) and l==start[3]+int(v['linkbirth'])-int(v['linkdeath'])
   assert int(v['charge0'])==start[2] and e+int(v['use'])+int(v['heat'])==start[2]+int(v['feed'])
   assert int(v['use'])==sum(int(v[k]) for k in ('opcost','bindcost','birthcost','movecost','releasecost','linkcost','signal_cost','freightcost'))
   assert int(v['freightcost'])==2*int(v['freight'])
   assert int(v['enabled_birth'])<=int(v['birth']) and int(v['enabled_birth'])<=int(v['delivered_target'])
   if a==10 or d==3:assert int(v['enabled_birth'])==int(v['delivered_target'])==0
   if t==0:continue
   raw=(O/f'deliver_{d}_{rate if a==1 else 0}_3_2_2_0_2_32_5_4_0_{s}_{a}_{t}.bin').read_bytes();assert len(raw)==20*N
   f,H,link=np.frombuffer(raw,dtype='u1',offset=N,count=3*N).reshape(3,N);g=np.frombuffer(raw,dtype='<u4',offset=4*N,count=N);A,B,C=np.frombuffer(raw,dtype='<i4',offset=8*N).reshape(3,N)
   cnt=np.array([i.bit_count() for i in range(16)])[link];ok=g!=0xffffffff
   assert n==ok.sum() and b==H.sum() and e==f.sum() and f.max()<=4 and l==cnt.sum() and not np.any(H[~ok])
   assert min(A.min(),B.min(),C.min())>=0 and n+b+l+A.sum()+C.sum()==n+b+l+B.sum()+C.sum()==N
   if a==0:old=(n,b,e,l)
   else:rows.append(dict(rate=rate,seed=s,delivery=d if a==1 else 4,occ=n,links=l,birth=int(v['birth']),freight=int(v['freight']),new=int(v['enabled_birth']),delivered=int(v['delivered_target']),qualified=int(v['qualified'])))
(O/'40585_metrics.json').write_text(json.dumps(rows,indent=2))
for rate in (4,16):
 for d in range(5):
  z=[v for v in rows if (v['rate'],v['delivery'])==(rate,d)]
  print(rate,d,{k:round(st.mean(v[k] for v in z),3) for k in ('occ','links','birth','freight','new','delivered','qualified')})

