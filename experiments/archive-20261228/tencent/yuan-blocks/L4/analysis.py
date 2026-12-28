import json,sys,numpy as np
from collections import Counter
from streams import PHASES
def ci(x):
    x=np.asarray(x)
    z=np.random.default_rng(141).choice(x,(20000,len(x))).mean(axis=1)
    return '%+.6f [%+.6f,%+.6f]'%(x.mean(),*np.percentile(z,[2.5,97.5]))
def read(file,start,n):
    rows=list(map(json.loads,open(file)))
    assert [r['seed'] for r in rows]==list(range(start,start+n))
    for s in rows:
        assert len(s['tasks'])==36
        for t in s['tasks']:
            for k,v in t['arms'].items():
                assert v['work']==sum(v[j] for j in ['evals','fit','binds','extra'])<=s['cap']
                assert len(v['after'])<=2 or k=='all'
    return rows
def report(rows,arms):
    def vec(k,m,tag=None,ph=None):
        return np.array([np.mean([t['arms'][k][m] for t in r['tasks'] if (not tag or t['tag']==tag) and (not ph or t['phase']==ph)]) for r in rows])
    print('arm early loss late steps correct work evals binds extra skipped_checks ms')
    for k in arms:
        print(k,*(round(float(np.mean(vec(k,m))),6) for m in 'early loss late steps correct work evals binds extra skip ms'.split()))
    for k in arms:
        if k=='credit':continue
        print('credit -',k)
        for m in ['early','loss','steps','correct','work']:
            x=vec('credit',m)-vec(k,m)
            print(m,ci(x),'lower/higher',int(sum(x<0)),int(sum(x>0)))
    print('phases by arm: early MSE, success rate, top retained shapes at end')
    for phase in PHASES:
        for k in arms:
            ends=[next(t for t in reversed(r['tasks']) if t['phase']==phase)['arms'][k]['after'] for r in rows]
            print(phase,k,round(vec(k,'early',ph=phase).mean(),5),round(vec(k,'correct',ph=phase).mean(),4),Counter(x for e in ends for x in e).most_common(6))
    print('tag, early loss / exact hit rate:',arms)
    for tag in 'ABCDEFGHIJ':
        print(tag,*['%.5f/%.3f'%(vec(k,'early',tag).mean(),vec(k,'correct',tag).mean()) for k in arms])
    print('credit calls total and mean gain')
    events=[e for r in rows for t in r['tasks'] for e in t['arms']['credit']['calls'] if e[2]!=None]
    for block in sorted(set(e[1] for e in events)):
        v=[e[2] for e in events if e[1]==block]
        print(block,len(v), round(np.mean(v),6))
if __name__=='__main__':
    report(read('first.jsonl',341000,48),['empty','all','random','freq','credit'])
