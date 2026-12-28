"""Hidden switches, development-only paired test. Python stdlib, no fitting.
Run python3 -B switch.py SIMULATOR_DIR NEW_DIRECTORY

1. Can the outcome of a previous retry, kept in expiring cells, affect a
   later decision under unannounced changes and support further learning?
2. Each of 384 fresh stream IDs is one matched unit. Run two environments,
   three coupled histories and eight control rules without changing initial
   resources. Primary setting: contrasting, two switches. Descriptive harder
   comparison: both regimes have the same marginal supply and jump rates.
   No external score, labels or future events reach the candidate. Before
   running, lock this file, parameters, endpoints and source hashes.
   Observe the high-confidence share in the last 12 times of blocks 2 and 3.
   Compare the same history with vs without that transition, sign toward
   the intermittent-availability state. Report both directions separately,
   plus missing states and the worst-case assignment of missing confidence.
   Improvement requires positive paired advantage in the joint endpoint
   vs BOTH native and paid hold, and a benefit vs masking the learned bit.
   Report paired counts and standard errors, not independent branch counts.
   Strong support only if all three mean differences exceed 2 paired SE.
3. A change in the bit without downstream improvement is not a functional
   advantage. If no matched response can be detected, the design does not
   establish context tracking. A loss rules out this controller in this
   setup, not all adaptive policies. Preserve every early failure and tie.
4. One body, no restart. Energy cost applies to every changed physical
   register. The externally supplied interpretation and exploration rule
   do not demonstrate autonomous invention of the update algorithm.

Start with the installed A engine and supplied U,V phase. Alternate C,D at
17..130. The first 32..44 and first 70..82 exposures delimit three blocks.
Initial order exactly balanced, independent of later outcomes. Pair histories
through paths SSS, STT, STS for each starting S, with T the
other regime. C,D hidden actions persist across boundaries. On each revisit
change to a different action with probability 0 or 0.10. A is independent
0.15 dropout; B is clear in contrasting, or stationary 0.15 dropout with
persistence 0.65 in matched. Contrasting A has fixed targets, B allows jumps;
matched allows jumps throughout. The same uniforms drive paired worlds.
At 131..144 alternate E,F for seven visits each. At 144 read both, test
at 145,146 with feedback only after the tested action. Joint pass requires
a locally made M at 130, at least two valid M births since t16 (excluding
t16), a new R or W made in the last phase, correct preread and actual use.
No formal seeds or search. Trial logs use common tape and counterfactuals.
"""
from pathlib import Path
import sys, json, random, csv, gzip, math, statistics, hashlib
from collections import Counter, defaultdict
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
import trial as engine
from machine import Body
D=Path(sys.argv[2])
N=384
ARMS=('native','hold','adaptive','low','half','reverse','free','label')
PLACES=('contrast','matched')
engine.SCRIPT='UV'*8+'CD'*57+'EF'*8
assert len(engine.SCRIPT)==146
class SwitchBody(Body):
    inhibit=False
    def use(self,cue,flow,token,sealed,disconnected):
        return super().use(cue,flow,token,sealed,disconnected or self.inhibit)

def draw(i,start):
    rng=random.Random('switch-dev-20261227-v1-unit-%04d'%i)
    return dict(id=i,start=start,uv=rng.choice(('12','21')),ef=rng.choice(('66','67','76','77')),
                cuts=(rng.randint(32,44),rng.randint(70,82)),actions=[rng.randrange(8),rng.randrange(8)],
                u=[(rng.random(),rng.randrange(1,8),rng.random(),rng.random()) for j in range(114)])

def world(d,place,n):
    ac=d['actions'][:]
    wet=[None,None]
    k,l=d['cuts']
    for j,(p,inc,q,coin) in enumerate(d['u']):
        flip=(n>=1 and j>=k) ^ (n==2 and j>=l)
        # 0: intermittent; 1: changing or clustered
        state=d['start']^int(flip)
        pos=j%2
        jump=j>=2 and p<(.10 if place=='matched' or state else 0.)
        if jump: ac[pos]=(ac[pos]+inc)%8
        gap=.15
        if state:
            if place=='contrast': gap=0.
            elif wet[pos]!=None: gap=.15*.35/.85 if wet[pos] else .65
        wet[pos]=q>=gap
        yield (state,ac[pos],int(not wet[pos]),int(jump),coin)

