"""Necessary conditions from the saved 49 episodes and exogenous timing. Never advance a world."""
import json,sys,bisect,heapq,hashlib
from collections import defaultdict, Counter
from pathlib import Path
from array import array
assert __debug__ and sys.byteorder=='little'
def read(n):return json.loads(Path(n+'.json').read_text())
data=read('audit'); anchors=read('cohort');tools=read('toolchain')
def R(r):return tuple((r>>i)&7 for i in range(0,24,3))
def mul(a,b):return tuple(a[i] for i in b)
def inv(a):return tuple(a.index(i) for i in range(8))
def combine(a,p,c):
    if p is None:return a
    if mode=='S':return mul(a,p) if c else mul(p,a)
    return mul(a,mul(p,inv(a)))
def solve(a,m,c):
    if mode=='S':return mul(inv(a),m) if c else mul(m,inv(a))
    return mul(inv(a),mul(m,a))
def until(x,t):
    ts=death[x];j=bisect.bisect_right(ts,t)
    return H if j==len(ts) else ts[j]
def sched(t):
    w=words[t-T];i=w>>12;d=w>>10&3
    return i,nb[i][d],nb[i][d^1],w>>8&3,w>>2&63,w>>1&1,w&1
def spread(y,t,k,end):
    # Earliest possible arrival, allowing the tag to stay behind at every transfer.
    seen={y:t};hp=[(t,y)]
    while hp:
        tau,x=heapq.heappop(hp)
        if tau!=seen[x]:continue
        for u in nb[x]:
            tt=move.get((x,u,k))
            if not tt:continue
            j=bisect.bisect_right(tt,tau)
            if j<len(tt) and tt[j]<seen.get(u,end):
                seen[u]=tt[j];heapq.heappush(hp,(tt[j],u))
    return seen
def observation(h):
    aid=h['actor'];a,b,m,p=map(R,h['rules'])
    x,y,z,w=h['sites'];k=h['required_active'];tb,tv,tu=h['ticks']
    assert until(x,tb)==(h['exit_A'] or H) and until(y,tb)==(h['exit_B'] or H)
    i,j,o,_,ev,c,d=sched(tb)
    assert (i,j,o)==(x,y,w) and ev>=40 and not d and combine(a,p,c)==b
    assert b[0]%4==k!=a[0]%4
    i,j,_,_,ev,_,d=sched(tv)
    assert i==y and 24<=ev<40 and not d
    assert spread(j,tv,k,tu).get(z,tu)<tu
    i,j,q,_,ev,c,d=sched(tu)
    alt=solve(a,m,c) if h['current_partner'] else None
    assert (i,j)==(x,z) and ev>=40 and not d and combine(a,alt,c)==m
    assert h['kind']==4*(a[3-2*c]%4)+a[4-2*c]%4
    if q==y:assert alt==b and h['current_partner']==h['part']
    options=[a[3]%4,a[1]%4]
    Aend=until(x,tb);loss=until(y,tb)
    first='A' if Aend<loss else ('B' if loss<Aend else 'both_live')
    result=dict(actor=aid,b=h['part'],k=k,first=first,exitA=h['exit_A'],exitB=h['exit_B'],options=options)
    if first!='B':return result
    # Positions with identity and rule fixed until their next exit draw. Absence after exit is unknown.
    fixed={}
    def mark(site,tm,rule,who):
        stop=until(site,tm)
        if stop>loss:
            assert site not in fixed or fixed[site]==(stop,rule,who)
            fixed[site]=(stop,rule,who)
    mark(w,tb,p,h['prior_partner']);mark(z,tu,m,h['product'])
    if alt:mark(q,tu,alt,h['current_partner'])
    selfP=any(v[0]==aid for v in tools[key])
    same=[v[2] for u,v in fixed.items() if v[1][0]%4==k]
    acts=[t for t in production[x] if loss<t<Aend]
    out=Counter();paths=[]
    for t in acts:
        _,dst,opp,_,_,c,_=sched(t);f=options[c];out['attempt']+=1
        if dst in fixed and t<fixed[dst][0]:continue
        out['space']+=1
        pr=0
        if opp in fixed and t<fixed[opp][0]:
            _,P,pr=fixed[opp]
            if combine(a,P,c)[0]%4!=k:continue
        out['rule']+=1
        if f!=k:out['alt_rule']+=1
        end=min(Aend,until(dst,t))
        at=[ti for ti in activation[dst] if t<ti<end]
        if not at:continue
        out['activate']+=1
        if f!=k:out['alt_activate']+=1
        found=False
        for s in at:
            place=sched(s)[1];arr=spread(place,s,k,end)
            for u in acts:
                if not s<u<end:continue
                _,v,_,_,_,cu,_=sched(u)
                if v==dst or (v in fixed and u<fixed[v][0]) or options[cu]!=k or arr.get(v,u)>=u:continue
                paths.append([t,s,u,dst,pr,f,place,v,arr[v]])
                found=True;break
            if found:break
        if found:
            out['use']+=1
            if f!=k:out['alt_use']+=1
    result.update(window=Aend-loss-1,priorP=h['prior_partner'],selfP=selfP,prior_alive=w in fixed and fixed[w][2]==h['prior_partner'],backup_known=h['product'] in same,matching_known=same,counts=dict(out),paths=paths)
    return result
allrows={}
with open('draws.bin','rb') as file:
 for L in [32,64]:
    T=1024*L**2;H=2*T
    words=array('I');words.fromfile(file,T)
    nb=[tuple(((i//L+dy)%L)*L+(i%L+dx)%L for dy,dx in [(1,0),(-1,0),(0,1),(0,-1)]) for i in range(L*L)]
    death,production,activation,move=[defaultdict(list) for _ in range(4)]
    for t,v in enumerate(words,T):
        i=v>>12;e=v>>2&63
        if v&1:death[i].append(t)
        elif e>=40:production[i].append(t)
        elif e>=24:activation[i].append(t)
        if 16<=e<24:move[i,nb[i][v>>10&3],v>>8&3].append(t)
    for mode in 'SJC':
        key=str(L)+'_'+mode
        hs=data[key]['hits']
        assert [[h['actor'],h['part'],h['product'],h['ticks'][2]] for h in hs]==anchors[key][1]
        allrows[key]=[observation(h) for h in hs]
 assert not file.read(1)
print(json.dumps(allrows,indent=1))
