import pathlib,csv,json,statistics as st,numpy as np
O=pathlib.Path(__file__).resolve().parent;rows=[];N=1024
for m in range(6):
 rr=list(csv.DictReader((O/f'40564_L32_m{m}.csv').open(encoding='utf-8-sig')))
 for h in (0,1):
  for s in range(72,80):
   z=[v for v in rr if (int(v['layout']),int(v['seed']))==(h,s)];assert len(z)==14
   hist={}
   for v in z:
    a,t=int(v['arm']),int(v['t'])//N
    n,e,hb,act=[int(v[k]) for k in ('occ','energy','bound','active')]
    assert e+int(v['use'])+int(v['heat'])==int(v['charge0'])+int(v['feed'])
    assert int(v['use'])==sum(int(v[k]) for k in ('opcost','bindcost','birthcost','movecost','releasecost'))
    assert int(v['releasecost'])==int(v['unfold'])
    assert act==n-(hb if m!=5 else 0)
    if a==0:old=(int(z[0]['occ']),0,2*N)
    elif a==1 or a%2==0:old=hist[0,512][:3]
    else:old=hist[a-1,t-512][:3]
    assert n==old[0]+int(v['birth'])-int(v['death'])
    assert hb==old[1]+int(v['fold'])-int(v['unfold'])-int(v['bounddeath'])
    assert int(v['charge0'])==old[2]
    if a>=10 and a%2==0:assert int(v['feed'])==0
    if t==0:continue
    b=(O/f'store_32_{m}_4_{h}_{s}_{a}_{t*N}.bin').read_bytes();assert len(b)==19*N
    f,H=np.frombuffer(b,dtype='u1',count=2*N,offset=N).reshape(2,N);g=np.frombuffer(b,dtype='<u4',count=N,offset=3*N);A,B,C=np.frombuffer(b,dtype='<i4',offset=7*N).reshape(3,N)
    ok=g!=0xffffffff;aa=ok&((H==0)|(m==5));assert n==ok.sum() and e==f.sum() and hb==H.sum() and act==aa.sum() and f.max()<=4 and H.max()<=1 and not np.any(H[~ok])
    assert min(A.min(),B.min(),C.min())>=0 and n+hb+A.sum()+C.sum()==n+hb+B.sum()+C.sum()==N
    gs=g[aa];pr=sum(int(np.count_nonzero(((gs>>(3*i))^(gs>>(3*(i^4))))&2)) for i in range(8));assert pr==int(v['transprop'])
    hist[a,t]=(n,hb,e,act,g.copy(),H.copy(),int(v['birth']),int(v['unfold']))
   pre=hist[0,512]
   for a,d in zip((10,12,14),(64,256,512)):
    cut=hist[a,512+d];end=hist[a+1,1024+d];base=hist[1,1024+d]
    T=set(pre[4])-{0xffffffff};U=set(end[4])-{0xffffffff}
    rows.append(dict(mode=m,layout=h,seed=s,duration=d,pre=pre[0]/N,prebound=pre[1]/N,cut=cut[0]/N,cutbound=cut[1]/N,cutactive=cut[3]/N,end=end[0]/N,endactive=end[3]/N,base=base[0]/N,endcharge=end[2]/(4*N),unfold=end[7],birth=end[6],retained=len(T&U)/max(1,len(T)),extinct=end[0]==0))
(O/'40565_metrics.json').write_text(json.dumps(rows,indent=2))
for h in (0,1):
 for m in range(6):
  for d in (64,256,512):
   a=[r for r in rows if (r['layout'],r['mode'],r['duration'])==(h,m,d)]
   print(h,m,d,{k:round(st.mean(r[k] for r in a),5) for k in ('pre','prebound','cut','cutbound','end','endactive','base','extinct','unfold','birth','retained')})

