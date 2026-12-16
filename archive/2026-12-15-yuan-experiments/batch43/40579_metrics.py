import pathlib,csv,json,statistics as st,numpy as np
O=pathlib.Path(__file__).resolve().parent;rows=[]
for L in (32,):
 N=L*L
 for rate,pol in ((2,0),(2,3),(8,3)):
  rr=list(csv.DictReader((O/f'40579_r{rate}_p{pol}.csv').open(encoding='utf-8-sig')))
  for s in range(128,136):
   z=[v for v in rr if int(v['seed'])==s];assert len(z)==7
   old=None
   for v in z:
    a,t=int(v['arm']),int(v['t']);n,b,e,l=[int(v[k]) for k in ('occ','bound','energy','links')]
    x=[int(v[k]) for k in ('birth','death','fold','unfold','bounddeath','linkbirth','linkdeath')]
    start=old if a else (n-int(v['birth'])+int(v['death']),0,2*N,0)
    assert n==start[0]+x[0]-x[1] and b==start[1]+x[2]-x[3]-x[4] and l==start[3]+x[5]-x[6]
    assert int(v['charge0'])==start[2] and e+int(v['use'])+int(v['heat'])==start[2]+int(v['feed'])
    assert int(v['use'])==sum(int(v[k]) for k in ('opcost','bindcost','birthcost','movecost','releasecost','linkcost','signal_cost'))
    assert int(v['linkcost'])==x[5] and int(v['linked_birth'])<=x[0] and int(v['recursive_linkbirth'])<=x[5]
    if a==2:assert int(v['linked_birth'])==int(v['signal_cost'])==0
    if a==6:assert x[5]==0
    if a==8:assert int(v['signal_cost'])==0
    if t==0:continue
    raw=(O/f'parallel_{rate}_{pol}_0_2_{L}_5_4_0_{s}_{a}_{t}.bin').read_bytes();assert len(raw)==20*N
    f,H,link=np.frombuffer(raw,dtype='u1',offset=N,count=3*N).reshape(3,N);g=np.frombuffer(raw,dtype='<u4',offset=4*N,count=N);A,B,C=np.frombuffer(raw,dtype='<i4',offset=8*N).reshape(3,N)
    cnt=np.array([i.bit_count() for i in range(16)])
    ok=g!=0xffffffff;assert n==ok.sum() and b==H.sum() and e==f.sum() and f.max()<=4 and link.max()<=15 and l==cnt[link].sum() and not np.any(H[~ok])
    assert min(A.min(),B.min(),C.min())>=0 and n+b+l+A.sum()+C.sum()==n+b+l+B.sum()+C.sum()==N
    if a==0:old=(n,b,e,l)
    rows.append(dict(L=L,rate=rate,policy=pol,seed=s,arm=a,occ=n,links=l,birth=x[0],linkbirth=x[5],linkdeath=x[6],linked_birth=int(v['linked_birth']),linked_eligible=int(v['linked_eligible']),recursive=int(v['recursive_linkbirth']),signals=int(v['signal_cost']),linkcost=int(v['linkcost']),energy=e))
(O/'40579_metrics.json').write_text(json.dumps(rows,indent=2))

for rate,p in ((2,0),(2,3),(8,3)):
 for a in (0,1,2,3,6,7,8):
  z=[r for r in rows if (r['rate'],r['policy'],r['arm'])==(rate,p,a)]
  print(rate,p,a,{k:round(st.mean(v[k] for v in z),3) for k in ('occ','links','birth','linked_birth','linked_eligible','linkbirth','recursive','signals')})
