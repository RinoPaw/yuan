import pathlib,json,csv,statistics as st,numpy as np
O=pathlib.Path(__file__).resolve().parent;rows=[]
for L in (16,32):
 rr=list(csv.DictReader((O/f'40548_L{L}.csv').open(encoding='utf-8-sig')))
 for m in (3,4,5):
  for d in (1,2):
   for h in (50,85):
    for s in range(8):
     z=[r for r in rr if tuple(int(r[k]) for k in ('mode','decay','density','seed'))==(m,d,h,s)]
     assert len(z)==6
     def read(a,t):
      p=O/f'transport_32_{h}_{L}_{m}_{d}_{s}_{a}_{t*L*L}.bin'
      raw=p.read_bytes();N=L*L;assert len(raw)==13*N
      g=np.frombuffer(raw,dtype='<u4',offset=N,count=N).reshape(L,L)
      A=np.frombuffer(raw,dtype='<i4',offset=5*N,count=N);B=np.frombuffer(raw,dtype='<i4',offset=9*N,count=N)
      occ=g!=0xffffffff
      assert np.all(A>=0) and np.all(B>=0) and occ.sum()+A.sum()==occ.sum()+B.sum()==N
      return g,A,B
     p,A,B=read(0,256);row=dict(L=L,mode=m,decay=d,hetero=h==85,seed=s,pre=float(np.mean(p!=0xffffffff)))
     for a in (1,2,3):
      g,A,B=read(a,384);v=next(v for v in z if int(v['arm'])==a);n=int(np.sum(g!=0xffffffff))
      start=int(np.sum(p!=0xffffffff)) if a==1 else int(np.sum(p[L//2:]!=0xffffffff))
      assert n==start+int(v['births'])-int(v['deaths'])
      row[f'occ_{a}']=n/(L*L);row[f'half_{a}']=float(np.mean(g[:L//2]!=0xffffffff));row[f'types_{a}']=len(set(g.flat)-{0xffffffff})
      row[f'overlap_{a}']=float(np.minimum(A,B).sum()/max(1,A.sum()))
     rows.append(row)
(O/'40549_transport_metrics.json').write_text(json.dumps(rows,indent=2))
for L in (16,32):
 for d in (1,2):
  for h in (False,True):
   for m in (3,4,5):
    a=[r for r in rows if (r['L'],r['decay'],r['hetero'],r['mode'])==(L,d,h,m)]
    print(L,d,h,m,*(round(st.mean(r[k] for r in a),4) for k in ('pre','occ_1','half_2','half_3','types_1','overlap_1')))

