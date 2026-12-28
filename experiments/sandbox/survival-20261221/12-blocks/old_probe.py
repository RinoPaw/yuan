from old_run import run_seed, emit
from agent import Shelf, Entry, extract, name, fill
from streams import D
from itertools import combinations
from functools import lru_cache

ARMS=('all','freq','credit','wide')
CAPS=(3600,12000)

@lru_cache(None)
def coverage(keys):
    pools=[fill(k,D) for k in keys]
    return (len(set().union(*pools)), -sum(map(len,pools)))

class Probe(Shelf):
    def finish(self,g):
        if self.policy!='wide':
            return super().finish(g)
        self.task+=1
        for k in extract(g):
            x=self.book.setdefault(k,Entry())
            x.hits+=1
            x.last=self.task
        if len(self.book)<=self.slots:return []
        choices=list(combinations(sorted(self.book),self.slots))
        self.rng.shuffle(choices)
        keep=max(choices,key=lambda c:(coverage(c),sum(self.book[k].last for k in c)))
        lost=sorted(set(self.book)-set(keep))
        for k in lost:del self.book[k]
        return list(map(name,lost))

def paired(seed):
    return {str(cap):run_seed(seed,cap,ARMS,Probe) for cap in CAPS}
if __name__=='__main__':emit(paired,342000,64)
