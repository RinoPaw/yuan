"""Read-only lineage and material analysis. No simulated updates. Stdlib only."""
import json, sys, struct, hashlib, itertools
from collections import Counter,defaultdict
from pathlib import Path
assert __debug__
def readjson(n):return json.loads(Path(__file__).with_name(n+'.json').read_text())
inputs=readjson('inputs')
cohort=readjson('cohort')
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'yuan-foundations/c0-context-20261210-v1'
def rows(key,fn,n):
    blob=(root/'runs'/key/fn).read_bytes()
    assert hashlib.sha256(blob).hexdigest()==inputs[key][fn]
    return struct.iter_unpack('<'+str(n)+'Q',blob)
def val(x,n):return (x>>(3*n))&7
def build(arm,r,p,c):
    if p is None or arm=='C':return r%4
    if arm=='S':return val(r,val(p,0))%4 if c else val(p,val(r,0))%4
    assert arm=='J'
    v=next(i for i in range(8) if val(r,i)==0)
    return val(r,val(p,v))%4
def run(key):
    L=int(key[:2]);T=L*L*1024;H=T*2;arm=key[-1]
    frames=list(rows(key,'lineage.bin',8))
    dt={i:t for t,e,i,*z in frames if e==2}
    E={i:(t,x,a,p,g,r) for t,e,i,x,a,p,g,r in frames if e!=2}
    near=lambda i:[((i//L+u)%L)*L+(i%L+v)%L for u,v in [(1,0),(-1,0),(0,1),(0,-1)]]
    labels={};plans=defaultdict(list);queries={};valid=set()
    def active(j):return E[j][-1]%4
    for a,b,m,t in cohort[key][1]:
        assert a not in labels and E[m][2]==a and E[b][2]==a and E[m][0]==t and T<=E[b][0]<t
        assert active(a)!=active(b) and E[m][4]//4==active(b)
        assert t<min(dt.get(a,H),dt.get(b,H))
        valid.add(m)
        state='censored' if a not in dt and b not in dt else ('A' if dt.get(a,H)<dt.get(b,H) else 'B')
        o=labels[a]=dict(a=a,b=b,k=active(b),anchor=t,exitA=dt.get(a),exitB=dt.get(b),first=state)
        if state!='B':continue
        d=dt[b];end=dt.get(a,H);r=E[a][-1];k=active(b)
        options=[(val(r,j)%4,val(r,j+1)%4,1-j//2) for j in (1,3)]
        assert [c for f,g,c in options]==[1,0]
        o.update(end=end,window=end-d-1,options=options,new=[],other=[],use=[],all_assembly=0,viaB=0,viaK=0,viaKnew=0)
        plans[d].append(a)
        assert b not in queries
        queries[b]=a
    occ={};stack=defaultdict(list);poss=defaultdict(set)
    births={};f=rows(key,'flux.bin',10);ev=iter(enumerate(rows(key,'events.bin',8),1))
    head=next(ev,None)
    def inventory(i,k):return len(stack[i,k])
    # State immediately after the exit tick. Deduct the exiting ID even if a resource event also occurred.
    def at_loss(a,t):
        o=labels[a];b=o['b'];k=o['k'];center=E[a][1];ns=near(center);assert occ[center]==a and b not in [occ.get(x) for x in ns]
        matched=[occ[x] for x in ns if x in occ and active(occ[x])==k]
        own=sum(E[q][2]==a for q in matched); stock=sum(inventory(x,k) for x in ns+[center])
        o.update(backup=own,external=len(matched)-own,stock=stock,strict=not(matched or stock))
        o['alternate']=any(f!=k for f,g,c in o['options'])
        o['spare_before']=sum(x in occ and E[occ[x]][2]==a for x in ns)
    def material(n,e):
        t,op,x,y,k,i,g,r=e
        if op==0:
            assert occ[x]==i and active(i)==k
            stack[y,k].append((t,i,g,r,x));poss[y,k].add(i)
            if i in births:births[i]['activations']+=1
            return
        u=(x,k) if op in (1,2) else (y,k)
        size=len(stack[u]);who=poss[u];tag=stack[u].pop()
        if not stack[u]:poss[u]=set()
        assert tag[1] in who
        if op==1:
            stack[y,k].append(tag);poss[y,k].update(who);return
        if op==2:return
        assert op==3 and (t,*tag,i,g,r,y)==next(f)
        a=occ[x];assert E[i][2]==a and E[i][0]==t
        source=tag[1];made=tag[0]
        if i in valid:
            assert size==1 and who=={labels[a]['b']} and source==labels[a]['b']
            valid.remove(i)
        if a not in labels or labels[a]['first']!='B':return
        o=labels[a];d=o['exitB']
        if not d<t<o['end']:return
        o['all_assembly']+=1
        if k==o['k']:
            if source==o['b']:cat='old_B'
            elif made<=d:cat='other_stock'
            elif E[source][2]==a:cat='replacement' if E[source][0]>d else 'backup'
            else:cat='external'
            certain=size==1 and who=={source}
            o['use'].append([t,cat,certain,source,source in births and t<dt.get(source,H)])
            if source in births:
                assert cat=='replacement' and made>d
                m=births[source];m['used']+=1
                if t<dt.get(source,H) and certain:m['robust']+=1
        if active(i)==o['k']:
            p=E[i][3]
            selfmade=bool(p and E[p][2]==a and E[p][0]<d)
            one=dict(id=i,t=t,input=k,p=p,prior_self=selfmade,activations=0,used=0,robust=0)
            births[i]=one;o['new'].append(one)
        if source==o['b']:o['viaB']+=1
        if k==o['k']:o['viaK']+=1
        if k==o['k'] and made>d:o['viaKnew']+=1
    # Use the saved identities and the entire material ledger. Birth occurs after payment.
    for tick,same in itertools.groupby(frames,key=lambda row:row[0]):
        aa=list(same)
        while head and head[1][0]<tick:
            material(*head);head=next(ev,None)
        for t,op,i,s,*z in aa:
            if op==2:assert occ.pop(s)==i
            if op==0:occ[s]=i
        while head and head[1][0]==tick:
            material(*head);head=next(ev,None)
        for t,op,i,s,*z in aa:
            if op==1:
                assert s not in occ
                occ[s]=i
        for a in plans.get(tick,[]): at_loss(a,tick)
    while head:material(*head);head=next(ev,None)
    assert not valid and next(f,None) is None
    for o in labels.values():
        if o['first']=='B':assert 'strict' in o and len(o['use'])==o['viaK']
    return list(labels.values())
if __name__=='__main__':print(json.dumps({k:run(k) for k in inputs},separators=(',',':')))
