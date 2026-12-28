"""Read-only C0 archive audit. No simulation or stochastic draws. Python 3.10+."""
import hashlib, json, itertools, collections, functools, struct, sys
from pathlib import Path
assert __debug__
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'yuan-foundations/c0-context-20261210-v1'
hashes={32:'3477b99bdb710c60257ad6997e846357a9b58e112feae5c2425a4f3792a8218a 53d61d6be7795dcc35345a1843b0e35921f365e84c8df5c3df356de9e365cfb6 c357032ef93988e8090d3b118b19a2065eae9a9292dd1142be2f8eaacc3a3f6a',
64:'e6cd571230648423c591e6b474325426007b1e4a1ea3c5690e009e4bcdd811f8 9b65168e123d85351e4288ecb55ada8b89ee6974cf62e4921c42a0573311b1d0 1a1c6c4bc940638a8e5162c16533da1579f80d8f36b8954f1415422f580f5c11'}
def verified(file,h):
    data=file.read_bytes()
    assert hashlib.sha256(data).hexdigest()==h
    return data
verified(root/'context.cpp','c839a8116bbbac432b0a38ff9166d892243c1a2bb02f20cd7dce6858dd80344c')
def ordered(a):
    return a[0]%4,4*(a[1]%4)+a[2]%4,4*(a[3]%4)+a[4]%4
def F(a):
    act,g,h=ordered(a)
    return act,min(g,h),max(g,h)
def combine(a,p,c):
    if not p:return a
    return tuple(a[j] for j in p) if c else tuple(p[j] for j in a)
def code(a):return ''.join(map(str,a))
def distance(a,b):
    return sum(i!=j for i,j in zip(a,b)),sum((i^j).bit_count() for i,j in zip(a,b))
by=collections.defaultdict(list)
for v in itertools.permutations(range(8)):by[ordered(v)].append(v)
assert sum(map(len,by.values()))==40320
@functools.lru_cache(None)
def unpack(r):
    a=tuple((r>>(3*k))&7 for k in range(8))
    assert set(a)==set(range(8)) and 0<=r<2**24
    return a
def match(a,p,c,s):
    b=combine(a,p,c)
    g=collections.defaultdict(lambda:[[],[]])
    n=0
    for q in by[ordered(p)]:
        if q==p: continue
        child=combine(a,q,c)
        assert child!=b
        n+=1
        if q not in s:continue
        k=distance(p,q)+distance(b,child)
        g[k][int(F(child)!=F(b))].append(q)
    return next(((k,y[0],x[0]) for k,(x,y) in sorted(g.items()) if x and y),None)
