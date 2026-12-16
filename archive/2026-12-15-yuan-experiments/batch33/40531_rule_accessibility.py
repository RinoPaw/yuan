import pathlib,collections,json,numpy as np
O=pathlib.Path(__file__).resolve().parent;B=O.parent/'batch31'
initial={6,7,8,14}
def compose(f,q):return sum(((f>>(((q>>k)&1)|(k&2)))&1)<<k for k in range(4))
closure=set(initial)
while True:
 c=closure|{compose(f,q) for f in closure for q in closure}
 if c==closure:break
 closure=c
rows=[]
for d in sorted((B/'cohort').iterdir()):
 mode=int(d.name.split('_')[0]);fs=sorted(d.glob('state_*.bin'),key=lambda p:int(p.stem.split('_')[-1]))
 zs=[np.memmap(f,dtype='<u4',mode='r',shape=(584,128))[8::9].T for f in fs]
 for i in range(128):
  t=[np.stack([(z[i]>>1)&15,(z[i]>>5)&15]) for z in zs]
  h=[np.stack([np.bincount(y,minlength=16) for y in a]) for a in t]
  row=dict(mode=mode,cohort=d.name,world=i,inventory_same=all(np.array_equal(v,h[0]) for v in h),novel_initial=sum(int(v) not in initial for v in t[-1].flat),constant_fraction=float(np.isin(t[-1],[0,15]).mean()),types_first=len(set(t[0].flat)),types_last=len(set(t[-1].flat)),no_added_types=all(all(set(v[k])<=set(u[k]) for k in range(2)) for u,v in zip(t,t[1:])),unchanged=all(np.array_equal(a,t[0]) for a in t))
  if mode==13:assert row['inventory_same']
  if mode==12:assert row['no_added_types']
  if mode==0:assert row['unchanged']
  if mode==5:assert set(t[-1].flat)<=closure
  rows.append(row)
out=dict(mode5_algebraic_closure=sorted(closure),rows=rows)
(O/'40531_rule_accessibility.json').write_text(json.dumps(out,indent=2))
print('mode5 closure',sorted(closure))
for m in (0,5,12,13):
 a=[r for r in rows if r['mode']==m];print(m,'n',len(a),'same inventory',sum(r['inventory_same'] for r in a),'no new types',sum(r['no_added_types'] for r in a),'novel tables',sum(r['novel_initial'] for r in a),'constant',round(float(np.mean([r['constant_fraction'] for r in a])),5),'types first-last',round(float(np.mean([r['types_first'] for r in a])),4),round(float(np.mean([r['types_last'] for r in a])),4))

