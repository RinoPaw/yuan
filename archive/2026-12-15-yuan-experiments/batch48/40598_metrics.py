import pathlib,csv,json,numpy as np,statistics as st,collections
O=pathlib.Path(__file__).resolve().parent;rows=[]
def base(j):
 v=[i^1 if j==0 else i^(2 if i&1 else 0) if j==1 else i^(4 if i&3==3 else 0) if j==2 else (i&4)|((i&1)<<1)|((i&2)>>1) if j==3 else (i&1)|((i&2)<<1)|((i&4)>>1) for i in range(8)]
 return sum(x<<(3*i) for i,x in enumerate(v))
def sig(g):return ((g&3),((g>>3)&3)*4+((g>>6)&3),((g>>9)&3)*4+((g>>12)&3))
bases=set(map(base,range(5)));bs=set(map(sig,bases))
for L in (16,32):
 N=L*L
 for m in range(4):
  rr=list(csv.DictReader((O/f'40597_L{L}_m{m}.csv').open(encoding='utf-8-sig')))
  for seed in range(160,168):
   z=[v for v in rr if int(v['seed'])==seed];assert len(z)==6
   initial=None;pre=None
   for d in z:
    a,t=int(d['arm']),int(d['t']);name=f'dyn_{L}_16_{seed}_{m}_4_{a}_{t}'
    raw=np.fromfile(O/(name+'.bin'),dtype='<i4').reshape(N,11);ok=raw[:,0]>=0;g=raw[ok,0];r=raw[ok,10].astype('uint32')
    n=np.bincount(g,minlength=16);mass=raw[:,2:6].sum(0)+raw[:,6:10].sum(0)+np.bincount(g//4,minlength=4)+np.bincount(g%4,minlength=4)
    assert np.all(raw[:,1:10]>=0) and raw[:,1].max()<=4 and np.array_equal(n,[int(d[f'p{i}']) for i in range(16)]) and np.array_equal(mass,[int(d[f'mass{i}']) for i in range(4)]) and mass.sum()==6*N
    assert np.all(raw[~ok,10]==-1) and np.all(np.sort((r[:,None]>>(3*np.arange(8)))&7,axis=1)==np.arange(8))
    e=int(d['energy']);assert e==raw[:,1].sum()+raw[:,6:10].sum() and e+int(d['heat'])==int(d['e0'])+int(d['feed'])
    edges=np.fromfile(O/(name+'.edges'),dtype='<u8').reshape(2,16,16);assert np.all(edges.sum(axis=(1,2))==int(d['birth']))
    if t:
     old=initial if a==0 else pre;assert n.sum()==old[0]+int(d['birth'])-int(d['death']) and int(d['e0'])==old[1] and np.array_equal(mass,old[2])
    if not t:initial=(n.sum(),e,mass)
    elif a==0:pre=(n.sum(),e,mass)
    ss=list(map(sig,map(int,r)));ns=[q for q in ss if q not in bs]
    rows.append(dict(L=L,mode=m,seed=seed,arm=a,t=t//N,occ=float(n.sum()/N),species=int(np.count_nonzero(n)),rules=len(set(r)),phenotypes=len(set(ss)),novelphen=len(set(ns)),novelfrac=len(ns)/max(1,len(ss)),actchannels=len(set(q[0] for q in ss)),assemblychannels=len(set(k for q in ss for k in q[1:])),birth=int(d['birth']),activation=int(d['activation']),novelbirth=int(d['novel']),novelactor=int(d['novelbirth'])))
(O/'40598_metrics.json').write_text(json.dumps(rows,indent=2))
print('primitive signatures',sorted(bs))
for L in (16,32):
 for m in range(4):
  for a in (0,1,2,3,4):
   z=[r for r in rows if (r['L'],r['mode'],r['arm'])==(L,m,a) and r['t']>0]
   print(L,m,a,*[round(st.mean(v[k] for v in z),4) for k in ('occ','species','rules','phenotypes','novelphen','novelfrac','actchannels','assemblychannels','birth','novelactor')])

