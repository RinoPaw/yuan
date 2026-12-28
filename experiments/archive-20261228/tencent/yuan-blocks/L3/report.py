import sys,json,numpy as np
from collections import Counter
from experiment import NAMES,ARMS
def ci(x):
    lo,hi=np.percentile(np.random.default_rng(2301).choice(x,(20000,len(x))).mean(1),[2.5,97.5])
    return tuple(round(float(t),6) for t in (np.mean(x),lo,hi))
def summarize(path,start,n):
    rows=[json.loads(s) for s in open(path)]
    assert [r['seed'] for r in rows]==list(range(start,start+n))
    for i in range(2):
        print('source',i,sum(r['source'][i][0]['exact'] for r in rows),Counter(str(r['source'][i][1]) for r in rows))
    for s in NAMES:
        sels=[r['sets'][s] for r in rows]
        print(s,'early late exact evals medianMs activated')
        for k in ARMS:
            q=[t[k] for t in sels]
            print(k,*(round(float(np.mean([r[m] for r in q])),6) for m in ('early','late')),
                sum(r['exact'] for r in q),int(np.mean([r['evals'] for r in q])),
                round(float(np.median([r['ms'] for r in q])),2),sum(any(e[2] for e in r['trace']) for r in q))
        print('same vs random candidate count mismatches',sum(t['same']['offers']!=t['random']['offers'] for t in sels))
        for b in ['empty','random','other','full3']:
            print('same minus',b,*(ci([r['same'][k]-r[b][k] for r in sels]) for k in ('early','late','exact')))
if __name__=='__main__':summarize('run.jsonl',331000,64)
