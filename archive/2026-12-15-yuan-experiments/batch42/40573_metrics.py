import pathlib,csv,json,statistics as st,numpy as np
O=pathlib.Path(__file__).resolve().parent;B=O.parent/'batch41';N=1024;rows=[]
for o in (0,2):
 rr=list(csv.DictReader((O/f'40572_o{o}.csv').open(encoding='utf-8-sig')))
 for m in (2,5):
  for s in range(104,112):
   z=[v for v in rr if int(v['mode'])==m and int(v['seed'])==s];assert len(z)==9
   pre=None
   for v in z:
    a,t,g=int(v['arm']),int(v['t'])//N,int(v['geom']);n,b,e,act=[int(v[k]) for k in ('occ','bound','energy','active')]
    raw=(O/f'choice_{o}_{g}_32_{m}_4_0_{s}_{a}_{t*N}.bin').read_bytes();assert len(raw)==19*N
    if a==0 or a==20 or g==o:assert raw==(B/f'native_{o}_32_{m}_4_0_{s}_{a}_{t*N}.bin').read_bytes()
    f,H=np.frombuffer(raw,dtype='u1',offset=N,count=2*N).reshape(2,N);gate=np.frombuffer(raw,dtype='<u4',offset=3*N,count=N);A,D,C=np.frombuffer(raw,dtype='<i4',offset=7*N).reshape(3,N)
    ok=gate!=0xffffffff;aa=ok&((H==0)|(m==5));assert n==ok.sum() and b==H.sum() and e==f.sum() and act==aa.sum() and f.max()<=4 and not np.any(H[~ok])
    assert min(A.min(),D.min(),C.min())>=0 and n+b+A.sum()+C.sum()==n+b+D.sum()+C.sum()==N
    assert e+int(v['use'])+int(v['heat'])==int(v['charge0'])+int(v['feed'])
    assert int(v['use'])==sum(int(v[k]) for k in ('opcost','bindcost','birthcost','movecost','releasecost'))
    if a!=0:assert n==pre[0]+int(v['birth'])-int(v['death']) and b==pre[1]+int(v['fold'])-int(v['unfold'])-int(v['bounddeath']) and int(v['charge0'])==pre[2]
    if a in (0,20):pre=(n,b,e)
    feasible,available,chosen=[int(v[k]) for k in ('feasible','available','chosen')];cand=[int(v[f'c{i}']) for i in range(4)];ds=[int(v[f'd{i}']) for i in range(3)];hits=[int(v[f'h{i}']) for i in range(3)]
    assert sum(cand)==sum(ds)==feasible and sum(hits)==chosen==int(v['birth']) and sum(cand[1:])==available
    if a==21:rows.append(dict(origin=o,mode=m,seed=s,geom=g,pre=pre[0],occ=n,birth=chosen,feasible=feasible,available=available,choice=chosen/max(1,available),uniform=sum(i*c for i,c in enumerate(cand))/(3*max(1,available)),dirs=ds,hits=hits,extinct=n==0))
(O/'40573_choice_metrics.json').write_text(json.dumps(rows,indent=2))
for o in (0,2):
 for m in (2,5):
  for g in range(7):
   z=[v for v in rows if (v['origin'],v['mode'],v['geom'])==(o,m,g)]
   b=sum(v['birth'] for v in z);a=sum(v['available'] for v in z)
   print(o,m,g,'occ',round(st.mean(v['occ'] for v in z),3),'extinct',sum(v['extinct'] for v in z),'birth',b,'choice',round(b/max(1,a),4),'uniform_expected',round(sum(v['uniform']*v['available'] for v in z)/max(1,a),4))
print('rows',len(rows))

