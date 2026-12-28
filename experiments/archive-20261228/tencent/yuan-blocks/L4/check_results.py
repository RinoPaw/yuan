"""Check experiment invariants, compute paired summaries and retention diagnostics."""
from replicate import ARMS,CAPS,coverage
from run import POLICIES
from streams import PHASES,ORDER,stream
from analysis import read,report,ci
import json
from itertools import combinations
import numpy as np
from blocks_open import fill

def check(rows,start,n,cap,arms):
    assert [s['seed'] for s in rows]==list(range(start,start+n))
    for s in rows:
        assert s['cap']==cap and len(s['tasks'])==36
        for t,(_,meta) in zip(s['tasks'],stream(s['seed'])):
            assert t['phase']==meta[0] and t['tag']==meta[1]
            assert list(map(tuple,t['truth']))==meta[2]
            assert sorted(t['arms'])==sorted(arms)
            for k,v in t['arms'].items():
                assert v['work']==sum(v[j] for j in ['evals','fit','binds','extra'])<=cap
                assert v['fit']==60 and len(v['trace'])==10
                assert len(v['after'])<=2 or k=='all'
                assert k!='empty' or not v['after']
                assert v['extra']==(13*sum(e[0]<60 for e in v['calls']) if k=='credit' else 0)
                assert all(np.isfinite(v[m]) for m in ['early','late','loss','ms'])
                hit=61
                for j,terms in reversed(v['trace']):
                    if set(map(tuple,terms))!=set(meta[2]):break
                    hit=j
                assert hit==v['steps'] and int(hit<=60)==v['correct']
def diag(rows,arms):
    print('arm | mean library size | mean distinct instantiations | redundant 2-slot libraries / all task endings | retained 111 after task 36')
    for k in arms:
        libraries=[t['arms'][k]['after'] for r in rows for t in r['tasks']]
        sets=[[set(fill(tuple(map(int,key)),6)) for key in d] for d in libraries]
        print(k, round(np.mean(list(map(len,sets))),3),round(np.mean([len(set().union(*a)) for a in sets]),3),
            sum(len(a)==2 and (a[0]<=a[1] or a[1]<=a[0]) for a in sets),'/',len(sets),
            sum('111' in r['tasks'][-1]['arms'][k]['after'] for r in rows))
    print('Current vs previous regime: #streams retaining 22 at end of task 30')
    for k in arms:
        print(k,sum('22' in r['tasks'][29]['arms'][k]['after'] for r in rows))

def load():
    first=read('first.jsonl',341000,48)
    check(first,341000,48,3600,POLICIES)
    with open('repeat.jsonl') as f:rep=[json.loads(line) for line in f]
    both=[]
    for cap in CAPS:
        rows=[r[str(cap)] for r in rep]
        check(rows,342000,64,cap,ARMS)
        both.append(rows)
    return first,*both
if __name__=='__main__':
    first,*both=load()
    print('First batch diagnostics')
    diag(first,POLICIES)
    for cap,rows in zip(CAPS,both):
        print('Repeat budget',cap)
        report(rows,list(ARMS))
        diag(rows,ARMS)
