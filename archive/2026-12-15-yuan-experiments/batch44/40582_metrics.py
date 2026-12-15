import pathlib,csv,json,statistics as st,numpy as np
O=pathlib.Path(__file__).resolve().parent;rows=[]
for L in (16,32):
 N=L*L
 for m in range(5):
  rr=list(csv.DictReader((O/f'40581_L{L}_m{m}.csv').open(encoding='utf-8-sig')))
  for s in range(136,144):
   z=[v for v in rr if int(v['seed'])==s];assert len(z)==7
   old=None
   for v in z:
    a,t=int(v['arm']),int(v['t']);n,b,e,l=[int(v[k]) for k in ('occ','bound','energy','links')]
    start=old if a else (int(z[0]['occ']),0,2*N,0)
    assert n==start[0]+int(v['birth'])-int(v['death']) and b==start[1]+int(v['fold'])-int(v['unfold'])-int(v['bounddeath']) and l==start[3]+int(v['linkbirth'])-int(v['linkdeath'])
    assert int(v['charge0'])==start[2] and e+int(v['use'])+int(v['heat'])==start[2]+int(v['feed'])
    assert int(v['use'])==sum(int(v[k]) for k in ('opcost','bindcost','birthcost','movecost','releasecost','linkcost','signal_cost','freightcost'))
    assert int(v['freight'])==int(v['freightcost']) and int(v['twohop_freight'])<=int(v['freight']) and int(v['twohop_birth'])<=int(v['linked_birth'])
    if a==2 or m==0:assert int(v['freight'])==int(v['signal_cost'])==int(v['linked_birth'])==0
    if a==10:assert int(v['freight'])==0
    if a==9:assert int(v['twohop_freight'])==int(v['twohop_birth'])==0
    if t==0:continue
    raw=(O/f'net_{m}_2_2_0_2_{L}_5_4_0_{s}_{a}_{t}.bin').read_bytes();assert len(raw)==20*N
    f,H,link=np.frombuffer(raw,dtype='u1',offset=N,count=3*N).reshape(3,N);g=np.frombuffer(raw,dtype='<u4',offset=4*N,count=N);A,B,C=np.frombuffer(raw,dtype='<i4',offset=8*N).reshape(3,N)
    cnt=np.array([i.bit_count() for i in range(16)])[link];ok=g!=0xffffffff
    assert n==ok.sum() and b==H.sum() and e==f.sum() and f.max()<=4 and l==cnt.sum() and not np.any(H[~ok])
    assert min(A.min(),B.min(),C.min())>=0 and n+b+l+A.sum()+C.sum()==n+b+l+B.sum()+C.sum()==N
    if a==0:old=(n,b,e,l)
    rows.append(dict(L=L,mode=m,seed=s,arm=a,occ=n,links=l,orphan=int(cnt[~ok].sum()),birth=int(v['birth']),remote=int(v['linked_birth']),freight=int(v['freight']),carried=int(v['carried']),twofreight=int(v['twohop_freight']),twobirth=int(v['twohop_birth']),energy=e))
(O/'40582_metrics.json').write_text(json.dumps(rows,indent=2))
for L in (16,32):
 for m in range(5):
  for a in (0,1,2,3,9,10):
   z=[v for v in rows if (v['L'],v['mode'],v['arm'])==(L,m,a)]
   print(L,m,a,*[round(st.mean(v[k] for v in z),3) for k in ('occ','links','orphan','birth','remote','freight','carried','twofreight','twobirth')])

