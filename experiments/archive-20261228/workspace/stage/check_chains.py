"""Independent packed-integer check of the historical screen. Additional questions are post hoc."""
from collections import defaultdict,Counter
from pathlib import Path
import sys,itertools,json,struct
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'yuan-foundations/c0-context-20261210-v1'
def g(r,i):return (r>>(3*i))&7
def encode(v):return sum(x<<(3*i) for i,x in enumerate(v))
def fmt(r):return ''.join(str(g(r,i)) for i in range(8))
def mul(r,p):return sum(g(r,g(p,i))<<(3*i) for i in range(8))
def read(r,p,c):return (mul(r,p) if c else mul(p,r)) if p else r
def signature(r):return r&3,((r>>3)&3)*4+((r>>6)&3),((r>>9)&3)*4+((r>>12)&3)
def role(r):
    a,x,y=signature(r)
    return a*256+min(x,y)*16+max(x,y)
def choices(r,p,k,b):
    return [c for c in (1,0) if signature(r)[2-c]==k and read(r,p,c)==b]
def cost(p,q):return (sum(bool(g(p^q,i)) for i in range(8)),(p^q).bit_count())
def change(a,p,c,pool):
    r=read(a,p,c); found=[{},{}]
    for q in sorted(pool):
        if q==p or signature(q)!=signature(p):continue
        new=read(a,q,c)
        key=cost(p,q)+cost(r,new)
        found[role(r)!=role(new)].setdefault(key,q)
    keys=set(found[0])&set(found[1])
    if not keys:return None
    key=min(keys)
    return [key,fmt(found[1][key]),fmt(found[0][key])]
catalog=defaultdict(list)
for seq in itertools.permutations(range(8)):
    code=encode(seq);catalog[signature(code)].append(code)
assert __debug__
def analyze(L):
    d=base/'runs'/f'{L}_S';T=L*L*1024;H=2*T
    rows=lambda file:struct.iter_unpack('<8Q',(d/file).read_bytes())
    byp=defaultdict(list); byactor=defaultdict(list); end={};born={};site={};rule={0:0};kind={};line={};parent={}
    for n,(t,o,i,x,a,p,z,r) in enumerate(rows('lineage.bin'),1):
        if o==2:end[i]=t;continue
        born[i]=t;rule[i]=r;site[i]=x;kind[i]=z;line[i]=n;parent[i]=(a,p)
        if o:
            byactor[a].append(i)
            if t>=T and p:byp[p].append(i)
    activ=defaultdict(list)
    for t,o,i,j,k,a,z,r in rows('events.bin'):
        if o==0:activ[a].append((t,k))
    counts=[0]*4;strict=[];all_ids=set();local=0
    for p,children in byp.items():
        for b,b2 in itertools.combinations(children,2):
            a=parent[b][0];a2=parent[b2][0]
            if rule[a]==rule[a2] or signature(rule[a])!=signature(rule[a2]) or kind[b]!=kind[b2] or role(rule[b])==role(rule[b2]):continue
            branch=choices(rule[a],rule[p],kind[b],rule[b])
            if len(branch)!=1 or branch!=choices(rule[a2],rule[p],kind[b2],rule[b2]):continue
            c=branch[0];counts[0]+=1
            if not born[b]<born[a2]<end.get(a,H)<born[b2]:continue
            counts[1]+=1
            if not any(born[m]>end.get(a2,H) for m in byactor[b2]):continue
            counts[2]+=1;all_ids.add(p)
            seen=set();live=set();neighbors={};u,v=divmod(site[a2],L)
            for member,t0 in born.items():
                if t0>=born[b2]:continue
                seen.add(rule[member])
                if end.get(member,H)>born[b2]:
                    live.add(rule[member]);x,y=divmod(site[member],L)
                    if min((u-x)%L,(x-u)%L)+min((v-y)%L,(y-v)%L)==1:neighbors[member]=rule[member]
            assert neighbors[p]==rule[p] and site[a2]!=site[b2]
            pairs={k:change(rule[a2],rule[p],c,s) for k,s in [('all',catalog[signature(rule[p])]),('seen',seen),('live',live),('local',set(neighbors.values()))]}
            after=end[a2]
            use=[i for i in byactor[b2] if born[i]>after]
            output=[]
            for i in use:
                q=parent[i][1]
                opts=choices(rule[b2],rule[q],kind[i],rule[i])
                oldk=signature(rule[b])[1:]
                output.append([i,line[i],born[i],q,kind[i],opts,list(oldk),kind[i] not in oldk,all(signature(rule[b])[2-j]!=kind[i] for j in opts)])
            acts=[(t,k) for t,k in activ[b2] if t>after]
            changed=[(t,k) for t,k in acts if k!=signature(rule[b])[0]]
            changed_event=any(x[-2] for x in output) or bool(changed)
            counts[3]+=int(changed_event)
            focal=[p,a,b,a2,b2]
            anc=set();stack=[a2]
            while stack:
                for h in parent[stack.pop()]:
                    if h and h not in anc:anc.add(h);stack.append(h)
            strict.append(dict(ids=focal,birth=[born[i] for i in focal],death=[end.get(i) for i in focal],
                sites=[site[i] for i in focal],lines=[line[i] for i in focal],rules=[fmt(rule[i]) for i in focal],
                signatures=[signature(rule[i]) for i in focal],types=[kind[i] for i in focal],choice=c,
                parent_a2=parent[a2],a_or_b_in_ancestry=[a in anc,b in anc],
                direct_copy=[rule[b] in (rule[a],rule[p]),rule[b2] in (rule[a2],rule[p])],
                pair=pairs,adjacent=list(neighbors),downstream=output,
                post_activations=len(acts),different_activations=len(changed),first_diff=changed[:1],
                used_distinct=changed_event))
    return dict(L=L,counts=counts,npartner=len(all_ids),chains=strict)
print(json.dumps([analyze(L) for L in (32,64)],separators=(',',':')))
