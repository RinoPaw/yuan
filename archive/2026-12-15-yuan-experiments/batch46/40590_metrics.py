import pathlib,csv,json,numpy as np,statistics as st
O=pathlib.Path(__file__).resolve().parent;rows=[];sel=[]
def scc(M):
 reach=(M>0)|np.eye(16,dtype=bool)
 for k in range(16):reach|=reach[:,k,None]&reach[None,k,:]
 return max(int((reach[i]&reach[:,i]).sum()) for i in range(16))
for L in (16,32):
 N=L*L
 for m in range(3):
  rr=list(csv.DictReader((O/f'40589_L{L}_m{m}.csv').open(encoding='utf-8-sig')))
  for c in range(8):
   for s in range(152,156):
    for rate in (1,4):
     z=[v for v in rr if tuple(int(v[k]) for k in ('chem','seed','rate'))==(c,s,rate)];assert len(z)==3
     prev=None
     for v in z:
      a,t=int(v['arm']),int(v['t']);n=np.array([int(v[f'p{i}']) for i in range(16)])
      e,feed,heat,e0=[int(v[k]) for k in ('energy','feed','heat','e0')]
      assert e+heat==e0+feed and e0==(prev[1] if a else 2*N)
      if prev is not None:assert n.sum()==prev[0]+int(v['birth'])-int(v['death'])
      raw=np.fromfile(O/f'world_{L}_{c}_{s}_{m}_{rate}_{a}_{t}.bin',dtype='<i4').reshape(N,10)
      g=raw[:,0];g=g[g>=0];p=np.bincount(g,minlength=16);mass=raw[:,2:6].sum(0)+raw[:,6:].sum(0)+np.bincount(g//4,minlength=4)+np.bincount(g%4,minlength=4)
      assert np.all(raw[:,1:]>=0) and raw[:,1].max()<=4 and np.array_equal(n,p) and np.array_equal(mass,[int(v[f'mass{i}']) for i in range(4)]) and mass.sum()==6*N
      assert e==raw[:,1].sum()+raw[:,6:].sum()
      edges=np.fromfile(O/f'world_{L}_{c}_{s}_{m}_{rate}_{a}_{t}.edges',dtype='<u8').reshape(2,16,16)
      assert np.all(edges.sum(axis=(1,2))==int(v['birth']))
      prev=(n.sum(),e)
      if t==0:continue
      A,B=edges;R=np.minimum(B,B.T);np.fill_diagonal(R,0)
      rows.append(dict(L=L,mode=m,chem=c,seed=s,rate=rate,arm=a,occ=float(n.sum()/N),types=int(np.count_nonzero(n)),birth=int(v['birth']),activation=int(v['activation']),active_scc=scc(B),assembly_scc=scc(A),mutual=int(R.sum()//2),cross=int(B.sum()-np.trace(B)),energy=e/N))
      if L==32 and m==0 and rate==4 and a==0:
       i,j=np.unravel_index(np.argmax(R),R.shape)
       if R[i,j]>0 and n[i]>0 and n[j]>0:sel.append(dict(chem=c,seed=s,i=int(i),j=int(j),ij=int(B[i,j]),ji=int(B[j,i]),pop_i=int(n[i]),pop_j=int(n[j]),pre_birth=int(B.sum()),credit_i=int(B[i].sum()),credit_j=int(B[j].sum())))
(O/'40590_metrics.json').write_text(json.dumps(rows,indent=2))
(O/'40590_select.json').write_text(json.dumps(sel,indent=2))
for L in (16,32):
 for m in range(3):
  for rate in (1,4):
   a=[r for r in rows if (r['L'],r['mode'],r['rate'],r['arm'])==(L,m,rate,1)]
   print(L,m,rate,{k:round(st.mean(r[k] for r in a),3) for k in ('occ','types','birth','activation','active_scc','assembly_scc','mutual','cross')})
print('selected',len(sel),'pair credits',sum(r['ij'] for r in sel),sum(r['ji'] for r in sel))

