from pathlib import Path
from collections import defaultdict,Counter
import hashlib,json,struct,csv
assert __debug__
def get(n):return json.loads(Path(n+'.json').read_text())
out=[]
for key,d in get('audit').items():
 if not d['hits']:continue
 def load(f,n):
    b=Path('raw/runs',key,f+'.bin').read_bytes()
    assert hashlib.sha256(b).hexdigest()==get('inputs')[key][f+'.bin']
    return struct.iter_unpack('<'+str(n)+'Q',b)
 def perm(n):return tuple((n>>(i*3))&7 for i in range(8))
 def F(n):return tuple(v%4 for v in n[:5])
 T=int(key[:2])**2*2048
 cr={};dt=defaultdict(lambda:T);made=defaultdict(list);ac=defaultdict(list)
 for t,op,i,y,a,p,g,r in load('lineage',8):
    if op==2:dt[i]=t
    else:cr[i]=[t,a,p,r];made[a].append(i)
 flux={r[6]:r[2] for r in load('flux',10)}
 stock=Counter();possible=defaultdict(set);source={}
 for t,op,x,y,k,i,g,r in load('events',8):
    if op==0:stock[y,k]+=1;possible[y,k].add(i);ac[i].append(t);continue
    u=(x,k) if op!=3 else (y,k)
    if op==3:
        assert flux[i] in possible[u] and stock[u]>=1
        source[i]=(stock[u],frozenset(possible[u]))
    if op==1:
        stock[y,k]+=1;possible[y,k].update(possible[u])
    stock[u]-=1;assert stock[u]>=0
    if not stock[u]:possible.pop(u)
 for h in d['hits']:
    a=h['actor'];m=h['product'];u=h['ticks'][-1];e=dt[a]
    assert cr[m][:2]==[u,a]
    subset=any(z[0]==a for z in get('toolchain')[key])
    later=[i for i in made[a] if u<cr[i][0]<e]
    read=[i for i in later if cr[i][2]==m]
    direct=[i for i in later if flux[i]==m]
    may=[i for i in later if m in source[i][1]]
    sure=[i for i in direct if source[i]==(1,{m})]
    a0=perm(cr[a][3]);fixed=tuple(a0[v] for v in a0) if key[-1]=='S' else a0
    diff=[i for i in read if F(perm(cr[i][3]))!=F(fixed)]
    out.append(dict(key=key,A=a,item=m,prior_self=int(subset),start=u,censor=int(e==T),end=e,
       item_activates=sum(t<e for t in ac[m]),item_assembles=sum(cr[i][0]<e for i in made[m]),later=len(later),read=len(read),
       changed_vs_skip=sum(F(perm(cr[i][3]))!=F(a0) for i in read),changed_vs_self=len(diff),
       direct=len(direct),live=sum(cr[i][0]<dt[m] for i in direct),possible=len(may),sole=len(sure),read_ids=' '.join(map(str,read)),source_ids=' '.join(map(str,direct))))
for group in [out,[r for r in out if r['prior_self']]]:
 print(len(group),{f:sum(bool(r[f]) for r in group) for f in ['censor','item_activates','item_assembles','later','read','changed_vs_skip','changed_vs_self','direct','possible','sole']})
for r in out:
 if r['prior_self'] or r['possible'] or r['read']:print(r)
with open('returns.csv','w',newline='') as fp:
 w=csv.DictWriter(fp,fieldnames=out[0]);w.writeheader();w.writerows(out)
