"""Feedback ambiguity | deterministic replay of paired development streams.

Question: Does an outage induce an unnecessary action change and thereby
prevent the same body from maintaining the ability to learn again?
Controls: native, fixed response, timed revisions, writing a bit without
using it, reading the other cue's bit, and reading the matching bit.
Compare receipts per 47 opportunities, a functioning maker at 64 and
fresh learning plus actual downstream production. All histories count.
Two planned comparisons are hold minus native and hold minus monitor.
For each regime report paired changes, including all failed opportunities.
A change in receipts alone cannot establish maintenance. An advantage
that reverses with longer outages or hidden changes is not general.
This is a constructed feedback rule with real memory/energy costs. It
does not demonstrate that a body invents the rule or autonomously allocates
storage. Nothing from the observer or generator is a teaching signal.

Python stdlib, 384 named development worlds. No training/calibration or
selection. All six regimes and six policies on each world. Initial stage
follows the installed simulator. New environment only at 17..63. Each cue's
correct action initially uniform over 0..7, changes with probability 0 or
0.10 on each revisit, uniformly to a different action. Unavailability is
zero, independent 0.15, or stationary 0.15 with persistence 0.65 per cue.
Two sources of change independent. Same uniforms across paired regimes.
At 64 the last targets stabilize, outages cease. At 77 read E,F and test
78,79 before feedback. End 83. Primary operational endpoint requires M
at 64, a product of that M by 83, and both E,F correct at both checks.
The primary environment comparison is iid unavailability plus change.
The clustered cases test sensitivity without changing parameters.

Run: python3 -B probe.py SIMULATOR_DIR NEW_OUTPUT_DIR
"""
import sys, json, gzip, csv, random, copy, itertools, hashlib
from pathlib import Path
from collections import Counter
from statistics import mean, stdev
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
import trial as model
D=Path(sys.argv[2])
N=384
ARMS=('native','fixed','paced','monitor','cross','hold')
REGIMES=list(itertools.product(('clear','iid','burst'),(0,1)))
def draw(i):
    rng=random.Random('availability-development-%05d'%i)
    return dict(uv=rng.choice(('12','21')),ef=rng.choice(('66','67','76','77')),
                init=[rng.randrange(8),rng.randrange(8)],
                moves=[(rng.random(),rng.randrange(1,8),rng.random()) for _ in range(47)])
def tape(d,pattern,changes):
    targets=list(d['init'])
    dry=[None,None]
    events=[]
    for j,(u,shift,z) in enumerate(d['moves']):
        k=j%2
        jump=(j>=2 and changes==1 and u<.10)
        if jump: targets[k]=(targets[k]+shift)%8
        prob=0 if pattern=='clear' else .15
        if pattern=='burst' and dry[k]!=None:
            prob=.65 if dry[k] else .15*.35/.85
        dry[k]=z<prob
        events.append(('CD'[k],targets[k],int(dry[k]),int(jump)))
    return events

def observe(body,mode,c,hit):
    # The physical R3 pair is otherwise unused through this horizon.
    # Never write if the requested amount of energy is unavailable.
    if mode not in ('hold','monitor','cross'): return 0,0
    k='CD'.index(c)
    dest=[p for p in body.rack['R3'] if p.data[k]!=hit]
    if len(dest)>body.e: return 0,len(dest)
    for p in dest:
        q=list(p.data)
        q[k]=hit
        p.data=tuple(q)
    body.e-=len(dest)
    return len(dest),0

