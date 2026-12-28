"""Second test on new dev worlds 380000..380479. Same arguments as tags.py.
The ordinary hybrid and no late R3 update ('none') serve as controls.
All extra arms freeze R3 spare at birth. Motor experiments affect R1 only
during CD. R1 still copies both current actions at construction. Suppress
both immediate relays (miss change and bill reflex) in the test arms.
Instead, the terminal contact at R1 retirement may correct the spare.

Birth: rely on the initial motor copy only. Both: correct all differences.
One: pick a random differing slot. Local: pick the slot with the more
recent evidence of intake. For local, current receipt is provisional.
Opponent has the identical price and looks but ignores this evidence.
In the ranked panel use an extra paid finite flag in R3 to track the
second consecutive clean receipt for each cue. 0=none, 1=one, 5=two or
more. The previous use must still point at this motor setting to earn
a new flag. Stale tags can persist if a paid update was denied.
The richer state costs 1/8 to read on clean receipt plus all changed
writes and upkeep. At a transfer terminal read both R1 arrays for 4/8
and optionally both active R3 tags for 2/8. Pay 1 per changed motor copy.
No view of future feedback. Scores 0,1,2 from finite recent evidence
give a heuristic forecast of clean energy 3*s/(s+1) = 0,1.5,2. The
current hit lacks its delayed bill and can mislead. This is a design
choice, not a fitted environment law. Explicitly check calibration.
Rank vs blind vs weak permit one changed entry per retirement, choosing
high, random, or low score. Value also skips a change if predicted gross
return does not exceed the unit write price. No hardware budget limit
is imposed in 'both'. The one-write restriction is diagnostic only.

Compare paired joint endpoint and actual paid memory including R1 relay.
Use mean over the two schedules per world. Primary comparisons: none vs
hybrid (repeat), both vs none, local vs opponent, rank vs blind and weak,
value vs rank. Require >2 paired SE for a directional interpretation.
One compares policies, not selected handoffs as independent samples.
All controllers face the same continuous lifetime and obligations.
"""
import tags as h
h.N=480
h.OFFSET=60000
h.SCHEDULES=('010','101')
h.ARMS=('hybrid','none','birth','both','one','opponent','local','blind','rank','weak','value')
h.FOCAL='rank'
RICH=('blind','rank','weak','value')
TERMINAL=('opponent','local')+RICH
class Motor(h.Tags):
    def slots(self): return []
    def settle(self,bill):
        if self.arm in ('hybrid','none') or bill==None: return super().settle(bill)
        c,a,hit,harm=bill
        k='CD'.index(c)
        drain=min(self.balance(),192*harm)
        self.charge(drain)
        attached=self.act(c)==a and a!=None
        fee=moved=reads=edits=0
        if attached and harm and self.charge(64):
            fee=64
            _,v=self.signal(a,0)
            if v!=None and v!=a and self.charge(8):
                fee+=8
                p,i=self.sense(c)
                data=list(p.data)
                data[i]=v
                p.data=tuple(data)
                moved=1
        tag=int(hit and not harm and self.act(c)==a and a!=None)
        p=self.part('R3')
        if p:
            if tag and self.arm in RICH and self.charge(8):
                reads=1
                if p.data[k]&1: tag=5
            if p.data[k]!=tag:
                if self.charge(64):
                    data=list(p.data)
                    data[k]=tag
                    p.data=tuple(data)
                    edits=1
                else: self.count['denied']+=1
        return [drain,edits,fee,moved,0,int(attached),0,reads]
    def use(self,cue,flow,token,sealed,disconnected):
        op=super().use(cue,flow,token,sealed,disconnected)
        if self.in_cd:
            self.latest=flow
            if self.arm not in ('hybrid','none'):
                op['value']=None # active R1 was already updated, suppress trial.span relay
            self.obs.append(None)
        return op
    def retire(self,t):
        rack=self.rack['R1']
        if self.in_cd and len(rack)==2 and rack[0].end<=t:
            old,new=rack
            initial=new.data
            # Prices are paid before identifying changed entries or reading evidence.
            score=None
            chosen=[]
            reads=writes=0
            if self.arm not in ('hybrid','none','birth') and self.charge(32):
                reads=4
                diff=[k for k in (0,1) if old.data[k]!=initial[k]]
                if self.coin<.5: diff.reverse()
                if diff and self.arm in TERMINAL and self.part('R3') and self.charge(16):
                    reads+=2
                    score=[0 if not x else 2 if x==5 else 1 for x in self.part('R3').data]
                    score[self.k]=(min(2,1+score[self.k]) if self.arm in RICH else 1) if self.latest else 0
                    if self.arm in ('rank','value','local','weak'):
                        diff.sort(key=lambda k:score[k],reverse=self.arm!='weak')
                    if self.arm=='value':
                        diff=[k for k in diff if 3*score[k]>score[k]+1]
                chosen=diff if self.arm=='both' else diff[:1]
                for k in chosen:
                    if not self.charge(64):
                        self.count['denied']+=1
                        break
                    data=list(new.data)
                    data[k]=old.data[k]
                    new.data=tuple(data)
                    writes+=1
            self.obs[12]+=reads
            self.obs[13]+=writes
            self.obs[16]=[old.tag,new.tag,old.data,initial,chosen,reads,writes,new.data,score]
        return super().retire(t)
h.s.Agent=Motor
if __name__=='__main__': h.main()
