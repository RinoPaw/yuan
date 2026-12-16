import pathlib,csv,json,numpy as np,statistics as st
O=pathlib.Path(__file__).resolve().parent;N=1024;rows=[];trials=0
for file in ('40593_c8.csv','40593_c12.csv'):
 z=list(csv.reader((O/file).open(encoding='utf-8-sig')));h=z[0];hist={};a=b=group=None;best=None
 for v in z[1:]:
  if v[0]=='selected':
   c,s,a,b,group=map(int,v[1:]);assert group.bit_count()==4 and group>>a&1 and group>>b&1
   continue
  if v[0]=='trial':trials+=1;continue
  if v[0]=='best':best=list(map(int,v[1:]));continue
  d=dict(zip(h,v));c,s,arm,t=map(int,[d[k] for k in ('chem','seed','arm','t')])
  if t==0:hist={}
  name=f'held_32_{c}_{s}_0_4_{arm}_{t}'
  raw=np.fromfile(O/(name+'.bin'),dtype='<i4').reshape(N,10);g=raw[:,0];g=g[g>=0];n=np.bincount(g,minlength=16)
  mass=raw[:,2:6].sum(0)+raw[:,6:].sum(0)+np.bincount(g//4,minlength=4)+np.bincount(g%4,minlength=4)
  assert np.all(raw[:,1:]>=0) and raw[:,1].max()<=4 and np.array_equal(n,[int(d[f'p{i}']) for i in range(16)]) and np.array_equal(mass,[int(d[f'mass{i}']) for i in range(4)]) and mass.sum()==6*N
  e=int(d['energy']);assert e==raw[:,1].sum()+raw[:,6:].sum() and e+int(d['heat'])==int(d['e0'])+int(d['feed'])
  edges=np.fromfile(O/(name+'.edges'),dtype='<u8').reshape(2,16,16);assert np.all(edges.sum(axis=(1,2))==int(d['birth']))
  if t:
   prev=hist[0] if arm<=7 else hist[1] if arm==11 else hist[4]
   assert n.sum()==prev[0]+int(d['birth'])-int(d['death']) and int(d['e0'])==(2*N if arm==0 else prev[1]) and np.array_equal(mass,prev[2])
  hist[arm]=(n.sum(),e,mass)
  if arm==0:continue
  ids=[i for i in range(16) if group>>i&1];outside=[i for i in range(16) if not group>>i&1]
  block=int(d['blocked'])
  if arm in (5,6,7):assert best[:3]==[c,s,arm-5] and abs(block-best[3])==best[4]
  rows.append(dict(chem=c,seed=s,arm=arm,a=a,b=b,group=group,n=int(n.sum()),ng=int(n[ids].sum()),na=int(n[a]),nb=int(n[b]),birth=int(d['birth']),bg=int(edges[0,:,ids].sum()),ba=int(edges[0,:,a].sum()),bb=int(edges[0,:,b].sum()),bo=int(edges[0,:,outside].sum()),inside=int(edges[1][np.ix_(ids,ids)].sum()),blocked=block,act=int(d['activation']),rescue=int(d['rescue']),wrong=int(d['wrong'])))
assert len(rows)==32*11
(O/'40594_metrics.json').write_text(json.dumps(dict(trials=trials,rows=rows),indent=2))
for arm in range(1,12):
 z=[v for v in rows if v['arm']==arm];print(arm,{k:round(st.mean(v[k] for v in z),3) for k in ('n','ng','birth','bg','ba','bb','bo','inside','blocked','act','rescue','wrong')})
for x,y,key in ((2,5,'bb'),(3,6,'ba'),(4,7,'bg'),(4,7,'birth'),(8,9,'bg'),(8,10,'bg'),(8,11,'bg')):
 d=[next(v[key] for v in rows if (v['chem'],v['seed'],v['arm'])==(c,s,x))-next(v[key] for v in rows if (v['chem'],v['seed'],v['arm'])==(c,s,y)) for c in range(8,16) for s in range(156,160)]
 print('paired',x,y,key,st.mean(d),sum(v<0 for v in d),sum(v>0 for v in d),'chem means',[round(st.mean(d[i:i+4]),2) for i in range(0,32,4)])
print('trials',trials,'updates',32*1024*(512+8*256)+trials*1024*256)

