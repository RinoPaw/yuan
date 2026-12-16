import pathlib,json,csv,statistics as st,numpy as np
O=pathlib.Path(__file__).resolve().parent;N=1024;rows=[]
def op(ok,active,geo):
 q=active.reshape(32,32);v=ok.reshape(32,32);r=[np.roll(q,-d,axis=a) for a,d in ((0,1),(0,-1),(1,1),(1,-1))];o=[np.roll(v,-d,axis=a) for a,d in ((0,1),(0,-1),(1,1),(1,-1))]
 return sum(int(np.count_nonzero(q&r[k]&~o[j])) for j in range(4) for k in range(4) if k!=j and (geo==2 or (geo==0 and k==j^1) or (geo==1 and k!=j^1)))
for geo in range(3):
 rr=list(csv.DictReader((O/f'40570_g{geo}.csv').open(encoding='utf-8-sig')))
 for m in (2,5):
  for s in range(104,112):
   z=[v for v in rr if int(v['mode'])==m and int(v['seed'])==s];assert len(z)==8
   hist={}
   for v in z:
    a,t=int(v['arm']),int(v['t'])//N;n,b,e,act=[int(v[k]) for k in ('occ','bound','energy','active')]
    old=(int(z[0]['occ']),0,2*N) if a==0 else hist[0][:3] if a%10==0 else hist[a//10*10][:3]
    assert n==old[0]+int(v['birth'])-int(v['death']) and b==old[1]+int(v['fold'])-int(v['unfold'])-int(v['bounddeath'])
    assert e+int(v['use'])+int(v['heat'])==int(v['charge0'])+int(v['feed']) and int(v['charge0'])==old[2]
    assert int(v['use'])==sum(int(v[k]) for k in ('opcost','bindcost','birthcost','movecost','releasecost'))
    if a in (10,20):assert int(v['feed'])==0
    if a in (12,22):assert int(v['fold'])==0
    if t==0:continue
    raw=(O/f'native_{geo}_32_{m}_4_0_{s}_{a}_{t*N}.bin').read_bytes();assert len(raw)==19*N
    f,H=np.frombuffer(raw,dtype='u1',offset=N,count=2*N).reshape(2,N);g=np.frombuffer(raw,dtype='<u4',offset=3*N,count=N);A,B,C=np.frombuffer(raw,dtype='<i4',offset=7*N).reshape(3,N)
    ok=g!=0xffffffff;aa=ok&((H==0)|(m==5));assert n==ok.sum() and b==H.sum() and e==f.sum() and act==aa.sum() and f.max()<=4 and not np.any(H[~ok])
    assert min(A.min(),B.min(),C.min())>=0 and n+b+A.sum()+C.sum()==n+b+B.sum()+C.sum()==N
    hist[a]=(n,b,e,act,op(ok,ok,geo),op(ok,aa,geo),int(v['birth']))
   for a,d in ((10,256),(20,512)):
    for q in (1,2):
     pre=hist[0];cut=hist[a];end=hist[a+q];rows.append(dict(geom=geo,mode=m,seed=s,duration=d,arm=q,pre=pre[0],cut=cut[0],bound=cut[1],op=cut[4],activeop=cut[5],end=end[0],birth=end[6],extinct=end[0]==0))
(O/'40570_metrics.json').write_text(json.dumps(rows,indent=2))
for geo in range(3):
 for m in (2,5):
  for d in (256,512):
   print(geo,m,d,[(a,{k:round(st.mean(r[k] for r in rows if (r['geom'],r['mode'],r['duration'],r['arm'])==(geo,m,d,a)),3) for k in ('pre','cut','bound','op','activeop','end','birth','extinct')}) for a in (1,2)])
print('rows',len(rows),'events',432*512*1024+48*3328*1024)

