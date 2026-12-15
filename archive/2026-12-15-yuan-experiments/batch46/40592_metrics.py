import pathlib,csv,json,numpy as np,statistics as st
O=pathlib.Path(__file__).resolve().parent;N=1024
r=json.loads((O/'40591_metrics.json').read_text());rows=[];trials=0
for file in ('40592_c0.csv','40592_c4.csv'):
 z=list(csv.reader((O/file).open(encoding='utf-8-sig')));h=z[0];pre=None;best=None
 for v in z[1:]:
  if v[0]=='trial':trials+=1;continue
  if v[0]=='best':best=list(map(int,v[1:]));continue
  d=dict(zip(h,v));c,s,a=[int(d[k]) for k in ('chem','seed','arm')]
  name=f'cal_32_{c}_{s}_0_4_{a}_{d["t"]}'
  if a==0:
   pre=d;assert (O/(name+'.bin')).read_bytes()==(O/f'world_32_{c}_{s}_0_4_0_524288.bin').read_bytes()
   assert (O/(name+'.edges')).read_bytes()==(O/f'world_32_{c}_{s}_0_4_0_524288.edges').read_bytes();continue
  target=next(v for v in r if (v['chem'],v['seed'],v['arm'])==(c,s,a-3))
  assert best[:3]==[c,s,a-5] and best[4]==target['blocked'] and abs(int(d['blocked'])-best[4])==best[5]
  raw=np.fromfile(O/(name+'.bin'),dtype='<i4').reshape(N,10);g=raw[:,0];g=g[g>=0];n=np.bincount(g,minlength=16)
  mass=raw[:,2:6].sum(0)+raw[:,6:].sum(0)+np.bincount(g//4,minlength=4)+np.bincount(g%4,minlength=4)
  assert np.all(raw[:,1:]>=0) and raw[:,1].max()<=4 and np.array_equal(n,[int(d[f'p{i}']) for i in range(16)]) and np.array_equal(mass,[int(pre[f'mass{i}']) for i in range(4)])
  assert n.sum()==sum(int(pre[f'p{i}']) for i in range(16))+int(d['birth'])-int(d['death'])
  assert int(d['energy'])==raw[:,1].sum()+raw[:,6:].sum() and int(d['energy'])+int(d['heat'])==int(d['e0'])+int(d['feed']) and int(d['e0'])==int(pre['energy'])
  e=np.fromfile(O/(name+'.edges'),dtype='<u8').reshape(2,16,16);assert np.all(e.sum(axis=(1,2))==int(d['birth']))
  i,j=target['a'],target['b']
  rows.append(dict(chem=c,seed=s,arm=a,blocked=int(d['blocked']),err=best[5],target=best[4],n=int(n.sum()),birth=int(d['birth']),ba=int(e[0,:,i].sum()),bb=int(e[0,:,j].sum()),ab=int(e[1,i,j]),ba_edge=int(e[1,j,i])))
(O/'40592_metrics.json').write_text(json.dumps(dict(trials=trials,rows=rows),indent=2))
for a,k in ((5,'bb'),(6,'ba'),(7,'birth')):
 z=[v for v in rows if v['arm']==a];print(a,{k:round(st.mean(v[k] for v in z),3) for k in ('blocked','target','err','n','birth','ba','bb','ab','ba_edge')})
 d=[next(q[k] for q in r if (q['chem'],q['seed'],q['arm'])==(v['chem'],v['seed'],a-3))-v[k] for v in z]
 print('paired',k,st.mean(d),sum(v<0 for v in d),sum(v>0 for v in d))
print('trials',trials,'additional events',32*1024*512+trials*1024*256,'all states',len(list(O.glob('*.bin'))))

