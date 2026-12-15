import pathlib,csv,json,numpy as np,statistics as st
O=pathlib.Path(__file__).resolve().parent;N=1024;rows=[];trials=0
for m in (2,3):
 z=list(csv.reader((O/f'40600_m{m}.csv').open(encoding='utf-8-sig')));h=z[0]
 for v in z[1:]:
  if v[0]=='trial':trials+=1;continue
  d=dict(zip(h,v));s,a,t=[int(d[k]) for k in ('seed','arm','t')]
  name=f'nov_32_16_{s}_{m}_4_{a}_{t}'
  raw=np.fromfile(O/(name+'.bin'),dtype='<i4').reshape(N,11);ok=raw[:,0]>=0;g=raw[ok,0];r=raw[ok,10].astype('uint32');n=np.bincount(g,minlength=16)
  mass=raw[:,2:6].sum(0)+raw[:,6:10].sum(0)+np.bincount(g//4,minlength=4)+np.bincount(g%4,minlength=4)
  assert np.all(raw[:,1:10]>=0) and raw[:,1].max()<=4 and np.array_equal(n,[int(d[f'p{i}']) for i in range(16)]) and np.array_equal(mass,[int(d[f'mass{i}']) for i in range(4)]) and mass.sum()==6*N
  assert np.all(raw[~ok,10]==-1) and np.all(np.sort((r[:,None]>>(3*np.arange(8)))&7,axis=1)==np.arange(8))
  e=int(d['energy']);assert e==raw[:,1].sum()+raw[:,6:10].sum() and e+int(d['heat'])==int(d['e0'])+int(d['feed'])
  edges=np.fromfile(O/(name+'.edges'),dtype='<u8').reshape(2,16,16);assert np.all(edges.sum(axis=(1,2))==int(d['birth']))
  act=[int(d[f'a{i}']) for i in range(4)];birth=[int(d[f'b{i}']) for i in range(16)]
  assert sum(act)==int(d['activation']) and sum(birth)==int(d['birth']) and np.array_equal(edges[0].sum(0),birth)
  if a in (0,1):
   ref=f'dyn_32_16_{s}_{m}_4_{a}_{t}'
   for ext in ('.bin','.edges'):assert (O/(name+ext)).read_bytes()==(O/(ref+ext)).read_bytes()
  if a==0:pre=(n.sum(),e,mass)
  else:assert n.sum()==pre[0]+sum(birth)-int(d['death']) and int(d['e0'])==pre[1] and np.array_equal(mass,pre[2])
  old=sum(birth[i] for i in (3,4,6,9,12,14));new=sum(birth)-old
  if a==2:assert sum(act[2:])==0
  if a==3:assert new==0
  rows.append(dict(mode=m,seed=s,arm=a,occ=int(n.sum()),birth=sum(birth),newbirth=new,oldbirth=old,activation=sum(act),newact=sum(act[2:]),ba=int(d['ba']),bb=int(d['bb']),species=int(np.count_nonzero(n)),ruletypes=len(set(r))))
(O/'40601_metrics.json').write_text(json.dumps(dict(trials=trials,rows=rows),indent=2))
for m in (2,3):
 for a in range(6):
  z=[v for v in rows if (v['mode'],v['arm'])==(m,a)]
  print(m,a,{k:round(st.mean(v[k] for v in z),3) for k in ('occ','birth','newbirth','oldbirth','activation','newact','ba','bb','species','ruletypes')})
 for a,b in ((2,4),(3,5)):
  z=[v for v in rows if v['mode']==m and v['arm']==a];q=[v for v in rows if v['mode']==m and v['arm']==b]
  print('paired',m,a,b,{k:round(st.mean(v[k]-w[k] for v,w in zip(z,q)),3) for k in ('birth','oldbirth','occ','ba','bb')},'block abs residual',st.mean(abs(v['ba']+v['bb']-w['ba']-w['bb']) for v,w in zip(z,q)))
print('trials',trials,'updates',64*640*1536+16*1024*(512+3*256)+trials*1024*256,'states',len(list(O.glob('*.bin'))))

