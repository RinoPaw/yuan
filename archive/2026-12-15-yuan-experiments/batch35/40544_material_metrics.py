import pathlib,json,csv,statistics as st,numpy as np
O=pathlib.Path(__file__).resolve().parent;rows=[]
for L in (16,32):
 r=list(csv.DictReader((O/f'40543_L{L}.csv').open(encoding='utf-8-sig')))
 for m in range(6):
  for decay in (1,4):
   for seed in range(8):
    z=[v for v in r if tuple(int(v[k]) for k in ('mode','decay','seed'))==(m,decay,seed)]
    assert len(z)==7
    for v in z:assert int(v['occupied'])+int(v['free'])==L*L
    def read(a,t):
     b=(O/f'material_{L}_{m}_{decay}_{seed}_{a}_{t*L*L}.bin').read_bytes();assert len(b)==9*L*L
     g=np.frombuffer(b,dtype='<u4',count=L*L,offset=L*L).reshape(L,L)
     f=np.frombuffer(b,dtype='<i4',count=L*L,offset=5*L*L).reshape(L,L)
     assert np.all(f>=0) and int((g!=0xffffffff).sum()+f.sum())==L*L
     return g
    p=read(0,512);A=set(p.flat)-{0xffffffff};row=dict(L=L,mode=m,decay=decay,seed=seed,types=len(A),density=float(np.mean(p!=0xffffffff)),damaged_start=float(np.mean(p[:L//2]!=0xffffffff)))
    for a in (1,2,3):
     q=read(a,640);B=set(q.flat)-{0xffffffff};v=next(v for v in z if int(v['arm'])==a)
     row[f'density_{a}']=float(np.mean(q!=0xffffffff));row[f'types_{a}']=len(B);row[f'old_types_{a}']=len(A&B)
     row[f'damaged_density_{a}']=float(np.mean(q[:L//2]!=0xffffffff))
     row[f'identity_{a}']=float(np.mean(q==sum(i<<(3*i) for i in range(8))))
     row[f'birth_{a}']=int(v['births']);row[f'death_{a}']=int(v['deaths'])
     start=int(np.sum(p!=0xffffffff)) if a==1 else int(np.sum(p[L//2:]!=0xffffffff))
     assert int(np.sum(q!=0xffffffff))==start+int(v['births'])-int(v['deaths'])
    rows.append(row)
(O/'40544_material_metrics.json').write_text(json.dumps(rows,indent=2))
for L in (16,32):
 for decay in (1,4):
  for m in range(6):
   a=[r for r in rows if (r['L'],r['mode'],r['decay'])==(L,m,decay)]
   print(L,decay,m,{k:round(st.mean(r[k] for r in a),4) for k in ('density','types','density_1','density_2','density_3','damaged_density_2','damaged_density_3','types_2','old_types_2')})

