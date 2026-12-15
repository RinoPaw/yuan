import pathlib,csv,json,statistics as st,numpy as np
O=pathlib.Path(__file__).resolve().parent;rows=[]
for m in (3,4,5):
 r=list(csv.DictReader((O/f'40546_m{m}.csv').open(encoding='utf-8-sig')))
 for dens in (50,85):
  for seed in range(8,16):
   z=[v for v in r if int(v['density'])==dens and int(v['seed'])==seed];assert len(z)==9
   def read(a,t):
    b=(O/f'long_32_{dens}_32_{m}_1_{seed}_{a}_{t*1024}.bin').read_bytes()
    assert len(b)==9*1024
    g=np.frombuffer(b,dtype='<u4',offset=1024,count=1024).reshape(32,32)
    f=np.frombuffer(b,dtype='<i4',offset=5120).reshape(32,32)
    assert np.all(f>=0) and int((g!=0xffffffff).sum()+f.sum())==1024
    return g
   p=read(0,512);A=set(p.flat)-{0xffffffff};rem=int(np.sum(p[:16]!=0xffffffff));row=dict(mode=m,seed=seed,initial_density=dens,pre=float(np.mean(p!=0xffffffff)),pre_types=len(A),removed=rem)
   for a in (1,2,3,4):
    for t in (640,1024):
     g=read(a,t);B=set(g.flat)-{0xffffffff};v=next(v for v in z if int(v['arm'])==a and int(v['t'])==t*1024)
     start=int(np.sum(p!=0xffffffff))-(rem if a!=1 else 0)
     assert int(np.sum(g!=0xffffffff))==start+int(v['births'])-int(v['deaths'])
     row[f'density_{a}_{t}']=float(np.mean(g!=0xffffffff));row[f'half_{a}_{t}']=float(np.mean(g[:16]!=0xffffffff));row[f'types_{a}_{t}']=len(B);row[f'retained_{a}_{t}']=len(A&B)
   rows.append(row)
(O/'40546_long_metrics.json').write_text(json.dumps(rows,indent=2))
for m in (3,4,5):
 a=[r for r in rows if r['mode']==m]
 print(m,'pre',round(st.mean(r['pre'] for r in a),4),'pre_types',round(st.mean(r['pre_types'] for r in a),2))
 for arm in (1,2,3,4):
  for t in (640,1024):
   print(arm,t,{k:round(st.mean(r[f'{k}_{arm}_{t}'] for r in a),4) for k in ('density','half','types','retained')})
print('events',192*640*(256+4*128)+192*640*(512+3*128)+432*640*(256+3*128)+48*1024*(512+4*512))

