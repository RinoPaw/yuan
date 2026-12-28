"""Memory handoff, first development block. Run
python3 -B tags.py ENGINE OUT SWITCH VALUE SUPPLY
Previous body, build including initial copy, lifespan, costs, sensory
information, switches and endpoint are unchanged. Common worlds
370000..370383. 010 and 101 are paired within a world. 000 and 111
are descriptive checks. Do not exclude early failure.

Test R3 retry eligibility alone, leaving motor actions in R1 alone.
Original hybrid synchronizes every changed physical copy on settlement.
In deferred arms only the active cell changes then. At natural retirement,
after the current action and after any construction, use a terminal
contact to reconcile the outgoing and incoming records. Read both for
1/8 each, pay 1 per changed incoming cell. An unfunded correction is
not rescued. The retirement contact is a new supplied mechanism.
Compare both slots, one random slot, the slot just used, the other
slot, and no reconciliation (the spare still has its birth copy).
On the next global step the latest receipt settles in the just-used
slot before any new lookup. No target, risk, switch or future outcome
is available. The selector uses current cue only. The matched prices
are shared by all one-slot arms, not necessarily their realized costs.
Primary test: other vs eager hybrid for lower R3 energy AND higher joint
endpoint, and other vs no reconciliation and random for joint endpoint.
Predeclared directional criterion >2 paired SE. Diagnostics include births,
mismatches at transfer, funded changes and uncorrected values. This is
an engineering intervention on one-bit retry records, not learned pricing.
"""
import sys,random,csv,json,gzip,statistics,math
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(sys.argv[5]).resolve()))
import supply as s
Core=s.Agent
ARMS=('hybrid','none','both','random','current','other')
SCHEDULES=('010','101','000','111')
N=384
OFFSET=50000
FOCAL='other'
class Tags(Core):
    def edit(self,i,mask,bits):
        if self.sync: return super().edit(i,mask,bits)
        assert mask==3 and bits in (0,1)
        p=self.part('R3')
        if not p or p.data[i]==bits: return 0
        if not self.charge(64):
            self.count['denied']+=1
            return 0
        d=list(p.data)
        d[i]=bits
        p.data=tuple(d)
        self.count['edits']+=1
        return 1
    def settle(self,bill):
        policy=self.arm
        self.sync=policy=='hybrid'
        self.arm='hybrid'
        z=super().settle(bill)
        self.arm=policy
        return z
    def use(self,cue,flow,token,sealed,disconnected):
        self.in_cd=cue in 'CD'
        if not self.in_cd: return super().use(cue,flow,token,sealed,disconnected)
        policy=self.arm
        self.arm='hybrid'
        op=super().use(cue,flow,token,sealed,disconnected)
        self.arm=policy
        self.obs.append(None)
        return op
    def slots(self):
        other=1-self.k
        return {'hybrid':[], 'none':[], 'both':[other,self.k],
                'current':[self.k],'other':[other],
                'random':[int(self.coin<.5)]}[self.arm]
    def retire(self,t):
        q=self.rack['R3']
        if self.in_cd and len(q)==2 and q[0].end<=t:
            old,new=q
            selected=self.slots()
            initial=new.data
            read=edit=0
            for k in selected:
                if not self.charge(16): break
                read+=2
                if old.data[k]!=new.data[k]:
                    if not self.charge(64):
                        self.count['denied']+=1
                        continue
                    d=list(new.data)
                    d[k]=old.data[k]
                    new.data=tuple(d)
                    edit+=1
            self.obs[12]+=read
            self.obs[13]+=edit
            self.obs[15]=[old.tag,new.tag,old.data,initial,selected,read,edit,new.data]
        return super().retire(t)

def prepare(i,start):
    d,events,_,initial,head=s.setup(OFFSET+i,start)
    assert d['id']==320000+OFFSET+i
    rng=random.Random('handoff-cuts-%d'%d['id'])
    return d,events,[rng.randint(32,43),rng.randint(71,82)],initial,head
def summarize(data):
    out={}
    for key,seqs in [(q,[q]) for q in SCHEDULES]+[('sw',SCHEDULES[:2])]:
        totals={a:{k:sum(data[i,q,a][k] for i in range(N) for q in seqs) for k in s.FIELDS} for a in ARMS}
        pairs={}
        for a in ARMS:
            if a==FOCAL: continue
            for k in ['joint','memory','income','base','drain','motion','reflex','cutoff']:
                pairs[a+'_'+k]=s.P.delta([sum(data[i,q,FOCAL][k]-data[i,q,a][k] for q in seqs)/len(seqs) for i in range(N)])
        out[key]=dict(totals=totals,pairs=pairs)
    return out
def main():
    s.ROOT.mkdir()
    starts=[0,1]*(N//2)
    random.Random('handoff-v1-%d'%OFFSET).shuffle(starts)
    data={}
    with gzip.open(s.ROOT/'events.jsonl.gz','wt',compresslevel=2) as f,(s.ROOT/'cases.csv').open('w',newline='') as g:
        def log(row): f.write(json.dumps(row,separators=(',',':'))+'\n')
        w=csv.writer(g)
        w.writerow(['i','schedule','arm']+s.FIELDS)
        for i,start in enumerate(starts):
            d,events,cuts,initial,head=prepare(i,start)
            log(['unit',d,events,cuts,head])
            for seq in SCHEDULES:
                for arm in ARMS:
                    stat,trace=s.sample(initial,d,events,cuts,seq,arm)
                    if arm=='hybrid' and i%32==0:
                        cls=s.Agent
                        s.Agent=Core
                        base,orig=s.sample(initial,d,events,cuts,seq,arm)
                        s.Agent=cls
                        assert stat==base and orig[1:]==trace[1:]
                        for a,b in zip(orig[0],trace[0]):
                            assert a[:2]+a[3:]==b[:2]+b[3:] and b[2][:15]==a[2]
                    data[i,seq,arm]=stat
                    log(['case',seq,arm]+trace)
                    w.writerow([i,seq,arm]+[stat[k] for k in s.FIELDS])
            if (i+1)%48==0: print(i+1,flush=True)
    (s.ROOT/'summary.json').write_text(json.dumps(summarize(data),indent=2)+'\n')
    print('complete',len(data))
s.Agent=Tags
if __name__=='__main__': main()