def run(seed,d,times,mode):
    b=copy.deepcopy(seed)
    goals=dict(zip('UVEF',map(int,d['uv']+d['ef'])))
    rows=[]
    hist=Counter()
    previous={}
    for j,(c,target,dry,jump) in enumerate(times):
        t=17+j
        assert model.SCRIPT[t-1]==c
        k=j%2
        a=b.act(c)
        m=b.part('R3')
        bit=m.data[k] if m else 0
        alt=m.data[1-k] if m else 0
        stop=(mode=='fixed' or (mode=='paced' and (j//2)%2==0)
              or (mode=='hold' and bit==1) or (mode=='cross' and alt==1))
        # The controller has no path to targets, outage status or future rewards.
        # Only allow/disallow the existing write; the sensor sees just the intake.
        goals[c]=target
        visible={c:-1 if dry else target}
        before=b.e
        r=model.span(b,'no_cd' if stop else 'abundant',visible,t,t)[0]
        assert r[2]==a and r[3]==int(not dry and a==target)
        amount,miss=observe(b,mode,c,r[3])
        assert b.e==before+3*r[3]-r[4]-int(bool(r[11]))-int(bool(r[13]))-amount>=0
        hist['cost']+=amount
        hist['denied']+=miss
        hist['income']+=r[3]
        hist['wrong']+=int(a!=target)
        hist['no_read']+=int(a is None)
        hist['changes']+=jump
        hist['no_power']+=int(not r[4])
        if dry and a==target:
            hist['dry_correct']+=1
            hist['left']+=int(r[10]!=None and r[10]!=a)
        if c in previous and previous[c][1]==1:
            if jump:
                hist['changed_after_hit']+=1
                hist['stayed_after_change']+=int(b.act(c)==a)
            elif dry:
                hist['dry_after_hit']+=1
                hist['stayed_dry']+=int(b.act(c)==a)
        previous[c]=(target,r[3])
        rows.append([r,bit,alt,int(stop),amount,miss,b.e])
    hist['e63']=b.e
    hist['known']=sum(b.act(c)==goals[c] for c in 'CD')
    tail=model.span(b,'abundant',goals,64,64)
    p=b.part('M')
    ready=int(p!=None and model.code(p)=='01' and p.tag not in ('0M','16M'))
    tail+=model.span(b,'abundant',goals,65,83)
    formed=int(ready and any(r[11] and r[11][3]==p.tag for r in tail[1:]))
    predicted=tail[13][15][4:6]
    ef=int(predicted==d['ef'] and tail[14][3]==tail[15][3]==1)
    hist.update(ready=ready,formed=formed,ef=ef,joint=int(formed and ef))
    return hist,rows,tail

COLS='income known ready formed ef joint cost denied no_power no_read dry_correct left changes changed_after_hit stayed_after_change dry_after_hit stayed_dry wrong e63'.split()
def pair(x,y):
    delta=[a-b for a,b in zip(x,y,strict=True)]
    return dict(delta=mean(delta),se=stdev(delta)/len(delta)**.5,
        wins=sum(z>0 for z in delta),losses=sum(z<0 for z in delta),ties=delta.count(0))

def main():
    D.mkdir()
    buckets={(pat,h,m):[] for pat,h in REGIMES for m in ARMS}
    with gzip.open(D/'paths.jsonl.gz','wt',compresslevel=2) as f,(D/'observations.csv').open('w',newline='') as g:
        w=csv.writer(g)
        w.writerow(['unit','regime','change','arm']+COLS)
        def save(x): f.write(json.dumps(x,separators=(',',':'))+'\n')
        for i in range(N):
            d=draw(i)
            b=model.fork(d['uv'])
            first=model.span(b,'abundant',dict(zip('UV',map(int,d['uv']))),1,16)
            save(['initial',i,d['uv'],d['ef'],first])
            for pat,h in REGIMES:
                times=tape(d,pat,h)
                save(['tape',pat,h,times])
                for m in ARMS:
                    hist,rows,tail=run(b,d,times,m)
                    save(['arm',m,rows,tail])
                    w.writerow([i,pat,h,m]+[hist[k] for k in COLS])
                    buckets[pat,h,m].append(hist)
    result={}
    for pat,h in REGIMES:
        key=pat+str(h)
        result[key]={}
        for m in ARMS:
            data=buckets[pat,h,m]
            result[key][m]={k:sum(x[k] for x in data) for k in COLS}
        for baseline in ('native','monitor','cross','paced'):
            result[key]['vs_'+baseline]={k:pair([x[k] for x in buckets[pat,h,'hold']],
                 [x[k] for x in buckets[pat,h,baseline]]) for k in ('income','joint','ready','ef','known')}
    (D/'summary.json').write_text(json.dumps(dict(n=N,python=sys.version,boards=result),indent=2)+'\n')
if __name__=='__main__': main()
