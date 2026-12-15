import pathlib,csv,json,statistics as st,numpy as np
O=pathlib.Path(__file__).resolve().parent;rows=[]
for L in (16,32):
 rr=list(csv.DictReader((O/f'40545_L{L}.csv').open(encoding='utf-8-sig')))
 for m in (3,4,5):
  for d in (1,2,4):
   for b in (8,16,32):
    for dens in (50,85):
     for seed in range(4):
      z=[r for r in rr if tuple(int(r[k]) for k in ('mode','decay','birthrate','density','seed'))==(m,d,b,dens,seed)]
      assert len(z)==6
      for r in z:assert int(r['occupied'])+int(r['free'])==L*L
      def read(a,t):
       p=O/f'phase_{b}_{dens}_{L}_{m}_{d}_{seed}_{a}_{t*L*L}.bin'
       raw=p.read_bytes();g=np.frombuffer(raw,dtype='<u4',offset=L*L,count=L*L).reshape(L,L);f=np.frombuffer(raw,dtype='<i4',offset=5*L*L).reshape(L,L)
       assert np.all(f>=0) and int((g!=0xffffffff).sum()+f.sum())==L*L
       return g
      pre=read(0,256);A=set(pre.flat)-{0xffffffff};row=dict(L=L,mode=m,decay=d,birthrate=b,initial_density=dens,seed=seed,pre=float(np.mean(pre!=0xffffffff)),pre_types=len(A))
      for a in (1,2,3):
       g=read(a,384);B=set(g.flat)-{0xffffffff};v=next(v for v in z if int(v['arm'])==a)
       start=int(np.sum(pre!=0xffffffff)) if a==1 else int(np.sum(pre[L//2:]!=0xffffffff))
       assert int(np.sum(g!=0xffffffff))==start+int(v['births'])-int(v['deaths'])
       row[f'density_{a}']=float(np.mean(g!=0xffffffff));row[f'half_{a}']=float(np.mean(g[:L//2]!=0xffffffff));row[f'types_{a}']=len(B);row[f'retained_{a}']=len(A&B)
      rows.append(row)
(O/'40545_phase_metrics.json').write_text(json.dumps(rows,indent=2))
for L in (16,32):
 for m in (3,4,5):
  for d in (1,2,4):
   for b in (8,16,32):
    a=[r for r in rows if (r['L'],r['mode'],r['decay'],r['birthrate'])==(L,m,d,b)]
    print(L,m,d,b,'pre/intact/damaged/half/uncoupled half',*[round(st.mean(r[k] for r in a),4) for k in ('pre','density_1','density_2','half_2','half_3')], 'types',round(st.mean(r['types_2'] for r in a),1))

