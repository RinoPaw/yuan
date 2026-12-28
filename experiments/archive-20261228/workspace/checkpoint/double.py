"""Second check using event counts and direct time intervals, independent of the stack attribution."""
import json,struct,hashlib
from pathlib import Path
from collections import Counter
assert __debug__
load=lambda f:json.loads(Path(f+'.json').read_text())
fold=load('follow');pre=load('refined');stats=Counter();details=[]
for key,rows in fold.items():
 L=int(key[:2]);end=2048*L*L
 def records(f,n):
    b=(Path('raw/runs')/key/(f+'.bin')).read_bytes()
    assert hashlib.sha256(b).hexdigest()==load('inputs')[key][f+'.bin']
    return struct.iter_unpack('<'+str(n)+'Q',b)
 born={};die={}
 for n,(t,op,i,x,a,p,g,r) in enumerate(records('lineage',8),1):
    if op==2:die[i]=t
    else:born[i]=(t,x,a,p,g,r,n)
 allflux={r[6]:(n,r) for n,r in enumerate(records('flux',10),1)}
 events=list(records('events',8))
 def loc(j):return born[j][1]
 def dist(u,v):
    i,j=abs(u//L-v//L),abs(u%L-v%L)
    return min(i,L-i)+min(j,L-j)
 for h in rows:
    a=h['a'];b=h['b'];k=h['k'];x=loc(a)
    d=die.get(b,end);stop=die.get(a,end)
    assert h['first']==('censored' if d==stop else 'B' if d<stop else 'A')
    stats[h['first']]+=1
    if d>=stop:continue
    local={n for n in range(L*L) if dist(x,n)<=1}
    lives=[i for i,r in born.items() if r[0]<=d<die.get(i,end) and loc(i) in local and r[5]%4==k]
    own=sum(born[j][2]==a for j in lives)
    inv=Counter()
    for t,op,u,v,kk,*_ in events:
        if t>d:break
        if kk!=k:continue
        if op in [0,1] and v in local:inv[v]+=1
        if op in [1,2] and u in local:inv[u]-=1
        if op==3 and v in local:inv[v]-=1
    assert all(v>=0 for v in inv.values())
    assert (own,len(lives)-own,sum(inv.values()))==(h['backup'],h['external'],h['stock'])
    stats['stock']+=bool(h['stock']);stats['supplier']+=bool(lives);stats['both']+=bool(lives and h['stock'])
    assert h['strict']==(not lives and not h['stock']);stats['strict']+=h['strict']
    builds=[i for i,r in born.items() if r[2]==a and d<r[0]<stop];new=[i for i in builds if born[i][5]%4==k]
    assert len(builds)==h['all_assembly'] and new==[o['id'] for o in h['new']]
    nf=[allflux[i] for i in builds if born[i][4]//4==k]
    assert [(r[0],r[2]) for n,r in nf]==[(u[0],u[3]) for u in h['use']]
    ac=[(n,r) for n,r in enumerate(events,1) if r[1]==0 and r[5] in new and d<r[0]<stop]
    assert not any(r[2] in new for n,r in nf)
    stats['later_any']+=bool(builds);stats['later_k']+=bool(nf);stats['new_supply_cases']+=bool(new);stats['new_parts']+=len(new)
    stats['parts_activated_with_A']=stats['parts_activated_with_A']+len(set(r[5] for n,r in ac))
    stats['cases_activated_with_A']+=bool(ac)
    details.append(dict(branch=key,A=a,B=b,loss=d,end=stop,k=k,known_candidates=bool(pre[key][str(a)]['good']) and a in [23102,19269,33917,33362,38556],
      inventory={j:n for j,n in inv.items() if n},suppliers=lives,strict=h['strict'],later_builds=[[i,*born[i],*allflux[i]] for i in builds],new_parts=new,activations=ac,new_reused=[r for n,r in nf if r[2] in new]))
print(json.dumps(dict(summary=stats,details=details),indent=1))
