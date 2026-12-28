"""After the switching run, fresh 330000..330383 development worlds.
Run like supply.py with a fresh output directory.
Cross free writes (no energy or denial only for R3 edits) vs ordinary
writes with the existing adaptive retry, old hybrid and same-price
read of the OTHER cue after a miss. Both cues remain in the same
supply regime, with independent targets. Other does NOT change the
tag update rule. Own is an implementation check against hybrid.
All other prices, mechanisms, and scoring as in supply.py.
Paired unit is the world after averaging 010 and 101. Main contrasts
are free versus paid learn, free learn vs paid hybrid, free learn vs
free hybrid, and paid hybrid vs paid other. No policy selection here.
This diagnostic is post hoc and the subsidy is not a new baseline.
"""
import sys,random,json,gzip,csv,statistics,math
from pathlib import Path
from collections import Counter
from copy import deepcopy
sys.path.insert(0,str(Path(sys.argv[4]).resolve()))
import value_v2 as v
E=v.engine
P=v.prev
ROOT=Path(sys.argv[2])
N=384
ARMS=('hybrid','own','other','learn')
DYNAMIC=('once','probe','learn')
SCHEDULES=('010','101')
v.TAGS+=('hybrid',)
class Agent(v.Paid):
    checking=False
    def edit(self,k,mask,bits):
        if self.price: return super().edit(k,mask,bits)
        targets=[p for p in self.rack['R3'] if p.data[k]&mask!=bits]
        for p in targets:
            d=list(p.data)
            d[k]=(d[k]&~mask)|bits
            p.data=tuple(d)
        self.count['edits']+=len(targets)
        return len(targets)
    # Temporary per-transaction ledger. No earlier record is read by the policy.
    def access(self,k):
        if not self.rack['R3'] or not self.charge(1): return -1
        self.checks+=1
        x=self.rack['R3'][0].data[k]
        if x==0: return 0
        if not self.charge(8): return -1
        self.decodes+=1
        return x
    def settle(self,bill):
        self.checks=self.decodes=0
        if bill==None: return [0]*8
        mode=self.arm
        self.arm='reflex'
        z=super().settle(bill)
        self.arm=mode
        c,a,hit,harm=bill
        k='CD'.index(c)
        if mode in ('hybrid','own','other'):
            z[1]=self.edit(k,3,int(hit and not harm and self.act(c)==a and a!=None))
        elif mode in DYNAMIC and hit:
            x=self.access(k)
            if x>0:
                clean=not harm and self.act(c)==a and a!=None
                trusted=clean and mode=='learn' and (x==2 or (x==1 and self.coin>=.125))
                z[1]=self.edit(k,3,int(trusted))
        z.extend([self.checks,self.decodes])
        return z
    def use(self,cue,flow,token,sealed,disconnected):
        if cue not in 'CD': return super().use(cue,flow,token,sealed,disconnected)
        self.checks=self.decodes=self.n_ed=self.kept=0
        self.k='CD'.index(cue)
        self.opened=-1
        self.checking=True
        result=super().use(cue,flow,token,sealed,disconnected)
        self.checking=False
        self.obs+=[self.checks,self.decodes,self.n_ed,self.kept,self.opened]
        return result
    def signal(self,action,flow):
        if not self.checking or flow: return super().signal(action,flow)
        mode=self.arm
        if mode in ('own','other'):
            if self.rack['R3'] and self.charge(8):
                self.decodes+=1
                idx=self.k if mode=='own' else 1-self.k
                self.opened=self.rack['R3'][0].data[idx]&3
                self.kept=int(self.opened==1)
        elif mode in DYNAMIC:
            x=self.access(self.k)
            if x==2:
                self.n_ed=self.edit(self.k,3,0)
            elif x==1 or (x==0 and (mode=='once' or self.coin<.25)):
                self.n_ed=self.edit(self.k,3,2)
                self.kept=int(self.n_ed>0)
        elif mode in ('coin25','coin50'):
            self.kept=int(self.coin<(.25 if mode=='coin25' else .5))
        if self.kept: return None,None
        return super().signal(action,flow)

def setup(i,start):
    d,events=v.make_world(30000+i,start)
    rng=random.Random('price-order-v1-%04d'%i)
    cuts=[rng.randint(32,43),rng.randint(71,82)]
    initial=E.fork(d['uv'])
    head=E.span(initial,'abundant',dict(zip('UV',map(int,d['uv']))),1,16)
    assert initial.e==26 and not initial.stock and initial.part('R3').data==(0,0)
    return d,events,cuts,initial,head
def monitor(b,k):
    # Logging only. No controller access to these values.
    a=b.act('CD'[k])
    cell=b.part('R3')
    x=cell.data[k] if cell else -1
    hardware=int(bool(cell and a!=None and b.part('W'+str(a)) and b.e>0))
    return x,hardware
