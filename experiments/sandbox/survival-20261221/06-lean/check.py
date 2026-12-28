import numpy as np, gzip, json,csv,sys
from calibrate import y,take
name=sys.argv[1]
rows={(int(r['seed']),r['mode'],r['scene']):r for r in csv.DictReader(open(name+'.csv'))}
actions={}; n=0;rep=0
for seed,m,k,L in map(json.loads,gzip.open(name+'.jsonl.gz','rt')):
    r=rows.pop((seed,m,k));n+=len(L)
    assert len(L)==(240 if k=='prefix' else 120)
    assert abs(sum(v[0] for v in L)-float(r['net']))<1e-8
    if k!='prefix':
        assert actions.setdefault((seed,m),L[0][1])==L[0][1]
    E=24.;h=0
    for j,v in enumerate(L):
        E+=v[0]-5.25
        if E<=0 and h==0:h=j+1
    assert h==int(r['exit'])
    if seed%37==0 and m in ['original','scale','rich'] and k in ['prefix','A']:
        if k=='prefix':
            s=y.Experiment(seed)
            if m=='rich':s.brain=y.Learner(rich=True)
        for v in L:
            z=take(s,'plain' if m=='original' else 'scale')
            assert z[:3]==v[:3] and z[8]==v[3]
            rep+=1
assert not rows
print('Rows aligned, energy and common initial action verified; steps, baseline replay steps',n,rep)