# R3 already exists, with two 3-bit cells. Only this pair holds the tags.
# code = 3*last_retry_succeeded + phase. Phase 0 search, 1 previously fed,
# 2 awaiting the result of a retry. No last retry yet starts at low.
def gating(arm,val,u,regime):
    if arm=='native': return False
    if arm=='hold': return val==1
    confidence,phase=divmod(val,3)
    if phase!=1: return False
    if arm=='label': return regime==0
    if arm=='half': return u<.5
    if arm=='low': return u<.25
    if arm=='reverse': confidence=1-confidence
    return bool(confidence or u<.25)

def update(b,arm,i,prev,stop,r):
    if arm=='native' or not r[4] or r[2] is None or not b.part('R3'):
        return 0,0
    high,phase=divmod(prev,3)
    hit=r[3]
    if arm=='hold':
        val=hit
    else:
        if phase==2: high=hit
        val=3*high+(1 if hit else 2 if stop else 0)
    dest=[p for p in b.rack['R3'] if p.data[i]!=val]
    charge=0 if arm=='free' else len(dest)
    if b.e<charge: return 0,len(dest)
    for p in dest:
        data=list(p.data)
        data[i]=val
        p.data=tuple(data)
    b.e-=charge
    return charge,0

def pack(r):
    item=r[11]
    return [r[0],r[2],r[3],r[4],r[5],r[6],r[8],r[9],r[10],item,r[12],r[13]]

def run(d,events,arm):
    b=engine.fork(d['uv'])
    b.__class__=SwitchBody
    initial=engine.span(b,'abundant',dict(zip('UV',map(int,d['uv']))),1,16)
    assert b.e==26 and b.part('M').tag=='16M' and not b.stock
    c=Counter()
    trace=[]
    cuts=d['cuts']
    bounds=(*cuts,114)
    for j,(z,target,dry,jump,coin) in enumerate(events):
        k=j%2
        cue='CD'[k]
        t=j+17
        a=b.act(cue)
        tag=b.part('R3')
        mem=tag.data[k] if tag else 0
        phase=mem%3
        high=mem//3
        stop=gating(arm,mem,coin,z if arm=='label' else None)
        for idx,bound in enumerate(bounds,1):
            if bound-12<=j<bound:
                c['hi'+str(idx)]+=int(tag!=None and a!=None and high==1)
                c['missing'+str(idx)]+=int(not tag or a==None)
        b.inhibit=stop
        e=b.e
        # The learned controller receives only the physical consequence.
        r=engine.span(b,'abundant',{cue:-1 if dry else target},t,t)[0]
        paid,unpaid=update(b,arm,k,mem,stop,r)
        assert e+3*r[3]-r[4]-int(r[11]!=None)-int(r[13]!=None)-paid==b.e
        assert a==r[2] and r[3]==int(a==target and not dry)
        if r[11] and r[11][0]=='M' and r[11][8]=='01': c['turns']+=1
        c['income']+=r[3]
        c['spend']+=paid
        c['denied']+=unpaid
        c['unpowered']+=1-r[4]
        c['unread']+=int(a is None)
        c['retry']+=int(stop and not r[3] and r[4] and a!=None)
        c['linked']+=int(arm in ('adaptive','free') and phase==1 and high and coin>=.25
                         and not r[3] and r[4] and a!=None and b.part('W'+str(a))!=None)
        if phase==2 and r[4] and a!=None:
            c['observed']+=1
            c['retry_paid']+=r[3]
        trace.append([pack(r),mem,int(stop),paid,unpaid,b.e])
    b.inhibit=False
    c['ready']=int(engine.code(b.part('M'))=='01' and c['turns']>=2)
    c['e130']=b.e
    efgoal=dict(zip('EF',map(int,d['ef'])))
    tail=engine.span(b,'abundant',efgoal,131,144)
    preread=(b.act('E'),b.act('F'))
    tail+=engine.span(b,'abundant',efgoal,145,146)
    assert preread==(tail[14][2],tail[15][2])
    c['prod']=int(any(r[11] and r[11][0]!='M' and r[11][3] not in ('0M','16M') for r in tail))
    c['ef']=int(preread==tuple(map(int,d['ef'])) and tail[14][3] and tail[15][3])
    c['joint']=c['ready']*c['prod']*c['ef']
    c['survived']=int(not c['unread'] and not c['unpowered'])
    return c,trace,[pack(r) for r in tail]

