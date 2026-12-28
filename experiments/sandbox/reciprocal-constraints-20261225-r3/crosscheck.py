"""Post-run local check. Recompute first-passage probabilities by sparse linear solve."""
import csv,json,sys
from pathlib import Path
import scipy,numpy as np
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve

if not __debug__: raise SystemExit('Use normal mode')
base=Path('results')
original=json.loads((base/'passage.json').read_text())
summary=json.loads((base/'summary.json').read_text())
states={(a,n-a): n*(n+1)//2-1+a for n in range(1,64) for a in range(n+1)}
Q=lil_matrix((len(states),len(states)))
right=np.zeros(len(states))
for (a,b),idx in states.items():
    # Integer-scaled rate expressions, in direction +B, -B, +A, -A.
    rates={(a,b+1):80.64*a/(240+a),(a,b-1):.6*b,
           (a+1,b):800*b/(140+b),(a-1,b):.8*a}
    Q[idx,idx]=sum(rates.values())
    for st,rate in rates.items():
        if st in states: Q[idx,states[st]]=-rate
        elif sum(st)==64: right[idx]+=rate
        else: assert rate==0 or st==(0,0)
Q=Q.tocsr()
x=spsolve(Q,right)
res=float(np.max(np.abs(Q@x-right)))
assert res<1e-9 and x.min()>=0 and x.max()<=1+1e-12
out={}
for key,(lo,hi) in original['bounds'].items():
    u=int(key[1:])
    h=float(x[states[(u,0) if key[0]=='A' else (0,u)]])
    assert lo-1e-12<=h<=hi+1e-12
    out[key]=h
q={'A1':.4032/(.4032+.8*1.205),'B1':4/(4+.6*.705)}
h11=float(x[states[1,1]])
for k in q: assert abs(q[k]*h11-out[k])<1e-12
data=list(csv.DictReader(open(base/'trials.csv')))
assert len(data)==len(set((r['root'],r['arm'],r['rep']) for r in data))==2048
table={}
for j,n in enumerate(['A1','B1','A4','A5']):
    group=[r for r in data if int(r['arm'])==j]
    assert len(group)==512
    def success(r):return min(int(r['A'])/367,int(r['B'])/81)>=.5
    def born(r):return int(r['first']) in (0,1)
    assert all(success(r)==(float(r['hit64'])>0)==(float(r['extinct'])<0) for r in group)
    recovered=sum(map(success,group))
    assert recovered==summary['arms'][n]['recovered']
    if j<2:
        nbirth=sum(map(born,group))
        assert all(born(r) or (int(r['events'])==1 and not success(r)) for r in group)
        assert nbirth==summary['arms'][n]['first_birth']
        table[n]=dict(born=nbirth,died_before_birth=512-nbirth,recovered=recovered,
                      recovered_given_birth=recovered/nbirth)
check=dict(python=sys.version.split()[0],numpy=np.__version__,scipy=scipy.__version__,
           states=len(states),residual=res,direct=out,first_birth=q,after_birth_passage=h11,
           single_start=table,every_hit_matched_endpoint=True)
print(json.dumps(check,indent=2))
