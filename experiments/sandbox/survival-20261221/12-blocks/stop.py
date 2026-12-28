from run import execute,batch,Policy,ARMS,GIVEN,np
from planner import nig_log_evidence,design
import math
from statistics import median
ARMS2=('tier','random','once','full','gateTier','gateRandom','gateFull','gateOnce','lagFull')

def energy(y,F,w):
    # Penalized squared residual after ridge refit. n observations.
    return max(1e-30,float(y@y-w@(F.T@y)))

def allow(n,s,v):
    if v is None:return True
    if s<=n*v:return False
    lam,a,b=nig_log_evidence.__defaults__
    post=a+n/2
    # Terms common to the fixed and integrated variance models cancel.
    logratio=(math.lgamma(post)-math.lgamma(a)+a*math.log(b)
              -post*math.log(b+s/2)+(n*math.log(v)+s/v)/2)
    return logratio>0

class Stop(Policy):
    def __init__(self,k,seed,lib):
        self.lag=k=='lagFull'
        super().__init__('full' if self.lag else k[4:].lower(),seed,lib)
        self.past=[]
        self.v=None
        self.last={}
        self.this={}
    def admit(self,n,y,F,w):
        go=allow(n,energy(y,F,w),self.v)
        self.this[n]=go
        return self.last.get(n,not self.past) if self.lag else go
    def finish(self,m):
        self.past.append(energy(m.Y,design(m.g,m.X),m.w)/m.n)
        self.v=median(self.past)
        self.last=self.this
        self.this={}

def factory(k,seed,lib):
    if k.startswith(('gate','lag')):return Stop(k,seed,lib)
    return Policy(k,seed,lib)
def rerun(seed):
    return batch(seed,ARMS2,GIVEN,factory)
if __name__=='__main__':execute(rerun,352000,48,'stop.jsonl.gz')
