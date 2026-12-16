import pathlib,csv,json,statistics as st,numpy as np
O=pathlib.Path(__file__).resolve().parent
rows=[]
for L in (16,32):
 r=list(csv.DictReader((O/f'40535_L{L}.csv').open(encoding='utf-8-sig')))
 for m in range(4):
  for s in range(16):
   for a in range(5):
    z=sorted([v for v in r if tuple(int(v[k]) for k in ('mode','seed','arm'))==(m,s,a)],key=lambda v:int(v['zone']))
    e=np.array([int(v['exposure']) for v in z]);c=np.array([int(v['choices']) for v in z]);assert e.sum()==4*c.sum()
    rate=4*c/e
    rows.append(dict(L=L,mode=m,seed=s,arm=a,relative_choice=rate.tolist(),contrast=float(rate[:3].mean()-rate[3]),visits=sum(int(v['novel']) for v in z)/int(z[0]['moves'])/2,cross=sum(int(v['cross']) for v in z)/int(z[0]['moves'])))
   # verify token permutations are intact across all forks.
   for a in (2,3,4):
    p=O/f'move_{L}_{m}_{s}_{a}.bin';b=p.read_bytes();assert len(b)==5*L*L
    ids=np.frombuffer(b,dtype='<i4',offset=L*L);assert np.array_equal(np.sort(ids),np.arange(L*L))
(O/'40538_exploration.json').write_text(json.dumps(rows,indent=2))
for L in (16,32):
 for m in range(4):
  a=[r for r in rows if r['L']==L and r['mode']==m]
  print(L,m,{k:dict(relative=np.round(np.mean([r['relative_choice'] for r in a if r['arm']==k],axis=0),4).tolist(),visit=round(st.mean(r['visits'] for r in a if r['arm']==k),4),cross=round(st.mean(r['cross'] for r in a if r['arm']==k),4)) for k in (0,1,2,3,4)})

