from replicate import Probe,emit,run_seed
import run
from run import Online,stream,np,perf_counter,evaluate
import json
from analysis import ci
from check_results import check

ARMS=('freq','credit','wide')

class Fallback(Online):
    def check(self,X,y):
        old=self.skip
        super().check(X,y)
        if self.skip==old or not self.columns:
            return
        self.skip=old
        cols,offers=self.columns,self.proposals
        self.columns,self.proposals={},set()
        try:
            super().check(X,y)
            if self.skip==old:self.nbase+=1
        finally:
            self.columns,self.proposals=cols,offers
    nbase=0

def paired(seed):
    # Same timing and order conventions as run.py. Only payment failure differs.
    rng=np.random.default_rng([seed,996])
    arms=[(k,b) for k in ARMS for b in (0,1)]
    agents={key:Probe(key[0],seed) for key in arms}
    out={str(b):dict(seed=seed,cap=900,tasks=[]) for b in (0,1)}
    for data,meta in stream(seed):
        results=[{},{}]
        for i in rng.permutation(len(arms)):
            k,b=arms[i]
            p,r=run.task(agents[k,b],data,900,engine=Fallback if b else Online,record_base=True)
            results[b][k]=evaluate(p,r,meta)
        for b in (0,1):
            out[str(b)]['tasks'].append(dict(phase=meta[0],tag=meta[1],truth=meta[2],arms=results[b]))
    return out

def load_fallback():
    with open('fallback.jsonl') as f:pairs=[json.loads(s) for s in f]
    batches=[[r[str(b)] for r in pairs] for b in (0,1)]
    for group in batches:
        check(group,344000,48,900,ARMS)
        for row in group:
            for t in row['tasks']:
                for v in t['arms'].values():assert v['nbase']+v['skip']<=10
    return batches
def summary():
    groups=load_fallback()
    print('arm metric before after delta [95% paired bootstrap CI]')
    for k in ARMS:
        for m in ('early','loss','late','steps','correct','work','skip','nbase','ms'):
            a,b=[np.array([np.mean([t['arms'][k][m] for t in s['tasks']]) for s in g]) for g in groups]
            print(k,m,round(a.mean(),6),round(b.mean(),6),ci(b-a))
    print('After fallback: credit minus comparison, paired by stream')
    for k in ('wide','freq'):
        for m in ('early','loss','correct'):
            diff=[np.mean([t['arms']['credit'][m]-t['arms'][k][m] for t in r['tasks']]) for r in groups[1]]
            print(k,m,ci(diff))
if __name__=='__main__':
    import sys
    if len(sys.argv)>1 and sys.argv[1]=='report':summary()
    else:emit(paired,344000,48)
