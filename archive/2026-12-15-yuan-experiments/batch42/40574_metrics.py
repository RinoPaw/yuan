import pathlib,json,csv,statistics as st,numpy as np
O=pathlib.Path(__file__).resolve().parent;rows=[]
for L in (16,32):
 N=L*L
 for o in range(2,7):
  rr=list(csv.DictReader((O/f'40574_L{L}_g{o}.csv').open(encoding='utf-8-sig')))
  for s in range(112,120):
   z=[v for v in rr if int(v['seed'])==s];assert len(z)==(3 if o==2 else 5 if o in (3,5) else 4)
   pre=None
   for v in z:
    a,t,g=int(v['arm']),int(v['t'])//N,int(v['geom']);n,b,e,act=[int(v[k]) for k in ('occ','bound','energy','active')]
    raw=(O/f'evolved_{o}_{g}_{L}_5_4_0_{s}_{a}_{t*N}.bin').read_bytes();assert len(raw)==19*N
    f,H=np.frombuffer(raw,dtype='u1',offset=N,count=2*N).reshape(2,N);gate=np.frombuffer(raw,dtype='<u4',offset=3*N,count=N);A,D,C=np.frombuffer(raw,dtype='<i4',offset=7*N).reshape(3,N)
    ok=gate!=0xffffffff;assert n==ok.sum()==act and b==H.sum() and e==f.sum() and f.max()<=4 and not np.any(H[~ok])
    assert min(A.min(),D.min(),C.min())>=0 and n+b+A.sum()+C.sum()==n+b+D.sum()+C.sum()==N
    assert e+int(v['use'])+int(v['heat'])==int(v['charge0'])+int(v['feed'])
    assert int(v['use'])==sum(int(v[k]) for k in ('opcost','bindcost','birthcost','movecost','releasecost'))
    if a!=0:assert n==pre[0]+int(v['birth'])-int(v['death']) and b==pre[1]+int(v['fold'])-int(v['unfold'])-int(v['bounddeath']) and int(v['charge0'])==pre[2]
    if a in (0,20):pre=(n,b,e)
    if a==20:assert int(v['feed'])==0
    f0,av,ch=[int(v[k]) for k in ('feasible','available','chosen')];ca=[int(v[f'c{i}']) for i in range(4)]
    assert sum(ca)==f0==sum(int(v[f'd{i}']) for i in range(3)) and sum(ca[1:])==av and sum(int(v[f'h{i}']) for i in range(3))==ch==int(v['birth'])
    rows.append(dict(L=L,origin=o,geom=g,seed=s,arm=a,occ=n,available=av,birth=ch,expected=sum(i*c for i,c in enumerate(ca))/3,extinct=n==0))
(O/'40574_metrics.json').write_text(json.dumps(rows,indent=2))
for L in (16,32):
 for o in range(2,7):
  for a in (0,20,21):
   for g in sorted(set(r['geom'] for r in rows if (r['L'],r['origin'],r['arm'])==(L,o,a))):
    z=[r for r in rows if (r['L'],r['origin'],r['arm'],r['geom'])==(L,o,a,g)];av=sum(r['available'] for r in z);b=sum(r['birth'] for r in z);ex=sum(r['expected'] for r in z)
    print(L,o,a,g,'occ',round(st.mean(r['occ'] for r in z),3),'extinct',sum(r['extinct'] for r in z),'birth',b,'choice',round(b/max(1,av),4),'null',round(ex/max(1,av),4))
print('rows',len(rows))

