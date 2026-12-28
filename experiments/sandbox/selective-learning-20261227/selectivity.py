"""Selective recording and retrieval | prospective development assay.
Usage: python3 -B selectivity.py ENGINE_DIR NEW_OUTPUT_DIR SWITCH_DIR
Only stdlib. A separate observer prices operations in 1/64 units. The
installed simulator and the previous study are not modified.

1. Can an individual economize on learning using its own observations?
Compare event-triggered access with querying every step. Separately ask
whether protecting only skills found after a costly search improves continued
production and the ability to learn again. The two decisions are distinct.
2. Freeze this script and all inputs before scoring. Use 384 new development
units (100000..100383), balanced start order, following the prior hidden
two-switch process in each of two settings. Same initial conditions, cue
opportunities, hidden changes and outages across strategies and price points.
Do not pool arms as replicates. All 114 exposures count even when a body
has stopped. The diagnostic energy savings are separate from intake.
Primary: contrast setting, reference prices. Harder setting: matched.
Retain every failure. The original joint endpoint at 146 is required:
at least two new M births after step 16, active M at 130, actual late
read/write part production, E and F known before test and both used.
3. Primary comparisons: miss vs hold (when to read), hard vs miss (what
to protect), hard vs easy (reverse the value of long search). Additional
checks: fixed every-other reads, fixed single cue, simple energy reserve,
no memory and a free-recording diagnostic. Claim an advantage only if the
paired difference exceeds 2 paired SE in the primary condition; describe
ties, differences and all other checks. A cheaper rule with equal or worse
learning does not establish increased viability. A gain only at one price
does not establish general superiority. If the old-price strategies deviate
from the prior engine, stop and investigate. No hyperparameter fitting.
4. Memory is finite and in the same body. The storage locations, cost
schedule and credit rules are hand-built. This tests dependence on memory
and allocation under scarcity, not invention of a learning algorithm.

The previous cost of 1 per actual tag change per copy, 1 per operation,
1 per assembly and 1 per signal shared to a standby is preserved. Reference
adds 1/8 per decision lookup, 1/8 per changed active motor association,
1/64 per nonzero tag per physical copy per step. These are chosen model
prices, not estimated. Old: none of those three surcharges. High: double
all three. Writes to an identical value never consume a record credit.
A direct store has no decision lookup. The old engine's processing fee
pays for sensing and issuing an operation; surcharge only during C,D.
After that window all rules use the unchanged new-learning test.
"""
import sys, csv, random, json, gzip, math, itertools, statistics
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[3]).resolve()))
import switch as prev
from machine import Body
engine=prev.engine
D=Path(sys.argv[2])
N=384
ARMS=('native','hold','miss','alternate','one','reserve','hard','easy','gift')
PLACES=('contrast','matched')
PRICES={'old':0,'reference':1,'high':2}
BASE=64
class Priced(Body):
    def total(self):
        return BASE*self.e+self.frac
    def charge(self,fee):
        if self.total()<fee: return False
        self.e,self.frac=divmod(self.total()-fee,BASE)
        return True
    def use(self,cue,flow,token,sealed,disconnected):
        if cue not in ('C','D'):
            return super().use(cue,flow,token,sealed,disconnected)
        # Only the active cell and actual sensory outcome enter decisions.
        action=self.act(cue)
        op=super().use(cue,flow,token,sealed,True)
        k='CD'.index(cue)
        mode=self.arm
        mem=self.rack['R3']
        rent=sum(int(v!=0) for part in mem for v in part.data)*self.price
        forgotten=0
        if not self.charge(rent):
            forgotten=1
            for part in mem: part.data=(0,0)
            rent=0
        tag=-1
        ask=read=stop=blocked=change=0
        nextval=None
        if op['paid'] and action!=None:
            rich=mode in ('hard','easy','gift')
            active=bool(mem) and mode!='native' and (mode!='one' or k==self.side)
            ask=int(active and (rich or mode=='hold' or
                   (mode=='alternate' and self.parity==0) or
                   (mode in ('miss','reserve','one') and not flow)))
            if ask and self.charge(8*self.price):
                read=1
                tag=mem[0].data[k]
            if active:
                if rich and read:
                    # 0 search, 1 one advance, 2 at least two,
                    # 3 protected, 4 pending retry.
                    if flow:
                        valuable=(tag==2) if mode!='easy' else (tag in (0,1))
                        nextval=3 if valuable or tag in (3,4) else 0
                    elif tag==3:
                        stop=1
                        nextval=4
                if not rich:
                    stop=int(tag==1 and not flow)
                    nextval=flow
            if not stop:
                src,value=self.signal(action,flow)
                op['writer']=src
                if value!=None:
                    if value!=action and not self.charge(8*self.price):
                        blocked=1
                    else:
                        p,i=self.sense(cue)
                        v=list(p.data)
                        v[i]=value
                        p.data=tuple(v)
                        op['value']=value
                        change=int(value!=action)
            if rich and read and not flow and change:
                nextval=2 if tag in (1,2) else 1
        self.request=nextval
        self.obs=[ask,read,tag,stop,change,blocked,rent,forgotten]
        return op
    def store(self,cue):
        k='CD'.index(cue)
        val=self.request
        if val==None:
            return 0,0,0
        dest=[p for p in self.rack['R3'] if p.data[k]!=val]
        fee=0 if self.arm=='gift' else len(dest)*BASE
        if (fee and self.arm=='reserve' and val==1 and self.total()<fee+BASE) or not self.charge(fee):
            return 0,0,len(dest)
        for p in dest:
            pair=list(p.data)
            pair[k]=val
            p.data=tuple(pair)
        return fee,len(dest),0

