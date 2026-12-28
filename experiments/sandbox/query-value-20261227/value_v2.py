"""When is looking up a past outcome worth the expense?
Prospective development assay. Python stdlib.
python3 -B value_v2.py ENGINE_DIR NEW_OUTPUT SWITCH_DIR

1. Test selection of paid recall in one body with ambiguous positive and
negative evidence and delayed consequences. Hold motor, identity, supply
opportunities and age rules fixed. A paid consultation that changed the
motor response is a proposed local proxy for value, not a reward oracle.
2. 384 fresh paired streams, dev IDs 300000..300383. Each of the eight
factor combinations and seven arms sees the same initial conditions,
target changes, opportunity and exploration uniforms within stream.
No training, tuning, formal seeds, dropout of dead bodies or resets.
Primary all-on. Joint endpoint follows the preceding test: own M at 130
and at least two post-initial M births, late construction of a learning
part and successful new learning of both actions measured at 144 before
feedback, verified by real use at 145,146. Earlier energy depletion and
missing records retained. Compare adaptive vs miss, all, masked, reflex.
A strong advantage requires paired mean above 2 SE over all four; report
disagreements, secondary settings, ties, absent opportunities and costs.
3. No advantage over fixed or immediate response limits this mechanism,
not all adaptive memory. All-vs-miss tests whether recall on successes
can change survival. On each fixed history compare how often a paid
hit lookup could detect a recent charge to the exact expectation under
the same count placed uniformly among affordable successful positions
within that cue. This observer statistic does not estimate survival
under another policy. It never feeds back.
4. A continuously paid tag in an existing finite cell is tested here.
Designers supply timing, routing, receipt matching, memory location,
update rule and prices. Do not infer autonomous metacognition.

Schedule U,V then C,D 17..130 then new E,F. As before two unannounced
regime switches, target hazard 0 or .1. There are TWO productive actions
per cue in every condition. The second is equally productive immediately.
At an actual switch to a new target, move both, with a new distinct
second port. F=1 makes wrong attempts pay with probability .10. O=1
blocks any receipt on .15 of opportunities. D=1 imposes three units of
delayed energy drain on a successful second port, capped at the energy
then available. No withdrawal of already used material. Delivery at
the start of the next global step, not before the user's action update.
The sensory receipt associates the previous cue, its action, actual
intake and energy charge. This exogenous one-step delay is an assumption.
No target, impending charge, regime or correctness given to decisions.
No learning credit uses the future. Last bill settles before E,F.

Code low two bits of each R3 cell: 0 neutral, 1 previous intake on this
still active action with no charge, 2 such an intake with charge. Route
bit 4 records whether the most recent paid hit lookup actually caused
a motor change. Tag edits cost one energy per changed physical cell
including spare. Upkeep 1/64 per nonzero cell, lookup and changed motor
each 1/8. Reading the exposed routing bit costs 1/64 on successes,
separate from value lookup. No lookup, no privileged access to the tag.
Ordinary updates use the existing physical W contacts. A read on a miss
can retain a previously good action for one more visit. A read on a hit
can route a previously charged action to its alternative contact. Paid
arms only differ in whether/when they open this route. No-use, always,
miss only, adaptive, masked low-probability, inverted and direct reflex.
The reflex never stores history and buys a separate motor operation when
a bill arrives. No unpaid rescue. Per-arm operations always counted.
"""
import sys,random,math,csv,json,gzip,hashlib
from pathlib import Path
from collections import Counter
from itertools import product
from copy import deepcopy
sys.path.insert(0,str(Path(sys.argv[3]).resolve()))
import switch as prev
from machine import Body
engine=prev.engine
D=Path(sys.argv[2])
N=384
ARMS=('native','miss','all','adaptive','masked','inverse','reflex')
GATES=('adaptive','masked','inverse')
TAGS=('miss','all')+GATES
MAIN=('miss','all','masked','reflex')
CASES=[''.join(x) for x in product('01',repeat=3)]
def make_world(i,start):
    d=prev.draw(300000+i,start)
    rng=random.Random('receipt-v1-%06d'%i)
    targets=d['actions'][:]
    alt=[(x+rng.randrange(1,8))%8 for x in targets]
    data=[]
    for j,(p,shift,q,coin) in enumerate(d['u']):
        k=j%2
        vol=start^(d['cuts'][0]<=j<d['cuts'][1])
        jump=bool(vol and j>=2 and p<.1)
        if jump:
            targets[k]=(targets[k]+shift)%8
            choices=[x for x in range(8) if x!=targets[k] and x!=alt[k]]
            alt[k]=rng.choice(choices)
        data.append([targets[k],alt[k],int(q<.15),int(rng.random()<.10),coin,int(jump)])
    return d,data

