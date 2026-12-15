import itertools,collections,json,statistics
from engine import O,save
N=256
def examine(op,mutable,local):
 adj=[set() for _ in range(N)]
 acts=[(c,a,b) for c in range(4) for a in range(4) for b in range(4) if len({c,a,b})==3 and (not local or {a,b}=={(c-1)%4,(c+1)%4})]
 for s in range(N):
  for c,a,b in acts:
   z=(s>>(2*c))&3 if mutable else c
   p=2*a+(z&1);q=2*b+(z>>1);u=(s>>p)&1;v=(s>>q)&1
   if op==0:t=s^(((1<<p)|(1<<q)) if u!=v else 0)
   elif op==1:t=s^((1<<q) if u else 0)
   else:t=s^((1<<q) if u!=v else 0)
   adj[s].add(t)
 reach=[]
 for s in range(N):
  seen={s};q=[s]
  while q:
   for t in adj[q.pop()]-seen:seen.add(t);q.append(t)
  reach.append(seen)
 left=set(range(N));groups=[]
 while left:
  s=min(left);g={t for t in reach[s] if s in reach[t]};groups.append(g);left-=g
 sinks=[g for g in groups if all(adj[s]<=g for s in g)]
 return dict(op=op,mutable=mutable,local=local,states=N,actions=len(acts),components=len(groups),largest=max(map(len,groups)),sink_components=len(sinks),sink_states=sum(map(len,sinks)),mean_reachable=statistics.mean(map(len,reach)),max_reachable=max(map(len,reach)))
rows=[examine(op,m,l) for op in range(3) for m in (0,1) for l in (0,1)]
save(O/'40519_reachability.json',rows);print(json.dumps(rows))

