import pathlib,collections,numpy as np,json
O=pathlib.Path(__file__).resolve().parent
rng=np.random.default_rng(40559);rows=[]
for h in (50,85):
 for s in range(40,48):
  ev=np.fromfile(O/f'trace_2_{h}_{s}.bin',dtype='<u8').reshape(-1,8)
  live={};loc={};C={};counts=collections.Counter()
  for t,k,i,p,a,b,c,g in map(lambda v:map(int,v),ev):
   if k in (0,1):
    live[i]=g;loc[i]=p
    if c:counts[C.pop(c)]+=1
   elif k==2:live.pop(i);loc.pop(i)
   elif k==3:loc[i]=a
   elif k==4:C[i]=a
   elif k==6:C.pop(i)
  def propensity(g):return sum((((g>>(3*u))^(g>>(3*(u^1))))&4)!=0 for u in range(8))
  gpos=set(loc.values())
  def neighbors(i):
   p=loc[i];x,y=p%32,p//32;return sum(v in gpos for v in (y*32+(x+1)%32,y*32+(x-1)%32,((y+1)%32)*32+x,((y-1)%32)*32+x))
  prop={i:propensity(g) for i,g in live.items()};ns={i:neighbors(i) for i in live}
  selected=[];control=[];used=set();limit=max(1,len(live)//10)
  for i in sorted(live,key=lambda i:(-counts[i],i)):
   if len(selected)>=limit or counts[i]==0:break
   if i in used:continue
   v=[j for j in live if j!=i and j not in used and prop[j]==prop[i] and counts[j]<counts[i]]
   if not v:continue
   z=min(abs(ns[i]-ns[j]) for j in v);v=[j for j in v if abs(ns[i]-ns[j])==z]
   j=int(rng.choice(v));selected.append(i);control.append(j);used.update([i,j])
  assert set(selected).isdisjoint(control)
  (O/f'block_{h}_{s}.txt').write_text(str(len(selected))+'\n'+' '.join(map(str,selected))+'\n'+' '.join(map(str,control))+'\n')
  rows.append(dict(layout=h,seed=s,n=len(selected),live=len(live),target_prior=sum(counts[i] for i in selected),control_prior=sum(counts[i] for i in control),prop=sum(prop[i] for i in selected),neighbor_diff=sum(abs(ns[i]-ns[j]) for i,j in zip(selected,control))))
(O/'40559_selection.json').write_text(json.dumps(rows,indent=2));print('pairs',sum(r['n'] for r in rows),'prior',sum(r['target_prior'] for r in rows),sum(r['control_prior'] for r in rows),'neighbor difference',sum(r['neighbor_diff'] for r in rows))

