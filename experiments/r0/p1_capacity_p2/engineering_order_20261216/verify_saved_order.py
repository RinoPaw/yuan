"""Saved E evidence only. Python standard library. No RNG, sampler, or original runner."""
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import json
import sys
import tarfile

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
root, raw = map(Path, sys.argv[1:])
native = root / 'native_engineering_20261216'
v2 = native / 'v2'
digest = lambda b: sha256(b).hexdigest()
assert digest(raw.read_bytes()) == '74299a3cf18c4323f6edbf75f42a7202114639be3322f4bc83b6b4f14eede55b'
assert digest((v2/'RAW_OUTPUT_SHA256SUMS').read_bytes()) == '7d470f4cca7a0acd0ec747daf4990463d60cf3cdc1e3104dbd7bad9380009ea3'
assert digest((v2/'SOURCE_SHA256SUMS').read_bytes()) == '940074b4e870122afe3d377a7ec8ea509a5aa47bcce73ff6fde065a06201a649'
data = {}
mtime = {}
with tarfile.open(raw, 'r|gz') as t:
    for m in t:
        if not m.isfile():
            continue
        assert m.name not in data
        data[m.name] = t.extractfile(m).read()
        mtime[m.name] = int(m.mtime)

def utc(x):
    return datetime.fromtimestamp(x, timezone.utc).strftime('%H:%M:%SZ')

def sums(b):
    rows = [line.split() for line in b.decode().splitlines()]
    d = {n:h for h,n in rows}
    assert len(d) == len(rows)
    return d

a1 = sums(data['SOURCE_SHA256SUMS'])
a2 = sums((v2/'SOURCE_SHA256SUMS').read_bytes())
assert a1.keys() == a2.keys() and len(a1) == 8
assert {n for n in a1 if a1[n] != a2[n]} == {'native_l8_run.cpp','l8_reference.hpp'}
for n in a1:
    assert digest(data[n]) == a1[n]
    if n.startswith('lhidden/'):
        b = (root/n).read_bytes()
        assert data[n] in (b, b + b'\n')
    else:
        assert (native/n).read_bytes() == data[n]
    b = (v2/n).read_bytes() if a1[n] != a2[n] else data[n]
    assert digest(b) == a2[n]
out = sums((v2/'RAW_OUTPUT_SHA256SUMS').read_bytes())
assert len(out)==78 and set(out)=={n for n in data if n.endswith(('.physical','.trace','.observer'))}
for n,h in out.items():
    assert digest(data[n])==h
err=[n for n in data if n.endswith('.err')]
assert len(err)==68 and all(not data[n] for n in err)
print('v1->v2 sources: 8+8 matched; modified=runner,reference; saved payload SHA=78/78; v1 empty stderr=68')
for group in ('e3/', 'e3/replay_', 'e4/'):
    ts=[t for n,t in mtime.items() if n.startswith(group)]
    print('v1',group,'files',len(ts),'mtime UTC',utc(min(ts)),utc(max(ts)))
assert max(t for n,t in mtime.items() if n.startswith('e3/')) < min(t for n,t in mtime.items() if n.startswith('e4/'))
log=(v2/'ENGINEERING.log').read_text().splitlines()
assert log[:14]==data['ENGINEERING.log'].decode().splitlines()
assert log[12:14]==['E3_REFERENCE_PASS','E4_REFERENCE_PASS']
assert all('replay PASS' in z for z in log[6:12])
assert data['audit.log']==(v2/'audit.log').read_bytes()
print('v2 log: E3 pairs 6, saved replay records 6, E3 marker precedes E4 marker; no per-file v2 timestamps inferred')

edges = [(i,j,d) for i in range(64) for j,d in ((i+1,0),(i+8,3))
         if j<64 and (d==3 or i%8<7)]
