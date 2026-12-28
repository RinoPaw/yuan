from scan import *
k='64_J'
ids=[27406,28954,29618,30726,32549,35955]
ls=[[n,*r] for n,r in enumerate(load(k,'lineage',8),1) if r[2] in ids or r[4]==30726 or r[5]==30726]
ac=[[n,*r] for n,r in enumerate(load(k,'events',8),1) if r[5] in ids]
fl=[[n,*r] for n,r in enumerate(load(k,'flux',10),1) if r[6] in ids or r[2]==30726]
assert not any(r[5]==30726 or r[6]==30726 for r in ls)
assert not any(r[6]==30726 and r[2]==0 for r in ac)
save('case',dict(life=ls,events=ac,flux=fl))
