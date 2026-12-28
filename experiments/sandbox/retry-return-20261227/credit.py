"""Can a paid retry receipt direct later investment?
Run python3 -B credit.py ENGINE OUT SWITCH VALUE SUPPLY.
Development, no tuning, inherited finite M/R/W life and observables.
Fresh IDs 350000..350383. For each stream run both hidden supply schedules
010 and 101, then 000 and 111. A life is never reset at a change.
Average the first two within each ID for the main paired estimate.
Primary: final joint endpoint net vs hybrid, gain, high, random and low.
Require a positive margin above 2 paired SE over each for a general
advantage. Gross tests delayed loss sensitivity. Keep all failed lives.

R3 per cue 0 normal, 1 armed after clean intake, 2 or 3 pending retry
with one or two physical copies written, 4 restricted. On a clean
receipt with no existing ticket, normal admission is certain and
restricted admission is .25. A miss with a ticket buys one retry.
Consecutive misses do not repeatedly hold. No hidden budget register.
Retry on the next visit yields three units or zero. Successful receipts
are evaluated only AFTER actual next-step loss. Misses cannot incur a
bill and close immediately. A settled positive local margin restores
normal admission, a nonpositive one restricts it. Failed edits leave
physical state in place. Log denied or stale observations separately.

Local margin in 1/64 units = realized retry income minus actual drain
minus two 9-tick memory checks and both physical marker edits. The
second edit is quoted at the real copy count; score is applied only
if that write succeeds. Ordinary metabolism, rent, the original ticket
and subsequent costs still hit the body, not this local estimator.
Gain uses clean intake only, gross any intake, high/low always assign
the indicated mode, random uses a common independent fair coin. All
instrumented arms share the same prices, initial state and motors.
Hybrid and reflex are the original cheaper controls. The separate skip
intervention substitutes the ordinary motor action at the first funded
ticket with a viable alternative. The marker is cleared for the same
immediate edit price. Subsequent controller is net. This observer-only
pair estimates the effect of the first retry including its downstream
consequences. The normal controller never sees a counterfactual.
"""
import sys,random,csv,gzip,json
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[5]).resolve()))
import supply as s
Core=s.Agent
D=s.ROOT
N=384
ARMS=('hybrid','reflex','high','low','random','gross','gain','net','skip')
SEQ=('010','101','000','111')
MEASURED=ARMS[2:]
class Agent(Core):
    shifted=False
    def resolve(self,k,x,hit,drain,clean):
        copies=len(self.rack['R3'])
        assert 1<=copies<=2 and x in (2,3)
        price=64*(x-1+copies)+18
        margin=192*hit-drain-price
        rule=self.arm
        if rule=='high': normal=True
        elif rule=='low': normal=False
        elif rule=='random': normal=self.coin<.5
        elif rule=='gross': normal=bool(hit)
        elif rule=='gain': normal=bool(clean)
        else: normal=margin>0
        target=(1 if clean else 0) if normal else 4
        wrote=self.edit(k,7,target)
        assert wrote in (0,copies)
        return wrote,[x,hit,drain,price,margin,int(normal),target,wrote]

    def settle(self,bill):
        z=super().settle(bill)
        if self.arm not in MEASURED or bill==None or not bill[2]:
            return z+[-1,None]
        c,a,hit,harm=bill
        k='CD'.index(c)
        clean=int(not harm and self.act(c)==a and a!=None)
        x=self.access(k)
        note=None
        if x in (2,3):
            z[1],note=self.resolve(k,x,hit,z[0],clean)
        elif x==4:
            if clean and self.coin<.25: z[1]=self.edit(k,7,1)
        elif x in (0,1) and x!=clean:
            z[1]=self.edit(k,7,clean)
        z[6:8]=[self.checks,self.decodes]
        return z+[x,note]

    def use(self,cue,flow,token,sealed,disconnected):
        self.seen=-1
        self.decision=None
        self.override=0
        op=super().use(cue,flow,token,sealed,disconnected)
        if cue in 'CD': self.obs+=[self.seen,self.decision,self.override]
        return op

    def signal(self,action,flow):
        if not self.checking or flow or self.arm not in MEASURED:
            return super().signal(action,flow)
        k=self.k
        x=self.seen=self.access(k)
        if x in (2,3):
            self.n_ed,self.decision=self.resolve(k,x,0,0,0)
        elif x==1:
            copies=len(self.rack['R3'])
            assert 1<=copies<=2
            if self.arm=='skip' and not self.shifted and self.balance()>=64*copies+8:
                src,v=super().signal(action,0)
                if v!=None and v!=action:
                    self.n_ed=self.edit(k,7,0)
                    assert self.n_ed==copies
                    self.shifted=True
                    self.override=1
                    return src,v
            self.n_ed=self.edit(k,7,1+copies)
            if self.n_ed:
                assert self.n_ed==copies
                self.kept=1
                return None,None
        return super().signal(action,flow)
s.Agent=Agent

def prepare(i,start):
    d,events,_,initial,head=s.setup(30000+i,start)
    assert d['id']==350000+i
    rng=random.Random('return-cuts-%d'%i)
    return d,events,[rng.randint(32,43),rng.randint(71,82)],initial,head

def summarize(data):
    result={}
    for key,qs in [(q,[q]) for q in SEQ]+[('sw',SEQ[:2])]:
        totals={a:{k:sum(data[i,q,a][k] for i in range(N) for q in qs) for k in s.FIELDS} for a in ARMS}
        pairs={m:s.P.delta([sum(data[i,q,'net']['joint']-data[i,q,m]['joint'] for q in qs)/len(qs) for i in range(N)]) for m in ARMS if m!='net'}
        result[key]=dict(totals=totals,pairs=pairs)
    return result
def main():
    D.mkdir()
    starts=[0,1]*(N//2)
    random.Random('receipt-policy-v1').shuffle(starts)
    data={}
    with gzip.open(D/'events.jsonl.gz','wt',compresslevel=2) as f,(D/'cases.csv').open('w',newline='') as g:
        def log(row): f.write(json.dumps(row,separators=(',',':'))+'\n')
        w=csv.writer(g)
        w.writerow(['i','schedule','arm']+s.FIELDS)
        for i,start in enumerate(starts):
            d,events,cuts,initial,head=prepare(i,start)
            log(['unit',d,events,cuts,head])
            for seq in SEQ:
                for arm in ARMS:
                    stat,trace=s.sample(initial,d,events,cuts,seq,arm)
                    data[i,seq,arm]=stat
                    log(['case',seq,arm]+trace)
                    w.writerow([i,seq,arm]+[stat[k] for k in s.FIELDS])
            if (i+1)%48==0: print(i+1,flush=True)
    (D/'summary.json').write_text(json.dumps(summarize(data),indent=2)+'\n')
    print('complete',len(data))
if __name__=='__main__': main()
