import json,csv,gzip,numpy as np,sys
import run
from collections import defaultdict
D={}
class Replay:
    def write(self,L):
        i,m,k,rows=json.loads(L)
        assert D[i,m,k]==rows
for family in sys.argv[1:]:
    start={};count=0;replay=0
    a={(int(r['seed']),r['mode'],r['scene']):r for r in csv.DictReader(open(family+'/sample.csv'))}
    T=defaultdict(list)
    for i,m,k,rows in map(json.loads,gzip.open(family+'/sample.jsonl.gz','rt')):
        if i==91483001:D[i,m,k]=rows
        r=a.pop((i,m,k))
        assert len(rows)==(240 if k=='prefix' else 120)
        if k!='prefix':
            assert start.setdefault((i,m),rows[0][1])==rows[0][1]
            T[i,m].append(float(r['net']))
        count+=len(rows)
        e=24.;out=0;tot=0.
        for step,v in enumerate(rows):
            e+=v[0]-5.25
            tot+=v[0]
            if e<=0 and not out:out=step+1
        assert out==int(r['exit']) and abs(tot-float(r['net']))<1e-7
    assert not a and count==345600
    run.name=family
    for m in ['scale','lean','plane','hybrid','online']:
        for r in run.one(91483001,m,Replay()): replay+=1
    print(family,'steps',count,'matched first seed',replay)
    for m in ['scale','online','lean','plane','hybrid']:
        v=[np.mean(w) for (i,k),w in T.items() if k==m]
        print(m,round(np.mean(v),3))
