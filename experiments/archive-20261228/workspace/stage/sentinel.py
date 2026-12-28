"""Post hoc. Count only necessary local conditions for a different output, no simulated attempts.
Run using python3 -B sentinel.py /path/to/c0-context-20261210-v1 in this directory.
"""
import contextlib,io,sys,json,itertools,struct,bisect
from collections import defaultdict
with contextlib.redirect_stdout(io.StringIO()):
    import check_chains as c
assert __debug__
L=64;d=c.base/'runs/64_S';T=1024*L**2;H=2*T
occup=defaultdict(list);inventory=defaultdict(list);use=defaultdict(list)
birth={};rule={0:0};dt={};site={};pa={};kind={};groups=defaultdict(list);acts=defaultdict(list)
for t,o,i,x,a,p,z,r in struct.iter_unpack('<8Q',(d/'lineage.bin').read_bytes()):
    occup[x].append((t+1,0 if o==2 else i))
    if o==2:dt[i]=t;continue
    birth[i]=t;rule[i]=r;site[i]=x;pa[i]=(a,p);kind[i]=z
    if o:
        use[a].append(i)
        if p and t>=T:groups[p].append(i)
for t,o,x,y,k,i,z,r in struct.iter_unpack('<8Q',(d/'events.bin').read_bytes()):
    def update(pos,delta):
        v=inventory[pos,k]
        n=(v[-1][1] if v else 0)+delta
        assert n>=0
        v.append((t+1,n))
    if o==0:acts[i].append((t,k))
    if o in [1,2]:update(x,-1)
    if o in [0,1,3]:update(y,-1 if o==3 else 1)
def value(log,t):
    j=bisect.bisect_right(log,(t,H))-1
    return log[j][1] if j>=0 else 0
def window(i,start,stop,prod):
    if stop<=start:return [0,0,0]
    x,y=divmod(site[i],L)
    sites=[((x+u)%L)*L+(y+v)%L for u,v in [(0,1),(0,-1),(1,0),(-1,0)]]
    edges={start,stop}
    for j in sites:
        for log in (occup[j],inventory[j,prod//4]):
            edges.update(t for t,val in log if start<t<stop)
    intervals=sorted(edges);empty=active=0
    for l,r in zip(intervals,intervals[1:]):
        free=[j for j in sites if not value(occup[j],l)]
        if free: empty+=r-l
        if any(value(inventory[j,prod//4],l)>0 for j in free):active+=r-l
    return [stop-start,empty,active]
report=[]
for p,seq in groups.items():
    for b,y in itertools.combinations(seq,2):
        a=pa[b][0];n=pa[y][0]
        if not birth[b]<birth[n]<dt.get(a,H)<birth[y]:continue
        if rule[a]==rule[n] or c.signature(rule[a])!=c.signature(rule[n]) or kind[b]!=kind[y] or c.role(rule[b])==c.role(rule[y]):continue
        x=c.choices(rule[a],rule[p],kind[b],rule[b])
        if len(x)!=1 or x!=c.choices(rule[n],rule[p],kind[y],rule[y]):continue
        s=c.signature(rule[b]);u=c.signature(rule[y])
        targets=set(u[1:])-set(s[1:])
        cut=dt.get(n,H);end=dt.get(y,H)
        start=birth[y]+1
        assist=[i for i in use[y] if birth[i]>cut]
        exposure={z:window(y,cut+1,end,z) for z in sorted(targets)} if targets else {}
        for m in use[y]:
            assert value(inventory[site[m],kind[m]//4],birth[m]) and not value(occup[site[m]],birth[m])
        changed=[z for z in use[y] if kind[z] in targets]
        activated=[t for t,k in acts[y] if k!=s[0]]
        after=[i for i in assist if kind[i] in targets]
        contrast=[]
        for m in assist:
            j=pa[m][1];opts=c.choices(rule[y],rule[j],kind[m],rule[m])
            assert opts
            if all(c.signature(rule[b])[2-k]==kind[m] for k in opts):
                diffs=[c.role(c.read(rule[b],rule[j],k))!=c.role(rule[m]) for k in opts]
                contrast.append([m,all(diffs),any(diffs)])
        report.append(dict(p=p,a=a,b=b,n=n,y=y,old=s,new=u,n_exit=dt.get(n),y_exit=dt.get(y),
            n_after=len(assist),newly_available=sorted(targets),used_new_type=changed,activated_new=activated,
            used_new_after=after,activated_new_after=sum(t>cut for t in activated),upper=exposure,contrast=contrast))
assert len(report)==11 and sum(bool(v['n_after']) for v in report)==3
print(json.dumps(sorted(report,key=lambda v:v['y']),separators=(',',':')))
