"""Reconstruct L3 pools from the previous transfer.py (D=8, seeds 333000..333095)."""
from blocks import *
d=8
old=set(bind((2,1),d))
rest=sorted(set(degree(d,3))-old)
covered=0
for seed in range(333000,333096):
    a,b,*_=np.random.default_rng([seed,0,50]).permutation(4)+4
    assert product(tuple(sorted([a,a,b]))) in old
    i=int(np.random.default_rng([seed,4,50]).permutation(4)[0])+4
    rng=np.random.default_rng([seed,184])
    extra={rest[j] for j in rng.choice(len(rest),8,replace=False)}
    covered+=int(product((i,i,i)) in extra)
print('Strict pool',len(old),'remaining pool',len(rest),'random extra',8)
print('Target in pool for x²y: 96/96, cube:',covered,'/96 (coverage only)')
# Directly rerun the cube + extra linear term condition.
counts=Counter()
for seed in range(333000,333096):
    rng=np.random.default_rng([seed,4,50])
    a,b,c,j=map(int,rng.permutation(4)+4)
    X=rng.uniform(-1,1,(72,d))
    w=rng.uniform([.25,.7],[.55,1.15])*rng.choice([-1.,1.],2)
    y=w[0]*X[:,j]+w[1]*X[:,a]**3+rng.normal(0,.06,len(X))
    true_cube=product((a,a,a))
    extra={rest[z] for z in np.random.default_rng([seed,184]).choice(len(rest),8,replace=False)}
    model=Builder(d,sorted(old|extra))
    for x,z in zip(X,y):model.observe(x,z)
    hit=set(model.g[1:])=={leaf(j),true_cube}
    counts[true_cube in extra,hit]+=1
    if true_cube not in extra and hit:print('greedy path',seed,model.trace)
print('Cube (in pool, exact)',counts)
