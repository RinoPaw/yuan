import pathlib,csv,json,numpy as np,statistics as st
O=pathlib.Path(__file__).resolve().parent;N=1024;rows=[]
selection=json.loads((O/'40590_select.json').read_text())
for f in ('40591_c0.csv','40591_c4.csv'):
 z=list(csv.reader((O/f).open(encoding='utf-8-sig')));h=z[0];assert (len(z)-1)%9==0
 for k in range(1,len(z),9):
  pre=dict(zip(h,z[k]));s=z[k+1];assert s[0]=='selected'
  c,seed,a,b,pa,pb,pab=map(int,s[1:]);assert (int(pre['chem']),int(pre['seed']))==(c,seed)
  sel=next(v for v in selection if v['chem']==c and v['seed']==seed)
  assert set((a,b))==set((sel['i'],sel['j']))
  name=f'cut_32_{c}_{seed}_0_4_0_524288'
  ref=f'world_32_{c}_{seed}_0_4_0_524288'
  for ext in ('.bin','.edges'):assert (O/(name+ext)).read_bytes()==(O/(ref+ext)).read_bytes()
  for arm in range(1,8):
   v=dict(zip(h,z[k+1+arm]));assert int(v['arm'])==arm
   n=np.array([int(v[f'p{i}']) for i in range(16)]);old=sum(int(pre[f'p{i}']) for i in range(16))
   assert n.sum()==old+int(v['birth'])-int(v['death'])
   assert int(v['e0'])==int(pre['energy']) and int(v['energy'])+int(v['heat'])==int(v['e0'])+int(v['feed'])
   name=f'cut_32_{c}_{seed}_0_4_{arm}_786432'
   raw=np.fromfile(O/(name+'.bin'),dtype='<i4').reshape(N,10);g=raw[:,0];g=g[g>=0]
   mass=raw[:,2:6].sum(0)+raw[:,6:].sum(0)+np.bincount(g//4,minlength=4)+np.bincount(g%4,minlength=4)
   assert np.all(raw[:,1:]>=0) and raw[:,1].max()<=4 and np.array_equal(n,np.bincount(g,minlength=16)) and np.array_equal(mass,[int(v[f'mass{i}']) for i in range(4)])
   assert np.array_equal(mass,[int(pre[f'mass{i}']) for i in range(4)]) and int(v['energy'])==raw[:,1].sum()+raw[:,6:].sum()
   e=np.fromfile(O/(name+'.edges'),dtype='<u8').reshape(2,16,16);assert np.all(e.sum(axis=(1,2))==int(v['birth']))
   if arm in (2,4):assert e[1,a].sum()<=int(pre['activation'])
   rows.append(dict(chem=c,seed=seed,a=a,b=b,arm=arm,n=int(n.sum()),na=int(n[a]),nb=int(n[b]),birth=int(v['birth']),ba=int(e[0,:,a].sum()),bb=int(e[0,:,b].sum()),activation=int(v['activation']),blocked=int(v['blocked']),ab=int(e[1,a,b]),ba_edge=int(e[1,b,a])))
(O/'40591_metrics.json').write_text(json.dumps(rows,indent=2))
for arm in range(1,8):
 z=[r for r in rows if r['arm']==arm];print(arm,{k:round(st.mean(r[k] for r in z),3) for k in ('n','na','nb','birth','ba','bb','activation','blocked','ab','ba_edge')})
for x,y,k in ((2,5,'bb'),(3,6,'ba'),(4,7,'birth'),(4,7,'n')):
 d=[next(v[k] for v in rows if v['chem']==c and v['seed']==s and v['arm']==x)-next(v[k] for v in rows if v['chem']==c and v['seed']==s and v['arm']==y) for c in range(8) for s in range(152,156)]
 print('paired',x,y,k,round(st.mean(d),3),sum(v<0 for v in d),sum(v>0 for v in d))
print('updates',192*1280*1024+32*1024*2304,'files',len(list(O.glob('*.bin'))))