class Paid(Body):
    def balance(self):
        return 64*self.e+self.extra
    def charge(self,n):
        if self.balance()<n: return False
        self.e,self.extra=divmod(self.balance()-n,64)
        return True
    def edit(self,i,mask,bits):
        # Masked writes, no copying from a permanent store.
        writes=[p for p in self.rack['R3'] if (p.data[i]&mask)!=bits]
        if not self.charge(64*len(writes)):
            self.count['denied']+=len(writes)
            return 0
        for p in writes:
            v=list(p.data)
            v[i]=(v[i] & ~mask)|bits
            p.data=tuple(v)
        self.count['edits']+=len(writes)
        return len(writes)
    def settle(self,bill):
        if bill is None: return [0,0,0,0,0,0]
        c,a,hit,harm=bill
        drain=min(self.balance(),192*harm)
        self.charge(drain)
        self.count['drain']+=drain
        self.count['bills']+=harm
        self.count['clipped']+=int(drain<192*harm)
        attached=self.act(c)==a and a!=None
        fee=moved=sync=edited=0
        if self.arm in TAGS:
            tag=(1+harm) if (attached and hit) else 0
            edited=self.edit('CD'.index(c),3,tag)
        elif self.arm=='reflex' and attached and harm:
            # One extra operation at settlement, on the responsible cue.
            if self.charge(64):
                fee+=64
                _,v=self.signal(a,0)
                if v!=None and v!=a and self.charge(8):
                    fee+=8
                    cell,i=self.sense(c)
                    q=list(cell.data);q[i]=v;cell.data=tuple(q)
                    moved=1
                    parts=self.rack['R1']
                    if len(parts)==2 and self.charge(64):
                        fee+=64
                        p=list(parts[1].data);p[i]=v;parts[1].data=tuple(p)
                        sync=1
            self.count['reflex_fee']+=fee
            self.count['reflex_move']+=moved
        return [drain,edited,fee,moved,sync,int(attached)]

    def use(self,cue,flow,token,sealed,disconnected):
        if cue not in 'CD':
            return super().use(cue,flow,token,sealed,disconnected)
        a=self.act(cue)
        op=super().use(cue,flow,token,sealed,True)
        i='CD'.index(cue)
        bank=self.rack['R3']
        rent=sum(int(x!=0) for p in bank for x in p.data)
        if not self.charge(rent):
            self.count['forgot']+=1
            rent=0
            for p in bank: p.data=(0,0)
        active=bool(op['paid'] and a!=None)
        ready=bool(active and bank and self.arm in TAGS)
        route=query=changed=eligible=reroute=hold=0
        opened=readbit=-1
        want=ready and (not flow or self.arm=='all')
        if flow and ready and self.arm in GATES:
            if self.charge(1):
                route=1
                readbit=bank[0].data[i]>>2
                want=(self.coin<.25 or (self.arm=='adaptive' and readbit==1)
                      or (self.arm=='inverse' and readbit==0))
        eligible=int(flow and ready and self.balance()>=8 and (self.arm not in GATES or route==1))
        if want and self.charge(8):
            query=1
            opened=bank[0].data[i]&3
        if active:
            hold=int(not flow and opened==1)
            reroute=int(flow and opened==2)
            if not hold:
                src,v=self.signal(a,0 if reroute else flow)
                op['writer']=src
                if v!=None and (v==a or self.charge(8)):
                    cell,k=self.sense(cue)
                    pair=list(cell.data);pair[k]=v;cell.data=tuple(pair)
                    op['value']=v
                    changed=int(v!=a)
        write=0
        if query and flow and self.arm in GATES:
            write=self.edit(i,4,4 if changed else 0)
        self.count.update(upkeep=rent,route=route,look=query,extra_lookup=query*flow,
                          hold=hold,signal=reroute,avoid=changed*reroute,updates=changed)
        self.obs=[rent,route,readbit,eligible,query,opened,hold,reroute,changed,write,
                  int(eligible and (bank[0].data[i]&3)==2)]
        return op

