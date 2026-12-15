import csv,json,statistics as st,pathlib,numpy as np
from engine import O,save
r=list(csv.DictReader((O/'40520_material.csv').open(encoding='utf-8-sig')))
g={};a=[]
for row in r:
 k=tuple(int(row[n]) for n in ('L','locality','turnover','mutable','seed'))
 g.setdefault(k,[]).append(row)
for k,v in g.items():
 L,loc,t,m,s=k
 z=[x for x in v if int(x['t'])==1024*L*L]
 if len(z)!=2:raise RuntimeError('missing endpoints')
 u,b=[next(x for x in z if int(x['arm'])==n) for n in (1,2)]
 x=np.fromfile(O/('material_'+'_'.join(map(str,k))+'_1.bin'),dtype=np.uint8).reshape(L,L)
 y=np.fromfile(O/('material_'+'_'.join(map(str,k))+'_2.bin'),dtype=np.uint8).reshape(L,L)
 a.append(dict(L=L,loc=loc,turn=t,mutable=m,seed=s,neighbor=float(u['neighbor_diff']),permuted_neighbor=float(b['neighbor_diff']),entropy=float(u['entropy']),terminal_bit_diff=float(np.unpackbits(x^y).mean())))
save(O/'40520_material_metrics.json',a)
for L in (16,32):
 for t in (0,16,128):
  v=[x for x in a if x['L']==L and x['turn']==t]
  print(L,t,'neighbor',round(st.mean(x['neighbor'] for x in v),5),'terminal diff',round(st.mean(x['terminal_bit_diff'] for x in v),5))

