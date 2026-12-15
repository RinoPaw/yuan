import pathlib,csv,json,statistics as st,numpy as np
O=pathlib.Path(__file__).resolve().parent;N=1024;rows=[]
def opportunities(mask,geo):
 q=mask.reshape(32,32);r=[np.roll(q,-d,axis=a) for a,d in ((0,1),(0,-1),(1,1),(1,-1))]
 return sum(int(np.count_nonzero(q&r[k]&~r[j])) for j in range(4) for k in range(4) if k!=j and (geo==2 or (geo==0 and k==j^1) or (geo==1 and k!=j^1)))
for geo in range(3):
 rr=list(csv.DictReader((O/f'40568_g{geo}.csv').open(encoding='utf-8-sig')))
 for m in (0,2):
  for n in (8,32,128):
   for sh in (0,1,2):
    for s in range(96,104):
     z=[v for v in rr if tuple(int(v[k]) for k in ('mode','number','shape','seed'))==(m,n,sh,s)];assert len(z)==4
     hist=[]
     for v in z:
      a,t=int(v['arm']),int(v['t'])//N;occ,e,b=[int(v[k]) for k in ('occ','energy','bound')]
      assert occ==n+int(v['birth'])-int(v['death']) and b==(n if m==2 else 0)+int(v['fold'])-int(v['unfold'])-int(v['bounddeath'])
      assert e+int(v['use'])+int(v['heat'])==int(v['charge0'])+int(v['feed']) and int(v['charge0'])==2*N
      assert int(v['use'])==sum(int(v[k]) for k in ('opcost','bindcost','birthcost','movecost','releasecost')) and int(v['fold'])==0
      raw=(O/f'seeded_{n}_{sh}_{geo}_4_32_{m}_4_0_{s}_{a}_{t*N}.bin').read_bytes();assert len(raw)==19*N
      f,H=np.frombuffer(raw,dtype='u1',offset=N,count=2*N).reshape(2,N);g=np.frombuffer(raw,dtype='<u4',offset=3*N,count=N);A,B,C=np.frombuffer(raw,dtype='<i4',offset=7*N).reshape(3,N)
      ok=g!=0xffffffff;aa=ok&(H==0)
      assert occ==ok.sum() and b==H.sum() and e==f.sum() and f.max()<=4 and not np.any(H[~ok])
      assert min(A.min(),B.min(),C.min())>=0 and occ+b+A.sum()+C.sum()==occ+b+B.sum()+C.sum()==N
      hist.append(dict(t=t,n=occ,bound=b,opp=opportunities(ok,geo),activeopp=opportunities(aa,geo),birth=int(v['birth'])))
     rows.append(dict(geom=geo,mode=m,initial=n,shape=sh,seed=s,states=hist,end=hist[-1]['n'],extinct=hist[-1]['n']==0,opp=hist[0]['opp']))
(O/'40569_seed_metrics.json').write_text(json.dumps(rows,indent=2))
for geo in range(3):
 for m in (0,2):
  for n in (8,32,128):
   print(geo,m,n,[(sh,round(st.mean(r['opp'] for r in rows if (r['geom'],r['mode'],r['initial'],r['shape'])==(geo,m,n,sh)),2),round(st.mean(r['end'] for r in rows if (r['geom'],r['mode'],r['initial'],r['shape'])==(geo,m,n,sh)),2),sum(r['extinct'] for r in rows if (r['geom'],r['mode'],r['initial'],r['shape'])==(geo,m,n,sh))) for sh in (0,1,2)])

