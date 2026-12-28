"""Post hoc audit. Conservative upper bounds on alternatives in the same pre-event state."""
from pathlib import Path
from collections import defaultdict, Counter
import json,struct,hashlib,sys
assert __debug__
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'yuan-foundations/c0-context-20261210-v1'
inputs=json.loads(Path(__file__).with_name('inputs.json').read_text())
anchors=json.loads(Path(__file__).with_name('reverse.json').read_text())
def run(key):
    def load(n):
        s=(root/'runs'/key/n).read_bytes()
        assert hashlib.sha256(s).hexdigest()==inputs[key][n]
        return struct.iter_unpack('<8Q',s)
    L=int(key[:2])
    need={t:(a,b,m) for a,b,m,t in anchors[key][1]}
    def adjacent(x):
        m,n=divmod(x,L)
        return [((m+u)%L)*L+(n+v)%L for u,v in ((0,1),(1,0),(0,-1),(-1,0))]
    occ={};stock=Counter();rules={};born={};died={};where={}
    used=defaultdict(list);out=[];samples={}
    life=load('lineage.bin');lr=next(life,None)
    for j,(t,op,x,y,k,i,z,r) in enumerate(load('events.bin'),1):
        while lr and lr[0]<t:
            tm,ev,h,s,a,p,cl,ru=lr
            if ev==2:
                assert occ.pop(s)==h
                died[h]=tm
            else:
                assert s not in occ
                occ[s]=h;rules[h]=ru;born[h]=tm;where[h]=s
            lr=next(life,None)
        if key=='64_S' and j in (365951,368119,376914,379102,385818):
            samples[j]=[t,op,x,y,k,i,z]
        if op==3:
            a=occ[x]
            assert y not in occ and y in adjacent(x)
            if t in need:
                actor,b,target=need.pop(t)
                assert (a,i)==(actor,target) and b==occ[where[b]] and stock[y,k]==1
                W=rules[a];kinds=sorted({(W>>3)&3,(W>>9)&3})
                assert k in kinds and k==z//4
                candidates=[]
                for d in adjacent(x):
                    if d in occ:continue
                    for kk in kinds:
                        n=stock[d,kk]-int((d,kk)==(y,k))
                        if n:candidates.append((d,kk,n))
                other=[(kk,stock[y,kk]) for kk in range(4) if kk!=k and stock[y,kk]]
                # The recorded successful assembly also certifies an adequate free ingredient.
                assert stock[y,k]-1==0
                if other:assert stock[y,k]-int(other[0][0]==k)>0
                out.append(dict(t=t,a=a,b=b,stock_k=k,types=kinds,
                  other_active=other,remaining=candidates,
                  same_k=any(kk==k for d,kk,n in candidates),any_k=bool(candidates),
                  prior_A_use=sum(kk==k for _,kk in used[a]),
                  before_B=sum(t0<born[b] and kk==k for t0,kk in used[a])))
            used[a].append((t,k))
        if op in (1,2):stock[x,k]-=1
        if op in (0,1,3):stock[y,k]+=1 if op!=3 else -1
        assert stock[x,k]>=0 and stock[y,k]>=0
    assert not need
    return dict(items=out,movement=samples)
print(json.dumps({k:run(k) for k in inputs},separators=(',',':')))