COLUMNS='income spend denied unpowered unread retry linked observed retry_paid turns ready e130 prod ef joint survived hi1 missing1 hi2 missing2 hi3 missing3'.split()
def delta(values):
    return dict(mean=statistics.mean(values),se=statistics.stdev(values)/math.sqrt(len(values)),
                win=sum(x>0 for x in values),loss=sum(x<0 for x in values),tie=values.count(0))

def main():
    D.mkdir()
    starts=[0,1]*(N//2)
    random.Random('switch-dev-20261227-v1-balancing').shuffle(starts)
    outcomes={}
    prefixes=0
    with gzip.open(D/'paths.jsonl.gz','wt',compresslevel=2) as f,(D/'observations.csv').open('w',newline='') as g:
        def save(x): f.write(json.dumps(x,separators=(',',':'))+'\n')
        w=csv.writer(g)
        w.writerow(['unit','place','path','start','arm']+COLUMNS)
        for i in range(N):
            d=draw(i,starts[i])
            save(['unit',d])
            for place in PLACES:
                previous={}
                for n in range(3):
                    events=list(world(d,place,n))
                    save(['environment',place,n,events])
                    for a in ARMS:
                        c,trace,tail=run(d,events,a)
                        if n:
                            cut=d['cuts'][n-1]
                            assert previous[a][:cut]==trace[:cut]
                            prefixes+=1
                        previous[a]=trace
                        outputs=[c[k] for k in COLUMNS]
                        outcomes[i,place,n,a]=c
                        w.writerow([i,place,n,d['start'],a]+outputs)
                        save(['history',a,trace,tail])
            if (i+1)%64==0: print('completed',i+1,flush=True)
    boards={}
    for place in PLACES:
        for n in range(3):
            b={}
            for a in ARMS:
                data=[outcomes[i,place,n,a] for i in range(N)]
                b[a]={key:sum(r[key] for r in data) for key in COLUMNS}
                if a!='adaptive':
                    b[a]['paired']={k:delta([outcomes[i,place,n,'adaptive'][k]-x[k]
                        for i,x in enumerate(data)]) for k in ('joint','income','spend','ready')}
            boards[place+str(n)]=b
    tracking={}
    for place in PLACES:
        for n in (1,2):
            for start in (0,1):
                key=place+str(n)+'_start'+str(start)
                sign=1 if (start^int(n==1))==0 else -1
                hk='hi'+str(n+1)
                mk='missing'+str(n+1)
                cases=[(outcomes[i,place,n,'adaptive'],outcomes[i,place,n-1,'adaptive']) for i in range(N) if starts[i]==start]
                diff=[sign*(x[hk]-y[hk])/12 for x,y in cases]
                lower=[v-(y[mk] if sign==1 else x[mk])/12 for v,(x,y) in zip(diff,cases)]
                upper=[v+(x[mk] if sign==1 else y[mk])/12 for v,(x,y) in zip(diff,cases)]
                tracking[key]=dict(n=len(cases),signed=delta(diff),lo=statistics.mean(lower),hi=statistics.mean(upper),
                       switch=sum(x[hk] for x,y in cases),stay=sum(y[hk] for x,y in cases),towardA=sign==1)
    result=dict(python=sys.version,n=N,branches=len(outcomes),prefixes=prefixes,boards=boards,tracking=tracking)
    (D/'results.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__': main()