def run(initial,d,events,env,arm):
    b=deepcopy(initial)
    b.__class__=Paid
    b.count=Counter()
    b.arm=arm
    b.extra=0
    stats=b.count
    records=[]
    queue=None
    trial=[[0,0,0,0],[0,0,0,0]]
    for j,(good,risk,off,bonus,coin,jump) in enumerate(events):
        k=j%2
        t=j+17
        c='CD'[k]
        start=b.balance()
        charge=b.settle(queue)
        a=b.act(c)
        hit=int(a!=None and (a in (good,risk) or (env[0]=='1' and bonus))
                and not (env[1]=='1' and off))
        b.coin=coin
        r=engine.span(b,'abundant',{c:a if hit else -1},t,t)[0]
        assert (r[2],r[3])==(a,hit)
        harm=int(hit and a==risk and env[2]=='1')
        queue=(c,a,hit,harm)
        rent,rt,rb,eligible,lookup,tag,hold,reroute,changed,w=b.obs[:10]
        fee=charge[0]+64*charge[1]+charge[2]+rent+rt+8*(lookup+changed)+64*w
        ordinary=64*(r[4]+int(bool(r[11]))+int(bool(r[13])))
        assert start+192*hit-fee-ordinary==b.balance()>=0
        if r[11] and r[11][0]=='M' and r[11][8]=='01': stats['turns']+=1
        stats.update(income=hit,windfall=int(hit and a not in (good,risk)),
                dry=int(a in (good,risk) and not hit),unpaid=1-r[4],unread=int(a==None),base=ordinary)
        if eligible:
            # Where the query COULD have been made, observed after decision.
            # No active tag edits before this read except upkeep expiry and mask 4.
            # The observer reads the lower bits; the controller never sees these counts.
            trial[k][0]+=1
            trial[k][2]+=lookup
        records.append([prev.pack(r),charge,b.obs,harm,b.balance()])
    start=b.balance()
    last=b.settle(queue)
    assert start-last[0]-last[1]*64-last[2]==b.balance()
    stats['cutoff']=b.balance()
    stats['ready']=int(engine.code(b.part('M'))=='01' and stats['turns']>=2)
    goals=dict(zip('EF',map(int,d['ef'])))
    tail=engine.span(b,'abundant',goals,131,144)
    answer=(b.act('E'),b.act('F'))
    tail+=engine.span(b,'abundant',goals,145,146)
    # A live reader at 144 can expire at 145 without a spare.
    assert answer[0]==tail[14][2]
    stats['changed_at_test']=int(answer[1]!=tail[15][2])
    stats['preE'],stats['preF']=answer
    stats['prod']=int(any(r[11] and r[11][0]!='M' and r[11][3] not in ('0M','16M') for r in tail))
    stats['ef']=int(answer==tuple(map(int,d['ef'])) and tail[14][3] and tail[15][3])
    stats['joint']=stats['prod']*stats['ef']*stats['ready']
    stats['charges']=stats['route']+8*(stats['look']+stats['updates'])+stats['upkeep']+64*stats['edits']+stats['reflex_fee']
    assert stats['cutoff']==26*64+192*stats['income']-stats['base']-stats['charges']-stats['drain']
    for j,(r,settle,ob,harm,e) in enumerate(records):
        if ob[3]:
            trial[j%2][1]+=ob[10]
            trial[j%2][3]+=ob[10]*ob[4]
    stats['eligible']=sum(x[0] for x in trial)
    stats['useful']=sum(x[3] for x in trial)
    stats['available']=sum(x[1] for x in trial)
    stats['shuffle']=sum(n*k/m for m,n,k,v in trial if m)
    assert stats['useful']==stats['signal']
    return stats,records,last,[prev.pack(r) for r in tail]

KEYS='joint ready prod ef turns income windfall dry bills clipped drain edits denied upkeep route look extra_lookup hold signal avoid updates reflex_fee reflex_move charges base cutoff unpaid unread forgot eligible useful available shuffle changed_at_test'.split()
def main():
    D.mkdir()
    starts=[0,1]*(N//2)
    random.Random('receipt-order-v1').shuffle(starts)
    data={}
    with gzip.open(D/'events.jsonl.gz','wt',compresslevel=2) as f,(D/'cases.csv').open('w',newline='') as g:
        def save(x): f.write(json.dumps(x,separators=(',',':'))+'\n')
        w=csv.writer(g);w.writerow(['unit','condition','arm']+KEYS)
        for i in range(N):
            d,events=make_world(i,starts[i])
            b=engine.fork(d['uv'])
            head=engine.span(b,'abundant',dict(zip('UV',map(int,d['uv']))),1,16)
            assert b.e==26 and not b.stock
            save(['unit',d,events,head])
            for env in CASES:
                for arm in ARMS:
                    stats,records,last,end=run(b,d,events,env,arm)
                    data[i,env,arm]=stats
                    save(['case',env,arm,records,last,end,[stats['preE'],stats['preF']]])
                    w.writerow([i,env,arm]+[stats[k] for k in KEYS])
            if (i+1)%48==0: print(i+1,flush=True)
    report={}
    for env in CASES:
        v={m:[data[i,env,m] for i in range(N)] for m in ARMS}
        totals={m:{k:sum(s[k] for s in v[m]) for k in KEYS} for m in ARMS}
        pairs={}
        for m,left in product(ARMS,('adaptive','all','reflex')):
            if m==left: continue
            pairs[left+'_'+m]=prev.delta([x['joint']-y['joint'] for x,y in zip(v[left],v[m])])
        report[env]=dict(totals=totals,pairs=pairs)
    (D/'results.json').write_text(json.dumps(dict(n=N,paths=len(data),python=sys.version,conditions=report),indent=2)+'\n')
    print('complete',len(data))
if __name__=='__main__': main()