idx = {(i,j):e+64 for e,(i,j,d) in enumerate(edges)}
inside = {i for i in range(64) if 0<i//8<7 and 0<i%8<7}
assert len(edges)==112
MAT = frozenset(range(1,9))
ACT = frozenset(range(5,9))
P = MAT - ACT
def adjacent(i,d):
    assert 0<=d<4
    j=i+(1,-8,-1,8)[d]
    assert (min(i,j),max(i,j)) in idx
    return j
def inventory(seq):
    return [sum(z in MAT for z in seq),seq.count(9),seq.count(10),sum(z in ACT for z in seq)]

def scan(x,model):
    assert len(x)==176 and max(x[:64])<=10 and max(x[64:])<=9
    free=[set(range(((2+int(z in ACT)),2,3)[model])) if z in MAT else set() for z in x[:64]]
    deg=[0]*64
    whole=inventory(x[:64])
    reg=inventory([x[i] for i in inside])
    E=12*whole[3]-4*whole[2]
    K=B=0
    open_pairs=[]
    for e,(i,j,d) in enumerate(edges,64):
        a,b=x[i],x[j]
        both=a in MAT and b in MAT
        ok=both and (a-1)%4!=d and (b-1)%4!=(d+2)%4
        K+=ok
        if both:
            E-=3 + 13*ok + 12*(ok and a in ACT and b in ACT)
        elif (a in MAT and b in (9,10)) or (b in MAT and a in (9,10)):
            E-=2
        if x[e]:
            assert ok
            p,q=divmod(x[e]-1,3)
            free[i].remove(p)
            free[j].remove(q)
            deg[i]+=1
            deg[j]+=1
            B+=1
        elif both:
            open_pairs.append((i,j,ok))
    obs=[0,0,0]
    for i,j,ok in open_pairs:
        count=len(free[i])*len(free[j])
        obs[0]+=count
        obs[1]+=int(count!=0)
        obs[2]+=count*ok
    return [E,K,B,*whole,*reg],obs,deg.count(3)

# Derive the next state only for an accepted key already present in an archived trace.
def saved_key(x,k,i,d,u):
    assert 0<=k<=6 and 0<=i<64 and (u==0 or k==6)
    z=x[i]
    if k==0:
        j=adjacent(i,d)
        assert z and not x[j]
        x[i],x[j]=0,z
    elif k==1:
        assert z in MAT and 0<=d<4 and (z-1)%4!=d
        x[i]=d+1+4*int(z in ACT)
    elif k==2:
        assert z in MAT and d==0
        x[i]+=4 if z in P else -4
    elif k==3:
        j=adjacent(i,d)
        assert (z in P and x[j]==9) or (z in ACT and x[j]==10)
        x[i]+=4 if z in P else -4
        x[j]=19-x[j]
    elif k==4:
        boundary=(1,2,3,4,9,10)
        assert i not in inside and 0<=d<=6
        if d==6:
            assert z in boundary
            x[i]=0
        else:
            assert z==0
            x[i]=boundary[d]
    elif k==5:
        j,t=adjacent(i,d//4),adjacent(i,d%4)
        assert j!=t
        if z in P:
            assert x[j]==9 and not x[t]
            x[i],x[j],x[t]=10,0,z+4
        else:
            assert z==10 and not x[j] and x[t] in ACT
            x[i],x[j],x[t]=x[t]-4,9,0
    else:
        j=adjacent(i,d)
        assert 0<=u<9
        loc=idx[min(i,j),max(i,j)]
        code=1+(u if i<j else (u%3)*3+u//3)
        assert x[loc] in (0,code)
        x[loc]=code-x[loc]

# Same 8-byte little-endian fold as the serialized event hash; fast path for small words.
MASK=2**64-1
PRIME=1099511628211
P8=pow(PRIME,8,2**64)
H0=1469598103934665603
def hash_event(h,event,state):
    for byte in event[0].to_bytes(8,'little'):
        h=((h^byte)*PRIME)&MASK
    for z in (*event[1:],*state):
        h=((h^z)*P8)&MASK
    return h

def snapshots(prefix,arm,seed,count):
    lines=data[prefix+'.physical'].splitlines()
    assert len(lines)==count
    prev=[0]*40
    for ix,row in enumerate(lines):
        r=row.split()
        assert len(r)==356 and int(r[0])==5000*ix
        x=list(map(lambda t:int(t,16),r[1].decode()))
        v=list(map(int,r[2:42]))
        h=int(r[42])
        if ix==0:
            assert not any(x) and v==[0]*40 and h==H0 and int(r[43])==seed
        top,_,tri=scan(x,arm//2)
        assert v[:11]==top
        E,K,B=top[:3]
        M,F,W,A=top[3:7]
        xm,xf,xw,xa,C,S,w,q,dk,birth,death,acc,peak=v[11:24]
        assert (M,F,W,A)==(xm,xf-C,xw+C,C+S) and xa==0
        assert w==-20*xm+((24*xf-12*xw) if arm%2 else (6*xf+6*xw))
        assert E==w+q and K==dk and B==birth-death
        assert all(v[24+j]+v[28+j]==2*v[7+j] for j in range(4))
        assert acc==sum(v[32:40]) and v[38]==birth+death and v[39]==0
        assert peak>=tri and (arm//2!=1 or peak==0)
        assert all(v[j]>=prev[j] for j in (20,21,22,23,*range(32,40)))
        assert acc-prev[22]<=5000
        prev=v
        yield 5000*ix,x,v,h
    s=data[prefix+'.log'].decode().split()
    assert list(map(int,s[:3]))==[arm//2,arm%2,seed]
    assert list(map(int,s[4:19:2]))==[acc,birth,death,peak,C,S,w,q] and s[20]==r[1].decode()

on_count=0
for a in range(6):
    off,on=f'e3/a{a}_0',f'e3/a{a}_1'
    for suff in ('.physical','.trace'):
        assert data[off+suff]==data[on+suff]
    trace=[tuple(map(int,r.split())) for r in data[on+'.trace'].splitlines()]
    place=last=0
    state=[0]*176
    h=H0
    birth=0
    dport,dlegal=[0]*8,[0]*8
    total=[0]*3
    stat,obs,_=scan(state,a//2)
    for now,x,saved,stored_hash in snapshots(on,a,2026121673+a,21):
        while place<len(trace) and trace[place][0]<=now:
            t,k,i,d,u=event=trace[place]
            assert last<t<=now
            for j in range(3):
                total[j]+=obs[j]*(t-last)
            saved_key(state,k,i,d,u)
            top,new_obs,_=scan(state,a//2)
            if k in (2,3,5):
                dport[k]+=new_obs[0]-obs[0]
                dlegal[k]+=new_obs[2]-obs[2]
            birth+=top[2]>stat[2]
            stat,obs=top,new_obs
            h=hash_event(h,event,state)
            place+=1
            last=t
        assert h==stored_hash and state==x and saved[22]==place
    assert place==len(trace)
    for j in range(3):
        total[j]+=obs[j]*(100000-last)
    assert [100000,*total,birth,*dport,*dlegal]==list(map(int,data[on+'.observer'].split()))
    on_count+=place
    print('E3 arm',a,'accepted',place,'event hash checkpoints 21/21; observer 21/21')
print('E3 saved ON accepts',on_count,'pairs 6/6; OFF bytes exact incl RNG; distinct hash rows checked 126 (252 paired snapshots)')
records=json.loads(data['e4_totals.json'])
assert records==json.loads((native/'e4_totals.json').read_bytes()) and len(records)==6
for a in range(6):
    ends=[list(snapshots(f'e4/a{a}_{k}',a,2026121625+8*a+k,201))[-1][2] for k in range(8)]
    sums40=list(map(sum,zip(*ends)))
    assert records[a]==dict(arm=a,chains=8,proposals=8000000,snapshots=1608,
        accepted=sums40[22],birth=sums40[20],death=sums40[21],
        tri_peak=max(r[23] for r in ends),tri_chains=sum(r[23]>0 for r in ends),
        net_C=sums40[15],S=sums40[16],slots=sums40[32:])
print('E4 48 chains: 9648 saved checkpoints; 6 aggregates; no E4 event trace, no per-event replay')
print('STATIC_PAYLOAD_MATCH; no chain executed; chronology/signoff not certified')
