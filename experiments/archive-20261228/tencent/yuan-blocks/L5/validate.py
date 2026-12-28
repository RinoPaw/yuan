from run import execute,batch,Policy,np
from stop import Stop,factory,allow,energy
from acquire import acquire
from report import compare,report,read
import sys

ARMS3=('basic','full','once','random','tier','gateTier','gateRandom','lagRandom','fixedRandom')
class LagRandom(Stop):
    def __init__(self,seed,lib):
        super().__init__('gateRandom',seed,lib)
        self.lag=True
class FixedRandom(Policy):
    def __init__(self,seed,lib):super().__init__('random',seed,lib)
    def admit(self,n,y,F,w):return allow(n,energy(y,F,w),.04**2)
def make(k,seed,lib):
    if k=='lagRandom':return LagRandom(seed,lib)
    if k=='fixedRandom':return FixedRandom(seed,lib)
    return factory(k,seed,lib)
def run3(seed):
    lib,spent=acquire(seed)
    # pilot seed namespace uses the L4 generator. L5 uses [seed,204].
    row=batch(seed,ARMS3,lib,make)
    return [seed,lib,spent,row[-1]]
def summary():
    rows=read('valid.jsonl.gz',353000,64,ARMS3)
    print('warmup workload per stream',np.mean([t[2] for t in rows]))
    report(rows,ARMS3,'gateRandom')
    compare(rows,'gateTier','gateRandom')
    compare(rows,'gateTier','tier')
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='report':summary()
    else:execute(run3,353000,64,'valid.jsonl.gz')
