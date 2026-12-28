"""Read-only same-member analysis, Python 3.10+. Output JSON on stdout."""
from pathlib import Path
from collections import defaultdict,Counter
from functools import lru_cache
from hashlib import sha256
import struct, json, sys
assert __debug__
ROOT=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'yuan-foundations/c0-context-20261210-v1'
INPUTS=json.loads(Path(__file__).with_name('inputs.json').read_text())
assert sha256((ROOT/'context.cpp').read_bytes()).hexdigest()=='c839a8116bbbac432b0a38ff9166d892243c1a2bb02f20cd7dce6858dd80344c'
prior={}
def records(key,name,w,T):
    raw=(ROOT/'runs'/key/name).read_bytes()
    assert sha256(raw).hexdigest()==INPUTS[key][name]
    row=struct.Struct('<'+str(w)+'Q')
    limit=0;last=-1
    for i,r in enumerate(row.iter_unpack(raw),1):
        assert last<=r[0]<T*2
        last=r[0]
        if last<T:limit=i
        yield i,r
    pre=sha256(raw[:limit*row.size]).hexdigest()
    assert prior.setdefault((key[:2],name),pre)==pre
@lru_cache(None)
def perm(r):
    q=tuple(r>>(3*i)&7 for i in range(8))
    assert set(q)==set(range(8)) and r<2**24
    return q
def comp(a,b):return tuple(a[i] for i in b)
def mk(a,p,mode,c):
    if p is None or mode=='C':return a
    if mode=='S':return comp(a,p) if c else comp(p,a)
    assert mode=='J'
    return comp(a,comp(p,tuple(a.index(i) for i in range(8))))
def choices(a,p,b,z,mode):
    return [c for c in (0,1) if 4*(a[3-2*c]&3)+(a[4-2*c]&3)==z and mk(a,p,mode,c)==b]
def run(key):
    L=int(key[:2]);T=1024*L**2;mode=key[-1]
    born={};gone={};loc={};actor={};partner={};kind={};rule={};line={};oc=[0]*(L*L)
    def alive(i,t):return born[i]<=t<gone.get(i,2*T)
    def near(x,y):
        return ((x//L==y//L and (x-y)%L in [1,L-1]) or
            (x%L==y%L and (x//L-y//L)%L in [1,L-1]))
    for n,(t,op,i,x,a,p,g,r) in records(key,'lineage.bin',8,T):
        if op==2:
            assert oc[x]==i and i not in gone and kind[i]==g and rule[i]==r
            gone[i]=t;oc[x]=0;continue
        assert not oc[x] and i==len(born)+1 and 0<=g<16
        if op==1:
            j=loc[a]
            opp=((2*(j//L)-x//L)%L)*L+(2*(j%L)-x%L)%L
            assert oc[j]==a and near(j,x) and oc[opp]==p
            assert choices(perm(rule[a]),perm(rule[p]) if p else None,perm(r),g,mode if t>=T else 'S')
        else:assert op==0 and not a and not p and t==0
        oc[x]=i;born[i]=t;loc[i]=x;actor[i]=a;partner[i]=p;kind[i]=g;rule[i]=r;line[i]=n
    q=defaultdict(list);sources=defaultdict(set)
    def push(x,k,obj,s):
        q[x,k].append(obj)
        sources[x,k].update(s)
    def take(x,k):
        item=q[x,k].pop();S=sources[x,k]
        assert item[0][1] in S
        if not q[x,k]:sources[x,k]=set()
        return item,S
    f=records(key,'flux.bin',10,T)
    counts=Counter({'all':0,'made':0,'different':0,'present':0,'sole':0,'certain':0,'unrelated':0,'also_read':0,'distinct_input':0})
    checked=set();hits=[];others=[];moves=0;rejected=None
    for n,(t,o,x,y,k,i,g,r) in records(key,'events.bin',8,T):
        assert k<4 and o in (0,1,2,3)
        if o==0:
            assert loc[i]==x and near(x,y) and alive(i,t) and kind[i]==g and rule[i]==r and r%4==k
            push(y,k,((t,i,g,r,x),n,[]),{i});continue
        if o==1:
            assert near(x,y)
            obj,ss=take(x,k);obj[2].append(n);moves+=1
            push(y,k,obj,ss);continue
        if o==2:
            assert x==y
            take(x,k);continue
        fn,fr=next(f)
        size=len(q[y,k]);(prov,en,transfers),possible=take(y,k)
        assert fr==(t,*prov,i,g,r,y) and k==g//4 and i not in checked
        a=actor[i];b=prov[1]
        assert a and x==loc[a] and y==loc[i] and alive(a,t) and i in line
        assert (born[i],kind[i],rule[i])==(t,g,r)
        checked.add(i)
        if t<T:continue
        counts['all']+=1
        if actor[b]!=a or born[b]<T:continue
        counts['made']+=1
        assert T<=born[b]<prov[0]<t and alive(a,born[b]) and rule[b]%4==k
        if rule[a]%4==k:continue
        counts['different']+=1
        if not alive(b,t):continue
        counts['present']+=1
        if size!=1:continue
        counts['sole']+=1
        if possible!={b}:
            if rejected is None:rejected=[a,b,i,len(possible)]
            continue
        counts['certain']+=1
        # May remove one from another activation class at the same target at this instant.
        unrelated=[(j,len(q[y,j])) for j in range(4) if j!=k and q[y,j]]
        p=partner[b]
        dep=bool(p and rule[p]%4!=k)
        counts['unrelated']+=bool(unrelated)
        counts['also_read']+=int(partner[i]==b)
        counts['distinct_input']+=int(dep)
        # Object columns A, B, the assembly product at time t, previous partner p.
        ids=[a,b,i,p]
        hits.append(dict(actor=a,part=b,product=i,prior_partner=p,current_partner=partner[i],
            ticks=[born[b],prov[0],t],birth_A=born[a],exit_A=gone.get(a),exit_B=gone.get(b),
            sites=[loc.get(j) for j in ids],rules=[rule.get(j) for j in ids],
            act_types=[rule[j]%4 if j else None for j in ids],lineage_lines=[line.get(j) for j in ids],
            events_lines=[en,*transfers,n],flux_line=fn,kind=g,required_active=k,required_free=g%4,
            other_active=unrelated))
    assert next(f,None) is None and len(checked)==sum(bool(v) for v in actor.values())
    assert counts['all']=={32:{'S':5404,'C':5544,'J':5371},64:{'S':20670,'C':21616,'J':20095}}[L][mode]
    if mode=='C':assert not counts['different']
    return dict(counts=dict(counts),distinct_A=len({m['actor'] for m in hits}),
        distinct_B=len({m['part'] for m in hits}),verified_assemblies=len(checked),verified_transfers=moves,
        example_excluded_uncertain=rejected,hits=hits)
if __name__=='__main__':
    data={k:run(k) for k in INPUTS}
    print(json.dumps(data,separators=(',',':')))
