import csv,statistics as st,json,pathlib,numpy as np
O=pathlib.Path(__file__).resolve().parent
rows=[]
for L in (16,32):
 rr=list(csv.DictReader((O/f'40528_v2_L{L}.csv').open(encoding='utf-8-sig')))
 assert len(rr)==768
 for m in range(4):
  for s in range(16):
   for a in range(3):
    z=sorted([r for r in rr if int(r['mode'])==m and int(r['seed'])==s and int(r['arm'])==a],key=lambda r:int(r['zone']))
    assert len(z)==4
    rates=[int(r['entry'])/int(r['boundary']) for r in z]
    assert all(int(r['entry'])<=int(r['boundary']) for r in z)
    rows.append(dict(L=L,mode=m,seed=s,arm=a,entry_rates=rates,predictable_vs_noise=st.mean(rates[:3])-rates[3],visits=sum(int(r['novel']) for r in z),moves=int(z[0]['moves']),novel_per_move=sum(int(r['novel']) for r in z)/(2*int(z[0]['moves']))))
(O/'40529_metrics.json').write_text(json.dumps(rows,indent=2))
for L in (16,32):
 for m in range(4):
  a=[r for r in rows if r['L']==L and r['mode']==m and r['arm']==1]
  b=[r for r in rows if r['L']==L and r['mode']==m and r['arm']==2]
  print(L,m,'rates',np.round(np.mean([r['entry_rates'] for r in a],axis=0),5).tolist(),'contrast',round(st.mean(r['predictable_vs_noise'] for r in a),5),'novel/move',round(st.mean(r['novel_per_move'] for r in a),5),'relocated',round(st.mean(r['predictable_vs_noise'] for r in b),5))

