"""Post hoc projection onto successful archive entries; not a counterfactual world."""
import sys,json,itertools,struct,hashlib
from pathlib import Path
assert __debug__
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'yuan-foundations/c0-context-20261210-v1'
D=root/'runs/64_S'
def load(name,expected):
    raw=(D/name).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==expected
    return struct.iter_unpack('<8Q',raw)
def unpack(q):return ''.join(str((q>>(3*i))%8) for i in range(8))
def act(s):return int(s[0])%4
def out(s,c):return int(s[3-2*c])%4*4+int(s[4-2*c])%4
def combine(a,p,c):
    if p is None:return a
    l,r=(a,p) if c else (p,a)
    return ''.join(l[int(i)] for i in r)
A={0:None};birth={};parents={};choices={};tape=[];death={}
for line,(t,o,i,x,a,p,z,r) in enumerate(load('lineage.bin','e6cd571230648423c591e6b474325426007b1e4a1ea3c5690e009e4bcdd811f8'),1):
    if o==2:
        death[i]=t
        continue
    A[i]=unpack(r);birth[i]=t;parents[i]=(a,p)
    if o:
        choices[i]=[j for j in [0,1] if out(A[a],j)==z and combine(A[a],A[p],j)==A[i]]
        assert choices[i]
        tape.append((t,'assembly',line,a,p,i,z))
for line,(t,o,x,y,k,a,z,r) in enumerate(load('events.bin','9b65168e123d85351e4288ecb55ada8b89ee6974cf62e4921c42a0573311b1d0'),1):
    if o==0:
        assert A[a]==unpack(r) and act(A[a])==k
        tape.append((t,'activation',line,a,0,0,k))
tape.sort()
def project(b,alt):
    changed={b:alt};links={b:[]};examined=0
    for t,op,line,a,p,i,z in tape:
        if t<=birth[b] or (a not in changed and p not in changed):continue
        examined+=1
        U,V=changed.get(a,A[a]),changed.get(p,A[p])
        if op=='activation':
            diff={act(U)}
        else:
            diff={out(U,k) for k in choices[i]}
            assert out(A[a],choices[i][0])==z
        if diff!={z}:
            return dict(status='changed' if z not in diff else 'ambiguous_output',tick=t,line=line,
                op=op,actor=a,partner=p,original=z,alternative=sorted(diff),origin=b,examined=examined,
                parent_links={uid:links[uid] for uid in [a,p] if uid in changed},old_reader=A[a],alt_reader=U)
        if op=='assembly':
            rewritten={combine(U,V,k) for k in choices[i]}
            if len(rewritten)>1:
                return dict(status='ambiguous_rule',tick=t,line=line,examined=examined)
            new=rewritten.pop()
            if new!=A[i]:
                changed[i]=new
                links[i]=[j for j in [a,p] if j in changed]
    return dict(status='no_distinct_output_in_observed_successes',examined=examined,altered_rules=len(changed))
pairs=[(32432,35202),(33794,35297),(36816,39171)]
result={}
for early,late in pairs:
    result[late]={'natural':project(late,A[late]),'replace_with_earlier':project(late,A[early])}
    assert result[late]['natural']['status']=='no_distinct_output_in_observed_successes'
    if late==39171:
        a,p=parents[late]
        assert (a,p)==(37290,36390) and choices[late]==[0]
        for key,q in [('alter','10723456'),('sham','10763254')]:
            alts=[i for i in birth if birth[i]<birth[late]<death.get(i,8388608) and A[i]==q]
            assert alts
            r=combine(A[a],q,0)
            result[late][key]=dict(q=q,existing_ID=alts[0],count=len(alts),write=r,projection=project(late,r))
print(json.dumps(result,separators=(',',':')))
