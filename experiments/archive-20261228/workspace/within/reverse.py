"""Independent bookkeeping for the same 18 files. Follow each candidate backwards."""
from pathlib import Path
import struct, json, sys, hashlib
from collections import defaultdict,Counter
assert __debug__
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'yuan-foundations/c0-context-20261210-v1'
inputs=json.loads(Path(__file__).with_name('inputs.json').read_text())
def check(key):
    T=1024*int(key[:2])**2
    def rows(f,num=8):
        f+='.bin';blob=(root/'runs'/key/f).read_bytes()
        assert hashlib.sha256(blob).hexdigest()==inputs[key][f]
        return struct.iter_unpack('<%dQ'%num,blob)
    born={};ends={}
    for t,ev,i,x,a,p,z,r in rows('lineage'):
        if ev==2:ends[i]=t
        else:born[i]=(t,a,p,r%4)
    demand={};back={};size=Counter();last={};entries={}
    # Node number is the events.bin row where the pile gained a unit.
    # An incoming unit came from an activation or a whole prior source pile.
    for j,(t,op,x,y,k,i,g,r) in enumerate(rows('events'),1):
        src=(x,k) if op in (1,2) else (y,k)
        if op!=0:
            assert size[src]>0
            origin=last[src]
            if op==3 and t>=T:
                demand[t]=(i,k,size[src],origin,[m for m in range(4) if m!=k and size[y,m]>0])
            size[src]-=1
            if size[src]==0:del last[src]
        if op in (0,1):
            dst=y,k
            back[j]=[last[dst]] if dst in last else []
            if op==0:entries[j]=i
            else:back[j].append(origin)
            last[dst]=j;size[dst]+=1
    def sources(node):
        prior=[node];out=set();seen=set()
        while prior:
            j=prior.pop()
            if j in seen:continue
            seen.add(j)
            if j in entries:out.add(entries[j])
            prior.extend(back[j])
        return out
    count=Counter();selected=[]
    for t,at,b,_,_,_,dest,z,r,loc in rows('flux',10):
        if t<T:continue
        i,k,n,node,other=demand.pop(t)
        assert dest==i and z//4==k
        count['all']+=1
        a=born[dest][1]
        t1,creator,p,kind=born[b]
        if creator!=a or t1<T:continue
        assert t1<at<t and kind==k
        count['made']+=1
        if born[a][3]==k:continue
        count['different']+=1
        if ends.get(b,2*T)<=t:continue
        count['present']+=1
        if n!=1:continue
        count['sole']+=1
        poss=sources(node)
        assert b in poss
        if len(poss)>1:continue
        selected.append([a,b,dest,t])
        count['certain']+=1
        count['also_read']+=int(born[dest][2]==b)
        count['unrelated']+=int(bool(other))
        count['distinct_input']+=int(p>0 and born[p][3]!=k)
    assert not demand
    return [dict(count),selected]
print(json.dumps({key:check(key) for key in inputs},separators=(',',':')))
