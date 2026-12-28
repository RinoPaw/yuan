from mixed import target
from experiment import *
from blocks_open import open_library

TAGS=['empty','strict','free','extra_random','full']
CASES=['cube','repeated','distinct','simple']

def paired(seed):
    source,library=learn(stream(seed,0,True))
    old=propose(library,D)
    free=open_library(library,D)
    full=degree(D,3)
    rng=np.random.default_rng([seed,184])
    missing=sorted(set(full)-set(old))
    # In these tests both libraries are of degree three. Mirror the number of extras.
    random_extra=old+tuple(missing[j] for j in rng.choice(len(missing),len(free)-len(old),replace=False))
    groups=dict(empty=(),strict=old,free=free,extra_random=random_extra,full=full)
    out={}
    for s,j in zip(CASES,[4,0,1,None]):
        data=target(seed,j) if j is not None else stream(seed,2,False)
        out[s]={k:learn(data,groups[k])[0] for k in rng.permutation(TAGS).tolist()}
    return dict(seed=seed,source=source,library=library,sets=out)

def summary(path='transfer.jsonl'):
    from report import ci
    rows=list(map(json.loads,open(path)))
    assert [r['seed'] for r in rows]==list(range(333000,333096))
    print(Counter(str(r['library']) for r in rows))
    print('source traces with a cube',sum(any(len(t)==3 and len(set(t))==1 for step,terms,used in r['source']['trace'] for t in terms) for r in rows))
    for s in CASES:
        group=[r['sets'][s] for r in rows]
        print(s,'exact, early, late, offers, avg evals')
        for k in TAGS:
            print(k,sum(r[k]['exact'] for r in group),*[round(float(np.mean([r[k][q] for r in group])),6) for q in ('early','late','offers','evals')])
        for b in ['strict','extra_random','full']:
            print('free minus',b,*[ci([q['free'][k]-q[b][k] for q in group]) for k in ['early','exact']])

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='summary':summary()
    else:
        with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv)>1 else 4) as ex:
            for row in ex.map(paired,range(333000,333096)):print(json.dumps(row),flush=True)
