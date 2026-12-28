from pathlib import Path
import itertools as it, json, struct,subprocess,hashlib,csv
from collections import Counter,defaultdict
assert __debug__
def get(name):return json.loads(Path(name+'.json').read_text())
audit=get('audit');tools=get('toolchain');cohort=get('cohort')
def perm(u):return tuple(map(int,format(u,'08o')[::-1]))
def pack(v):return int(''.join(map(str,v[::-1])),8)
def F(v):return tuple(x%4 for x in v[:5])
def comp(a,p,c,mode):
 if mode==3:return tuple(a[p[a.index(i)]] for i in range(8))
 return tuple(a[p[i]] if c else p[a[i]] for i in range(8))
jobs=[];probes={};trace={}
for key,things in tools.items():
 if not things:continue
 L=int(key[:2]);mode={'S':2,'J':3}[key[-1]]
 def getbin(f,n):
    raw=(Path('raw/runs')/key/(f+'.bin')).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==get('inputs')[key][f+'.bin']
    return list(struct.iter_unpack('<'+str(n)+'Q',raw))
 life=getbin('lineage',8);flux=getbin('flux',10);events=getbin('events',8)
 creation={r[2]:r for r in life if r[1]!=2}
 for a,p,b,i,*_ in things:
    h=next(h for h in audit[key]['hits'] if h['actor']==a and h['part']==b)
    x,y,z,w=h['sites']; A,B,_,P=map(perm,h['rules']);k=h['required_active'];g=h['kind']
    t,ta,u=h['ticks']
    assert creation[p][4]==a and creation[b][4:6]==(a,p)
    possible=[c for c in range(2) if comp(A,P,c,mode)==B and (A[3-2*c]%4)*4+A[4-2*c]%4==creation[b][-2]]
    # If the choice is ambiguous, derive it from the onset RNG path in an earlier verified local export.
    if len(possible)==1:c=possible[0]
    else:
        draw=Path('draws.bin')
        assert hashlib.sha256(draw.read_bytes()).hexdigest()=='37868637f74410a35751862b356d7c456aad6fca5b33db2dd8189a7d7260b3a6'
        offset=0 if L==32 else 1024*32*32
        with draw.open('rb') as f:
            f.seek(4*(offset+t-1024*L*L));c=struct.unpack('<I',f.read(4))[0]>>1&1
        assert c in possible
    group=defaultdict(lambda:[[],[]])
    for V in it.permutations(range(8)):
        if V==P or F(V)!=F(P):continue
        dist=sum(x!=y for x,y in zip(V,P))
        typ=comp(A,V,c,mode)[0]%4!=k
        group[dist][int(typ)].append(V)
    arms={'original':P,'skip':None,'self':A}
    feasible=[d for d,gp in group.items() if all(gp)]
    if feasible:
        control,change=group[min(feasible)]
        arms.update(sham=min(control),change=min(change))
    jobs.append(' '.join(map(str,[L,mode,a,b,p,x,y,z,w,k,g,t,u,pack(A),pack(B),pack(P),len(arms)])))
    label=key+'_'+str(a)
    probes[label]=dict(p=p,b=b,t=t,u=u,c=c,A=A,P=P,counts={d:[len(i),len(j)] for d,(i,j) in group.items()},arms={})
    for name,V in arms.items():
        I=A if V==None else comp(A,V,c,mode)
        jobs.append(f'{name} {4294967295 if V==None else pack(V)} {pack(I)}')
        probes[label]['arms'][name]=dict(read=V,written=I,changed_recipe=F(I)[1:]!=F(B)[1:])
    used=[v for v in flux if t<v[0]<=u and creation[v[6]][4]==a]
    trace[label]=[len(used),sum(v[7]//4==k for v in used),sum(v[2]==b for v in used),sum(t<v[0]<=u and v[1]==0 and v[5]==b for v in events),b,ta]
assert len(probes)==9
payload='\n'.join(jobs)+'\n'
Path('probe.txt').write_text(payload)
r=subprocess.run(['./intervention'],input=payload,text=True,stdout=subprocess.PIPE,check=True)
Path('observed.txt').write_text(r.stdout)
fields='choice rule kind changed at empty stock free source activated total same_k from_B B_activations rng'.split()
for line in r.stdout.splitlines():
 L,mode,a,tag,*vals=line.split();o=dict(zip(fields,map(int,vals),strict=True));key=L+'_'+{'2':'S','3':'J'}[mode]+'_'+a
 d=probes[key];p=d['arms'][tag]
 assert d['c']==o['choice'] and pack(p['written'])==o['rule']
 if tag=='original':
    assert o['at']==1 and o['stock']==1
    assert [o[k] for k in ['total','same_k','from_B','B_activations','source','activated']]==trace[key]
 elif not o['changed']:assert o==d['arms']['original']['out']
 p['out']=o
for name,d in probes.items():
 assert all('out' in p for p in d['arms'].values())
 print(name,'P=A',d['A']==d['P'],[(k,p['out']['kind'],p['out']['at'],p['out']['same_k'],p['out']['total'],p['out']['changed']) for k,p in d['arms'].items()])
Path('result.json').write_text(json.dumps(probes,indent=1)+'\n')
