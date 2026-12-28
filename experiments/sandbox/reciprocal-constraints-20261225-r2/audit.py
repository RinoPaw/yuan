"""Separate event reader. No imports from the simulator. Run without -O."""
from collections import Counter
import csv,hashlib,json,struct,statistics
from pathlib import Path
if not __debug__: raise SystemExit('Run without -O')
root=Path('results')
rows=list(csv.DictReader(open(root/'worlds.csv')))
ode=json.loads((root/'ode.json').read_text())
assert ode['passed'] and all(ode['checks'].values())
arms='full sham cut_A cut_B stock loss_A loss_B loss_both external_loss_A external_loss_B founders_only'.split()
seeds=range(912251001,912251017)
keys={(s,200,80,k) for k in arms for s in seeds}|{(s,o,5,'full') for o in (50,200,800) for s in seeds}
assert len(keys)==len(rows)==224
ea=2.52/1.372
eb=.672*ea/(1.2+ea)
assert max(abs(x-y) for x,y in zip(ode['eq'],[ea,eb]))<1e-12

def read(r):
    om,T,seed=map(int,(r['omega'],r['T'],r['seed']))
    k=r['arm']
    keys.remove((seed,om,T,k))
    ta,tb=round(ea*om),round(eb*om)
    a,b=round(.25*ta),tb
    if k.endswith('loss_A'): a=0
    if k.endswith('loss_B'): a,b=ta,0
    if k=='loss_both': a,b=0,0
    assert (a,b)==(int(r['A0']),int(r['B0']))
    n=a+b
    live=[set(range(1,a+1)),set(range(a+1,n+1))]
    ext=k.startswith('external')
    seen=n
    last=0.
    gone=None
    founders=n
    born=[0,0]
    dead=[0,0]
    after=[0,0]
    # Count a connected four-birth path entirely after the last founder exits.
    depth={}
    longest=0
    first_chain=None
    data=(Path('events')/r['file']).read_bytes()
    assert hashlib.sha256(data).hexdigest()==r['sha256']
    assert len(data)==17*int(r['events'])
    for t,op,i,src in struct.iter_unpack('<dBII',data):
        assert last<t<=T and op<4
        last=t
        j=op%2
        if op<2:
            seen+=1
            assert i==seen and k not in ('stock','loss_both','cut_'+'AB'[j])
            if ext:
                assert src==0
            else:
                assert src in live[1-j]
                if k=='founders_only': assert src<=n
                if gone is not None:
                    assert src>n
                    after[j]+=1
                    depth[i]=1+depth.get(src,0)
                    longest=max(longest,depth[i])
                    if longest>=4 and first_chain is None: first_chain=t
            born[j]+=1
            live[j].add(i)
        else:
            assert src==0
            live[j].remove(i)
            dead[j]+=1
            if i<=n:
                founders-=1
                if not founders: gone=t
            depth.pop(i,None)
    u,v=map(len,live)
    assert (u,v)==(a+born[0]-dead[0],b+born[1]-dead[1])==(int(r['A']),int(r['B']))
    assert founders==sum(i<=n for group in live for i in group)
    ok=int(2*u>=ta and 2*v>=tb)
    hand=int(bool(ok and not ext and gone is not None and min(after)>0 and longest>=4))
    return dict(seed=seed,om=om,T=T,arm=k,A=u,B=v,recovered=ok,leave_t=gone,
                int_A=0 if ext else born[0],int_B=0 if ext else born[1],
                ext_A=born[0] if ext else 0,ext_B=born[1] if ext else 0,
                death_A=dead[0],death_B=dead[1],after_A=after[0],after_B=after[1],
                max_depth=longest,chain_t=first_chain,handoff=hand)
audit=[read(r) for r in rows]
assert not keys
with (root/'audit.csv').open('x',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(audit[0]))
    w.writeheader()
    w.writerows(audit)
checks={}
summ={}
for name in arms:
    g=[r for r in audit if r['T']==80 and r['arm']==name]
    pos=name in ('full','sham','loss_A','loss_B')
    rec=sum(r['recovered'] for r in g)
    chain=sum(r['handoff'] for r in g)
    external=name.startswith('external')
    checks[name+'_recovery']=rec>=13 if pos or external else rec==0
    checks[name+'_handoff']=chain>=13 if pos else chain==0
    if pos or external:
        p='ext_' if external else 'int_'
        checks[name+'_sources']=all(min(x[p+'A'],x[p+'B'])>0 for x in g)
    summ[name]=dict(recovered=rec,handoff=chain,cleared=sum(r['leave_t'] is not None for r in g),
                    mean_A=statistics.mean(r['A'] for r in g),mean_B=statistics.mean(r['B'] for r in g),
                    min_depth=min(r['max_depth'] for r in g),max_depth=max(r['max_depth'] for r in g))
dig={(r['seed'],r['arm']):r['sha256'] for r in rows if r['T']=='80'}
checks['sham_exact']=all(dig[str(s),'full']==dig[str(s),'sham'] for s in seeds)
cal={}
for o in (50,200,800):
    subset=[r for r in audit if r['om']==o and r['T']==5]
    mu=[statistics.mean(r[f] for r in subset)/o for f in 'AB']
    cal[o]=dict(mean=mu,error=max(abs(a/b-1) for a,b in zip(mu,ode['t5'])))
checks['scale800']=cal[800]['error']<.10
full=[r for r in audit if r['arm']=='full' and r['T']==80]
tally=dict(passed=all(checks.values()),checks=checks,arms=summ,calibration=cal,
           events=sum(int(r['events']) for r in rows),worlds=len(rows),
           full_medians={n:statistics.median([r[n] for r in full if r[n] is not None] or [None])
                         for n in ('leave_t','chain_t','after_A','after_B','max_depth')})
(root/'summary.json').write_text(json.dumps(tally,indent=2)+'\n')
print('EVENT REVIEW',tally['passed'],tally['events'],[k for k,v in checks.items() if not v])
if not tally['passed']: raise SystemExit(21)
