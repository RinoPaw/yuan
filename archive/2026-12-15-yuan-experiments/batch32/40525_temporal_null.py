import numpy as np, json, pathlib, collections
O=pathlib.Path(__file__).resolve().parent
rng=np.random.default_rng(40525)
def score(groups):
 last={};n=0
 for t,es in groups:
  for i,a in es:
   if (a,i) in last and t-last[a,i]<=1024:n+=1
  for i,a in es:last[i,a]=t
 return n
rows=[]
for d in sorted((O/'traces').iterdir()):
 if not d.name.startswith(('12_','13_')):continue
 e=np.fromfile(d/'events.bin',dtype='<u4').reshape(-1,12);e=e[e[:,2]==2]
 for w in range(32):
  z=e[e[:,0]==w];g=collections.defaultdict(list)
  for _,t,k,i,a,*_ in z:g[int(t)].append((int(i),int(a)))
  times=sorted(g);groups=[g[t] for t in times]
  # Preserve actor-target pair frequencies, simultaneity and local neighborhoods.
  # Shuffle event-group order while keeping observed group times.
  obs=score(zip(times,groups));null=[]
  for _ in range(32):
   perm=rng.permutation(len(groups));null.append(score((t,groups[j]) for t,j in zip(times,perm)))
  rows.append(dict(cohort=d.name,world=w,observed=obs,null=float(np.mean(null))))
(O/'40525_temporal_null.json').write_text(json.dumps(rows,indent=2))
for m in (12,13):
 a=[r for r in rows if r['cohort'].startswith(str(m)+'_')];print(m,sum(r['observed'] for r in a),sum(r['null'] for r in a))

