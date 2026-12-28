"""Fresh diagnostic after the retirement-contact experiment.
IDs 390000..390479. Remove the terminal signal completely in the five
new arms. During co-existence only, a real settled receipt can instead
trigger a comparison of the two motor copies for the cue just used.
No date, remaining life, future charge, retirement or target supplied.
Read both copies at 1/8 each even on equality. Correct a mismatch for 1.
Only actual energetic consequences of the previous attempt are available.
R3 standbys remain frozen after birth as in the preceding motor test.

Contrast clean intake vs a .5 random schedule, vs the physical birth
copy alone, vs eager hybrid and vs the last-contact arm. Include every
receipt, sparse clean (.25 of clean receipts) and sparse random (.25)
as secondary controls. Prices are identical, opportunities need not be.
Use >2 paired SE over the two switched sequences per world for a
directional claim. Multiple controls and exploratory development only.
Complete reproduction of the terminal arm included on this fresh block.
"""
import motor
h=motor.h
h.OFFSET=70000
h.N=480
TIMING=('each','sample','quarter','clean','light')
h.ARMS=('hybrid','none','birth','both')+TIMING
h.FOCAL='clean'
class Receipt(motor.Motor):
    def settle(self,bill):
        z=super().settle(bill)
        if self.arm not in TIMING: return z
        if not bill: return z+[None]
        c,a,hit,harm=bill
        k='CD'.index(c)
        q=self.rack['R1']
        if len(q)!=2: return z+[None]
        clean=bool(hit and not harm and z[5])
        ask={'each':True,'sample':self.coin<.5,'quarter':self.coin<.25,
             'clean':clean,'light':clean and self.coin<.25}[self.arm]
        before=q[1].data
        read=wrote=0
        if ask and self.charge(16):
            z[7]+=2
            read=2
            v=q[0].data[k]
            if v!=q[1].data[k]:
                if self.charge(64):
                    data=list(q[1].data)
                    data[k]=v
                    q[1].data=tuple(data)
                    wrote=1
                    z[1]+=1
                else: self.count['denied']+=1
        # Observer log only, not controller memory.
        return z+[[k,int(ask),q[0].data,before,read,wrote,q[1].data]]
    def retire(self,t):
        if self.arm not in TIMING: return super().retire(t)
        # No R1 retirement callback in receipt-driven controllers.
        return h.Tags.retire(self,t)
h.s.Agent=Receipt
if __name__=='__main__': h.main()
