import pathlib,csv,json,collections,statistics as st,numpy as np
O=pathlib.Path(__file__).resolve().parent
def base(j):
 out=[]
 for i in range(8):
  v=[i^1,i^(2 if i&1 else 0),i^(4 if i&3==3 else 0),(i&4)|((i&1)<<1)|((i&2)>>1)][j];out.append(v)
 return tuple(out)
I=tuple(range(8));gens=[base(j) for j in range(4)]
G={I};q=[I]
while q:
 a=q.pop()
 for b in gens:
  c=tuple(a[b[i]] for i in range(8))
  if c not in G:G.add(c);q.append(c)
enc=lambda a:sum(v<<(3*i) for i,v in enumerate(a))
allowed={enc(a) for a in G}
print('algebraic closure',len(G),'/',40320)
rows=[]
for L in (16,32):
 r=list(csv.DictReader((O/f'40540_L{L}.csv').open(encoding='utf-8-sig')))
 for m in range(6):
  for rate in (16,128):
   for seed in range(8):
    z=[v for v in r if tuple(int(v[k]) for k in ('mode','rate','seed'))==(m,rate,seed)]
    assert len(z)==7
    def read(arm,t):
     b=(O/f'perm_{L}_{m}_{rate}_{seed}_{arm}_{t*L*L}.bin').read_bytes();assert len(b)==13*L*L
     g=np.frombuffer(b,dtype='<u4',count=L*L,offset=L*L);assert set(g)<=allowed
     return g
    a,b,c=[read(0,t) for t in (0,64,256)]
    for arm in (1,2,3,4):read(arm,384)
    A,B,C=map(set,(a,b,c))
    row=dict(L=L,mode=m,rate=rate,seed=seed,types=len(C),novel=len(C-A),retained=len((B-A)&C),identity=float(np.mean(c==enc(I))),site_retention=float(np.mean(b==c)))
    for arm in (1,2,3,4):
     d=read(arm,384);row[f'types_{arm}']=len(set(d));row[f'retain_{arm}']=len(C&set(d));v=next(v for v in z if int(v['arm'])==arm)
     row[f'write_{arm}']=int(v['writes']);row[f'accept_{arm}']=int(v['accepted'])/max(1,int(v['proposals']))
    rows.append(row)
(O/'40541_inventory.json').write_text(json.dumps(dict(group=len(G),rows=rows),indent=2))
for L in (16,32):
 for rate in (16,128):
  for m in range(6):
   a=[r for r in rows if (r['L'],r['rate'],r['mode'])==(L,rate,m)]
   print(L,rate,m,{k:round(st.mean(r[k] for r in a),4) for k in ('types','novel','retained','identity','site_retention','types_1','types_4','accept_1','accept_4')})

