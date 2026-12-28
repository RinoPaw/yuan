"""Fresh, exploratory test after the credit run showed stale pending tags.
Run as credit.py. IDs 360000..360511, schedules 010 and 101 only.
Keep price and outcome fixed. Pending markers are now single-use.
When their next visit cannot read or replace them, their contents
passively decay to idle. No restored ticket, paid edit, refund, or
new sensor. This modeled expiry is a new supplied assumption applied
to all instrumented policies except 'legacy', an exact net control
without expiration. Other charges and body lifetimes unchanged.
Net vs hybrid and gain primary on per-world paired outcomes.
The first-retry alternative is replicated. Three other paired
interventions have no access to future information: on the first
funded conflict of the named kind, force the opposite budget decision,
then resume net on that same life. Grant permits normal admission
despite a clean but expensive recovery. Block restricts it despite a
positive margin. Forgive removes the restriction after a failed retry.
Estimate effect of granting normal admission within each stratum, not
effects for the entire life conditional on a later selected outcome.
Require a paired effect above two SE before interpreting direction.
The intervention flag is only for measurement. It is not a proposed
persistent control under the body's finite-memory constraints.
"""
import credit as c
c.N=512
c.SEQ=('010','101')
c.ARMS=('hybrid','high','gain','net','skip','legacy','grant','block','forgive')
c.MEASURED=c.ARMS[1:]
base=c.prepare
def prepare(i,start): return base(10000+i,start)
c.prepare=prepare
class Single(c.Agent):
    forced=False
    def expire(self,k):
        # A pending trace has lifetime one further visit. Paid settlement
        # normally replaces it. If it failed the trace expires here.
        if self.arm in ('legacy','hybrid'): return 0
        n=0
        for p in self.rack['R3']:
            if p.data[k] in (2,3):
                pair=list(p.data)
                pair[k]=0
                p.data=tuple(pair)
                n+=1
        return n
    def settle(self,bill):
        z=super().settle(bill)
        expired=self.expire('CD'.index(bill[0])) if bill and bill[2] else 0
        return z+[expired]
    def use(self,cue,flow,token,sealed,disconnected):
        op=super().use(cue,flow,token,sealed,disconnected)
        if cue in 'CD':
            # A held miss creates a new trace. Any other miss ends the old one.
            expired=self.expire(self.k) if not flow and not self.kept else 0
            self.obs.append(expired)
        return op
    def resolve(self,k,x,hit,drain,clean):
        old=self.arm
        copies=len(self.rack['R3'])
        margin=192*hit-drain-18-64*(x-1+copies)
        if not self.forced and self.balance()>=64*copies:
            if old=='grant' and clean and margin<=0: self.arm='high'
            if old=='block' and clean and margin>0: self.arm='low'
            if old=='forgive' and not hit: self.arm='high'
        n,obs=super().resolve(k,x,hit,drain,clean)
        if self.arm!=old:
            assert n and obs[5]!=int(margin>0)
            self.forced=True
        self.arm=old
        return n,obs
c.s.Agent=Single
if __name__=='__main__': c.main()
