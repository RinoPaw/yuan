import pathlib,csv,json,numpy as np,statistics as st
O=pathlib.Path(__file__).resolve().parent;N=1024;rows=[]
for file in ('40595_c8.csv','40595_c12.csv'):
 for d in csv.DictReader((O/file).open(encoding='utf-8-sig')):
  c,s,a,t=[int(d[k]) for k in ('chem','seed','arm','t')]
  name=f'sub_32_{c}_{s}_0_4_{a}_{t}'
  raw=np.fromfile(O/(name+'.bin'),dtype='<i4').reshape(N,10);g=raw[:,0];g=g[g>=0];n=np.bincount(g,minlength=16)
  mass=raw[:,2:6].sum(0)+raw[:,6:].sum(0)+np.bincount(g//4,minlength=4)+np.bincount(g%4,minlength=4)
  assert np.all(raw[:,1:]>=0) and raw[:,1].max()<=4 and np.array_equal(n,[int(d[f'p{i}']) for i in range(16)]) and np.array_equal(mass,[int(d[f'mass{i}']) for i in range(4)]) and mass.sum()==6*N
  e=int(d['energy']);assert e==raw[:,1].sum()+raw[:,6:].sum() and e+int(d['heat'])==int(d['e0'])+int(d['feed'])
  edges=np.fromfile(O/(name+'.edges'),dtype='<u8').reshape(2,16,16);assert np.all(edges.sum(axis=(1,2))==int(d['birth']))
  if a in (0,4):
   ref=f'held_32_{c}_{s}_0_4_{a}_{t}'
   for ext in ('.bin','.edges'):assert (O/(name+ext)).read_bytes()==(O/(ref+ext)).read_bytes()
   if a==4:prev=(n.sum(),e,mass)
   continue
  assert n.sum()==prev[0]+int(d['birth'])-int(d['death']) and int(d['e0'])==prev[1] and np.array_equal(mass,prev[2])
  ids=[i for i in range(16) if int(d['mask'])>>i&1];assert len(ids)==4
  rows.append(dict(chem=c,seed=s,arm=a,n=int(n.sum()),ng=int(n[ids].sum()),birth=int(d['birth']),bg=int(edges[0,:,ids].sum()),inside=int(edges[1][np.ix_(ids,ids)].sum()),blocked=int(d['blocked']),rescue=int(d['rescue']),wrong=int(d['wrong'])))
assert len(rows)==128
(O/'40596_metrics.json').write_text(json.dumps(rows,indent=2))
for a in range(11,15):
 z=[v for v in rows if v['arm']==a];print(a,{k:round(st.mean(v[k] for v in z),3) for k in ('n','ng','birth','bg','inside','blocked','rescue','wrong')})
for x,y,key in ((12,13,'bg'),(12,14,'bg'),(11,14,'bg'),(12,13,'inside')):
 d=[next(v[key] for v in rows if (v['chem'],v['seed'],v['arm'])==(c,s,x))-next(v[key] for v in rows if (v['chem'],v['seed'],v['arm'])==(c,s,y)) for c in range(8,16) for s in range(156,160)]
 print('paired',x,y,key,st.mean(d),sum(v<0 for v in d),sum(v>0 for v in d),'chem means',[round(st.mean(d[i:i+4]),2) for i in range(0,32,4)])
print('updates',195297280+32*2816*1024,'states',len(list(O.glob('*.bin'))))