def simulate(seed,d,tape,mode,price):
    import copy
    b=copy.deepcopy(seed)
    b.__class__=Priced
    b.arm=mode
    b.frac=0
    b.price=price
    b.side=d['id']%2
    stats=Counter()
    path=[]
    for j,(z,target,dry,jump,u) in enumerate(tape):
        t=j+17
        c='CD'[j%2]
        b.parity=(j//2+b.side)%2
        begin=b.total()
        r=engine.span(b,'abundant',{c:-1 if dry else target},t,t)[0]
        fee,edits,refused=b.store(c)
        ask,read,tag,stop,change,blocked,rent,forgotten=b.obs
        spend=fee+8*price*(read+change)+rent
        regular=BASE*(r[4]+int(bool(r[11]))+int(bool(r[13])))
        assert begin+192*r[3]-regular-spend==b.total()>=0
        assert r[3]==int(not dry and r[2]==target)
        assert not change or (r[10] not in (r[2],None) and not stop)
        if r[11] and r[11][0]=='M' and r[11][8]=='01': stats['turns']+=1
        stats.update(income=r[3],writes=edits,refused=refused,attempts=ask,reads=read,stops=stop,
                     updates=change,blocked=blocked,forgotten=forgotten,log_fee=fee,
                     read_fee=read*8*price,update_fee=change*8*price,upkeep=rent,total=spend,
                     regular=regular,unpowered=1-r[4],unread=int(r[2] is None))
        path.append([prev.pack(r),b.obs,b.request,fee,edits,refused,b.total()])
    stats['ready']=int(engine.code(b.part('M'))=='01' and stats['turns']>=2)
    stats['reserve130']=b.total()
    goal=dict(zip('EF',map(int,d['ef'])))
    tail=engine.span(b,'abundant',goal,131,144)
    test=(b.act('E'),b.act('F'))
    tail+=engine.span(b,'abundant',goal,145,146)
    assert test==(tail[14][2],tail[15][2])
    stats['prod']=int(any(r[11] and r[11][0]!='M' and r[11][3] not in ('0M','16M') for r in tail))
    stats['ef']=int(test==tuple(map(int,d['ef'])) and tail[14][3] and tail[15][3])
    stats['joint']=stats['ready']*stats['prod']*stats['ef']
    stats['short']=int(stats['unpowered']>0)
    return stats,path,[prev.pack(r) for r in tail]

KEYS='joint ready prod ef income writes refused attempts reads stops updates blocked forgotten log_fee read_fee update_fee upkeep total regular reserve130 turns unpowered unread short'.split()
PAIRS=[('miss','hold'),('hard','miss'),('hard','easy'),('miss','alternate'),('miss','one'),
       ('miss','native'),('miss','reserve'),('gift','hard'),('gift','miss'),('hold','native')]
def main():
    D.mkdir()
    rng=random.Random('selective-recording-v1-balance')
    starts=[0,1]*(N//2)
    rng.shuffle(starts)
    data={}
    verified=0
    with gzip.open(D/'events.jsonl.gz','wt',compresslevel=2) as f,(D/'cases.csv').open('w',newline='') as out:
        def save(x): f.write(json.dumps(x,separators=(',',':'))+'\n')
        w=csv.writer(out)
        w.writerow(['unit','place','price','mode']+KEYS)
        for i in range(N):
            d=prev.draw(100000+i,starts[i])
            b=engine.fork(d['uv'])
            initial=engine.span(b,'abundant',dict(zip('UV',map(int,d['uv']))),1,16)
            assert b.e==26 and not b.stock
            save(['unit',d,initial])
            for place in PLACES:
                tape=list(prev.world(d,place,2))
                save(['environment',place,tape])
                for label,p in PRICES.items():
                    for m in ARMS:
                        s,trace,tail=simulate(b,d,tape,m,p)
                        if label=='old' and m in ('native','hold','miss'):
                            ref,r,tt=prev.run(d,tape,'native' if m=='native' else 'hold')
                            assert all(s[k]==ref[k] for k in ('joint','ef','ready','prod','income','turns'))
                            assert all(a[0][1:4]==x[0][1:4] and a[-1]==BASE*x[-1] for a,x in zip(trace,r,strict=True))
                            assert tt==tail
                            verified+=1
                        data[i,place,label,m]=s
                        save(['arm',label,m,trace,tail])
                        w.writerow([i,place,label,m]+[s[k] for k in KEYS])
            if (i+1)%48==0: print(i+1,flush=True)
    board={}
    for place,label in itertools.product(PLACES,PRICES):
        group={m:[data[i,place,label,m] for i in range(N)] for m in ARMS}
        values={m:{k:sum(r[k] for r in v) for k in KEYS} for m,v in group.items()}
        pairs={a+'_'+b:{k:prev.delta([x[k]-y[k] for x,y in zip(group[a],group[b])])
                        for k in ('joint','income','total','ready','log_fee','short')} for a,b in PAIRS}
        board[place+'_'+label]=dict(values=values,pairs=pairs)
    report=dict(n=N,branches=len(data),verified=verified,python=sys.version,energy_unit=BASE,groups=board)
    (D/'result.json').write_text(json.dumps(report,indent=2)+'\n')
    print('complete',len(data),verified,flush=True)

if __name__=='__main__': main()
