import pathlib,csv,json,statistics as st,numpy as np
O=pathlib.Path(__file__).resolve().parent;rows=[]
for L in (16,32):
 N=L*L;rr=list(csv.DictReader((O/f'40560_L{L}.csv').open(encoding='utf-8-sig')))
 for m in range(4):
  for rt in (1,4):
   for h in (0,1):
    for s in range(48,56):
     z=[v for v in rr if tuple(int(v[k]) for k in ('mode','rate','layout','seed'))==(m,rt,h,s)];assert len(z)==8
     for v in z:
      a,t=int(v['arm']),int(v['t'])//N
      n,e,feed,use,heat,e0=[int(v[k]) for k in ('occ','energy','feed','use','heat','charge0')]
      assert e+use+heat==e0+feed
      assert use==sum(int(v[k]) for k in ('opcost','bindcost','birthcost','movecost'))
      assert int(v['birthcost'])==2*int(v['birth']) and int(v['bindcost'])==int(v['bind']) and int(v['movecost'])==int(v['move'])
      if a==0:start=int(z[0]['occ']);assert e0==2*N
      elif a==5:start=prior[4][0];assert e0==prior[4][1]
      else:start=prior[0][0];assert e0==prior[0][1]
      assert n==start+int(v['birth'])-int(v['death'])
      if t<512:continue
      if a==0:prior={}
      prior[a]=(n,e)
      p=O/f'energy_{L}_{m}_{rt}_{h}_{s}_{a}_{t*N}.bin';b=p.read_bytes();assert len(b)==18*N
      f=np.frombuffer(b,dtype=np.uint8,count=N,offset=N).reshape(L,L);g=np.frombuffer(b,dtype='<u4',count=N,offset=2*N).reshape(L,L);A,B,C=np.frombuffer(b,dtype='<i4',offset=6*N).reshape(3,L,L)
      ok=g!=0xffffffff
      assert n==ok.sum() and e==f.sum() and f.max()<=4 and min(A.min(),B.min(),C.min())>=0 and n+A.sum()+C.sum()==n+B.sum()+C.sum()==N
      gs=g[ok];pr=sum(int(np.count_nonzero(((gs>>(3*u))^(gs>>(3*(u^4))))&2)) for u in range(8));assert pr==int(v['transprop'])
      assert a!=4 or feed==0
      rows.append(dict(L=L,mode=m,rate=rt,layout=h,seed=s,arm=a,occ=n/N,energy=e/(4*N),feed=feed/N,use=use/N,heat=heat/N,near=float(ok[:L//4].mean()),far=float(ok[L//4:].mean()),near_e=float(f[:L//4].mean()/4),far_e=float(f[L//4:].mean()/4),extra=int(v['extra'])/N,prop=pr/max(1,8*n),birth=int(v['birth'])/N,types=int(v['types']),zero=n==0))
(O/'40561_metrics.json').write_text(json.dumps(rows,indent=2))
for rt in (1,4):
 for h in (0,1):
  for m in range(4):
   z=[r for r in rows if (r['L'],r['rate'],r['layout'],r['mode'])==(32,rt,h,m)]
   print(rt,h,m,{a:[round(st.mean(r[k] for r in z if r['arm']==a),4) for k in ('occ','energy','near','far','feed','use','extra','zero')] for a in (0,1,3,4,5)})
print('rows',len(rows))

