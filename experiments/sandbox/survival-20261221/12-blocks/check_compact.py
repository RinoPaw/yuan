from compact import IncrementalPlayer
from blocks12 import *
for seed in [354910,354911]:
    lib,_=acquire(seed)
    for arm in ('warmGateRandom','warmGateFull'):
        a,b=[init(arm,seed,lib) for _ in range(2)]
        for data,_ in stream(seed):
            X,Y,cap=data
            p,q=[cls(pol,cap,6,60) for cls,pol in [(Player,a),(IncrementalPlayer,b)]]
            p.cost['routing']+=1;q.cost['routing']+=1
            for x,y in zip(X,Y):
                assert abs(p.step(x,y)-q.step(x,y))<1e-9
                assert p.g==q.g and p.calls==q.calls and p.cost==q.cost
            a.finish(p);b.finish(q)
print('144 tasks, 8640 matched steps')