def sample(initial,d,events,cuts,seq,arm,price):
    b=deepcopy(initial)
    b.__class__=Agent
    b.count=Counter()
    b.price=price
    b.arm=arm
    b.extra=0
    s=Counter()
    bill=None
    trace=[]
    for j,(g,bad,dry,luck,coin,jump) in enumerate(events):
        k=j%2
        c='CD'[k]
        block=int(j>=cuts[0])+int(j>=cuts[1])
        shortage=int(seq[block]=='1' and dry)
        before=b.balance()
        settle=b.settle(bill)
        x,available=monitor(b,k)
        a=b.act(c)
        hit=int(a!=None and (a in (g,bad) or luck) and not shortage)
        b.coin=coin
        r=E.span(b,'abundant',{c:a if hit else -1},17+j,17+j)[0]
        assert (r[2],r[3])==(a,hit)
        harm=int(hit and a==bad)
        bill=(c,a,hit,harm)
        ob=b.obs
        assert not (ob[1] or ob[7] or ob[9])
        paid=ob[4]+ob[12]+settle[7]
        edits=ob[13]+settle[1]
        sense=ob[11]+settle[6]
        mem=ob[0]+sense+paid*8+edits*price
        base=64*(r[4]+int(bool(r[11]))+int(bool(r[13])))
        cost=mem+base+settle[2]+settle[0]+ob[8]*8
        assert before+192*hit-cost==b.balance()>=0
        s.update(income=hit,harm=harm,dry=int(shortage and a in (g,bad)),drain=settle[0],
            reads=paid,checks=sense,edits=edits,rent=ob[0],memory=mem,base=base,reflex=settle[2],
            motion=8*ob[8],hold=ob[6]+ob[14],trusted=int(x==1),usable=available,unpaid=1-r[4])
        if r[11] and r[11][0]=='M' and r[11][8]=='01': s['turns']+=1
        trace.append([P.pack(r),settle,ob,harm,b.balance(),x,available,mem])
    last=b.settle(bill)
    s.update(checks=last[6],reads=last[7],edits=last[1],memory=last[1]*price+last[6]+8*last[7],
        reflex=last[2],drain=last[0],cutoff=b.balance(),denied=b.count['denied'],forgot=b.count['forgot'])
    assert s['memory']==s['edits']*price+s['reads']*8+s['checks']+s['rent']
    assert s['cutoff']==26*64+192*s['income']-sum(s[k] for k in ['base','motion','reflex','memory','drain'])
    s['ready']=int(E.code(b.part('M'))=='01' and s['turns']>=2)
    goal=dict(zip('EF',map(int,d['ef'])))
    tail=E.span(b,'abundant',goal,131,144)
    ans=(b.act('E'),b.act('F'))
    tail+=E.span(b,'abundant',goal,145,146)
    s['prod']=int(any(r[11] and r[11][0]!='M' and r[11][3] not in ('0M','16M') for r in tail))
    s['ef']=int(ans==tuple(map(int,d['ef'])) and tail[14][3] and tail[15][3])
    s['joint']=s['prod']*s['ef']*s['ready']
    return s,[trace,last,ans,[P.pack(r) for r in tail]]
FIELDS='joint ready prod ef turns income harm dry drain reads checks edits rent memory base reflex motion hold trusted usable unpaid cutoff denied forgot'.split()
def main():
    ROOT.mkdir()
    starts=[0,1]*(N//2)
    random.Random('shortage-price-v1').shuffle(starts)
    data={}
    with gzip.open(ROOT/'events.jsonl.gz','wt',compresslevel=2) as f,(ROOT/'cases.csv').open('w',newline='') as g:
        def log(row): f.write(json.dumps(row,separators=(',',':'))+'\n')
        w=csv.writer(g)
        w.writerow(['i','schedule','arm','price']+FIELDS)
        for i,start in enumerate(starts):
            d,events,cuts,initial,head=setup(i,start)
            log(['unit',d,events,cuts,head])
            for seq in SCHEDULES:
                for price in (64,0):
                    for arm in ARMS:
                        s,trace=sample(initial,d,events,cuts,seq,arm,price)
                        if arm=='hybrid': target=(s,trace)
                        if arm=='own':
                            assert s==target[0] and trace[1:]==target[1][1:]
                            assert all(x[:2]+x[3:]==y[:2]+y[3:] for x,y in zip(trace[0],target[1][0]))
                        data[i,seq,arm+str(price)]=s
                        log(['case',seq,arm,price]+trace)
                        w.writerow([i,seq,arm,price]+[s[k] for k in FIELDS])
            if (i+1)%48==0: print(i+1,flush=True)
    names=[a+str(p) for a in ARMS for p in (64,0)]
    totals={a:{k:sum(data[i,q,a][k] for i in range(N) for q in SCHEDULES) for k in FIELDS} for a in names}
    pairs={}
    for left,right in [('learn0','learn64'),('learn0','hybrid64'),('learn0','hybrid0'),('hybrid64','other64'),
                       ('hybrid0','other0'),('hybrid0','hybrid64'),('learn64','hybrid64')]:
        pairs[left+'_'+right]=P.delta([sum(data[i,q,left]['joint']-data[i,q,right]['joint'] for q in SCHEDULES)/2 for i in range(N)])
    (ROOT/'summary.json').write_text(json.dumps(dict(totals=totals,pairs=pairs),indent=2)+'\n')
    print('complete',len(data))
if __name__=='__main__': main()