def run(L):
    dr=root/'runs'/f'{L}_S'
    def rows(i):
        name=['lineage','events','flux'][i]+'.bin'
        return struct.iter_unpack('<'+('8Q' if i<2 else '10Q'),verified(dr/name,hashes[L].split()[i]))
    T=L*L*1024;H=2*T
    lineage=list(rows(0))
    death={i:t for t,op,i,*_ in lineage if op==2}
    # Check the successful assembly, activated inventory provenance and actual tick.
    stacks=collections.defaultdict(list); assemblies={};fs=iter(rows(2))
    for j,(t,o,x,y,k,u,z,r) in enumerate(rows(1),1):
        assert o in range(4)
        if o==0:stacks[y,k].append((t,u,z,r,x))
        if o==1:stacks[y,k].append(stacks[x,k].pop())
        if o==2:stacks[x,k].pop()
        if o==3:
            tm,*prov,id_,g,r_,site=next(fs)
            assert (tm,id_,g,r_,site,k)==(t,u,z,r,y,z//4)
            assert tuple(prov)==stacks[y,k].pop()
            assert u not in assemblies
            assemblies[u]=(t,x,y,z,r,j,prov[1])
    assert next(fs,None) is None
    count=collections.Counter();samples={};mem=collections.defaultdict(list)
    live=collections.Counter();past=set();site=[0]*(L*L);rules={};loc={};birth={};kind={}
    reads=collections.defaultdict(list)
    old3={33181,29765,35550} if L==64 else set()
    oldreport=[]
    def adjacent(i):
        x,y=divmod(i,L)
        return [((x+dx)%L)*L+(y+dy)%L for dx,dy in [(0,1),(0,-1),(1,0),(-1,0)]]
    keys=['same_id','different_actor','different_rule','same_branch_product','changed_F','ordered_match','new_after_first','old_exit_after_new','old_exit_before_second','later_use_after_new_exit']
    pairs=[0]*len(keys); ids=[set() for k in keys]; first=[None]*len(keys)
    examples=[]
    for ln,(t,op,i,x,a,p,z,r) in enumerate(lineage,1):
        rule=unpack(r)
        if op==2:
            assert site[x]==i and rules[i]==rule and kind[i]==z and death[i]==t
            site[x]=0; live[rule]-=1
            if not live[rule]:del live[rule]
            continue
        assert i not in birth and not site[x] and 0<=t<H
        if op==1:
            at,orig,dest,k,rr,ev,supply=assemblies.pop(i)
            assert (t,loc[a],x,z,r)==(at,orig,dest,k,rr)
            assert site[orig]==a and x in adjacent(orig)
            x0,y0=divmod(orig,L);x1,y1=divmod(x,L)
            assert site[((2*x0-x1)%L)*L+(2*y0-y1)%L]==p
            A=rules[a];P=rules.get(p)
            can=[c for c in (0,1) if ordered(A)[2-c]==z and combine(A,P,c)==rule]
            assert can
            reads[a].append((t,i))
            if t>=T:
                count['births']+=1
                if p:
                    count['with_partner']+=1
                    if len(can)==1:
                        c=can[0]
                        count['unique']+=1
                        adj={rules[site[l]] for l in adjacent(orig) if site[l]}
                        pools=[by[ordered(P)],past,live,adj]
                        out=[match(A,P,c,pool) for pool in pools]
                        assert all(x or not y for x,y in zip(out,out[1:]))
                        row=dict(t=t,line=ln,event_line=ev,actor=a,partner=p,child=i,choice=c,kind=z,
                                 actor_rule=code(A),partner_rule=code(P),child_rule=code(rule),supply=supply)
                        for name,w in zip(['any','past','live','adjacent'],out):
                            if w:
                                count[name]+=1
                                if name not in samples:
                                    cost,cut,sham=w
                                    samples[name]=dict(row,cost=cost,cut=code(cut),sham=code(sham),
                                      F0=F(rule),Fcut=F(combine(A,cut,c)),Fsham=F(combine(A,sham,c)))
                        if i in old3: oldreport.append([i,[int(bool(x)) for x in out]])
                    else:count['ambiguous']+=1
                    for u in mem[p]:
                        t0,a0,b0,c0,z0,line0=u
                        conditions=[True,a!=a0,A!=rules[a0],len(can)==1 and c0==can[0] and z==z0,F(rule)!=F(rules[b0]),ordered(A)==ordered(rules[a0]),birth[a]>t0,
                                    death.get(a0,H)>birth[a],death.get(a0,H)<t]
                        for index,ok in enumerate(conditions):
                            if not ok: break
                            pairs[index]+=1;ids[index].add(p)
                            if first[index] is None:
                                first[index]=[line0,ln,a0,a,p,b0,i]
                            if index==5:
                                examples.append([t0,t,a0,a,p,b0,i,line0,ln,can[0],z,code(rules[a0]),code(A),code(P),code(rules[b0]),code(rule),list(F(rules[b0])),list(F(rule)),birth[a],death.get(a0),death.get(a),bool(out[0]),bool(out[2])])
                            if index==8:
                                # Keep future use separate from prefix selection.
                                pass
                    mem[p].append((t,a,i,can[0] if len(can)==1 else None,z,ln))
        site[x]=i;birth[i]=t;rules[i]=rule;kind[i]=z;loc[i]=x;past.add(rule);live[rule]+=1
    assert not assemblies and count['births']=={32:5404,64:20670}[L]
    for v in examples:
        t0,t,a0,a,p,b0,i=v[:7]
        if t0<birth[a]<death.get(a0,H)<t and any(tt>death.get(a,H) for tt,_ in reads[i]):
            pairs[-1]+=1;ids[-1].add(p)
            if first[-1] is None:first[-1]=v[7:9]+v[2:7]
    assert len(examples)==pairs[5]
    return dict(L=L,counts=dict(count),prev3=oldreport,match_examples=samples,
      pairs={k:[v,len(g)] for k,v,g in zip(keys,pairs,ids)},first_relaxed=first[4],ordered_examples=examples[:3],
      ordered_pairable=sum(x[-2] for x in examples),ordered_live=sum(x[-1] for x in examples),first_strict=first[-1])
print(json.dumps([run(L) for L in (32,64)],separators=(',',':')))
