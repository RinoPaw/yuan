"""Focused checks on the single short-listed case. Requires refine.py in this directory."""
import json
from pathlib import Path
from array import array
assert __debug__
v=json.load(open('refined.json'))['64_S']['38556']
h=next(h for h in json.load(open('audit.json'))['64_S']['hits'] if h['actor']==38556)
x,y,z,w=h['sites'];q=3090
assert [x,y,z,w]==[3091,3027,3092,3155] and h['current_partner']==0
tb,tv,tu=h['ticks'];d=h['exit_B'];T=4194304;H=2*T
assert d==8014624 and h['exit_A']==None
rs=[tuple(n>>i&7 for i in range(0,24,3)) for n in h['rules']]
a,b,m,p=rs
def comp(u,v):return tuple(u[i] for i in v)
assert m==a and a[0]%4==0 and b[0]%4==1 and comp(a,a)[0]%4==2
P=comp(a,b);assert P==comp(b,a) and P[0]%4==3 and comp(a,P)[0]%4==1
assert a[1]%4==3 and a[2]%4==0 and a[3]%4==1
def target(i,n):
    r,c=divmod(i,64)
    return ((r+[1,-1,0,0][n])%64)*64+(c+[0,0,1,-1][n])%64
arr=array('I')
with open('draws.bin','rb') as fp:fp.seek(T);arr.fromfile(fp,T)
def decode(t):
    v=arr[t-T];i=v>>12
    return i,target(i,(v>>10)&3),(v>>8)&3,(v>>2)&63,(v>>1)&1,v&1
neigh={y,z,w,q}
reset={j:[] for j in neigh};events=[]
for t in range(tu+1,H):
    i,j,k,e,c,out=decode(t)
    if out and i in neigh:reset[i].append(t)
    if (16<=e<24 and k==3) or (24<=e<40 and i in neigh and not out):events.append((t,i,j,e))
assert reset=={w:[7696606],y:[d],z:[7958321],q:[7963151]}
details=[r for r in v['detail'] if r['earlier']]
assert len(details)==8 and all(not r['feed'] for r in details)
left=[]
for r in details:
    t,opp,j=r['t'],r['partner_site'],r['dst']
    assert decode(t)==(x,j,decode(t)[2],decode(t)[3],1,0) and decode(t)[3]>=40
    if opp==z:
        assert r['earlier']==[8010138] and j==q and reset[q][-1]<8010138
        # q must still be empty at t, so it was empty when z was made: P=A.
        assert comp(a,a)[0]%4!=1
        continue
    assert opp==w and j==y and len(r['earlier'])==9
    assert all(reset[w][0]<s<d and decode(s)[1]==w for s in r['earlier'])
    # Trace all possible local activations after the old use, even ignoring stock and charge.
    reachable={y};hits=[]
    for s,i,target_site,e in reversed(events):
        if s>=t or target_site not in reachable:continue
        if e<24:reachable.add(i)
        else:hits.append([s,i])
    other=[]
    for s,i in hits:
        if i==w:
            assert s<reset[w][0]  # old occupant, not made by A
        elif i==y:
            # B cannot supply class 3 and no new occupant can disappear before t.
            assert b[0]%4!=3 and reset[y]==[d]
        elif i==z and s<reset[z][0]:assert m[0]%4!=3
        elif i==q and s<reset[q][0]:
            # At tu this site was empty. While M was opposite it, A could only make A^2.
            assert s<reset[z][0] and comp(a,m)[0]%4==comp(m,a)[0]%4!=3
        else:other.append([s,i])
    # If A made an activator different from itself in either lateral cell after
    # both last resets, its opposite must also be occupied. No site left for use.
    for s,i in other:
        assert s>d and i==z
        assert not any(decode(r0)[3]>=40 and decode(r0)[0]==x and decode(r0)[1]==z for r0 in range(reset[z][0]+1,reset[q][0]+1))
    left.append(dict(build=t,possible_return=r['possible_use'],preparations=r['earlier'],unresolved_lateral_draws=other))
assert [r['build'] for r in left]==[8030006,8087187,8092568,8206737,8238066,8256101]
print(json.dumps(dict(resets=reset,P=P,new=comp(a,P),remaining=left),indent=1))
