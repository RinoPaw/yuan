from experiment import *
MODES=['empty','full','library','anchor','anchor_full']
TESTS=['repeated','distinct','separate_rep','separate_dist','cube']

class Anchored(Builder):
    """Restrict only cross-task suggestions. Primitive growth stays available."""
    def __init__(self,d,offers):
        super().__init__(d,offers)
        self.all_offers=offers
        self.leaves={e:set(factors(e)) for e in offers}

    def search(self,X,y):
        used={j for term in self.g[1:] for j in factors(term)}
        self.offers=tuple(e for e in self.all_offers if used & self.leaves[e])
        super().search(X,y)

def target(seed,test):
    rng=np.random.default_rng([seed,test,50])
    a,b,c,d=map(int,rng.permutation(4)+4)
    ix=[(a,a,b),(a,b,c),(a,a,b),(a,b,c),(a,a,a)][test]
    j=a if test<2 else d
    X=rng.uniform(-1,1,(72,D))
    w=rng.uniform([.25,.7],[.55,1.15])*rng.choice([-1.,1.],2)
    y=w[0]*X[:,j]+w[1]*np.prod(X[:,ix],axis=1)
    return X,y,y+rng.normal(0,.06,len(X)),[leaf(j),product(ix)]

def run_arm(data,library,mode):
    X,y,obs,truth=data
    t=perf_counter()
    offers=(() if mode=='empty' else degree(D,3) if mode in ('full','anchor_full') else propose(library,D))
    model=(Anchored if mode.startswith('anchor') else Builder)(D,offers)
    err=[]
    for x,z,label in zip(X,y,obs):
        err.append((model.predict(x)-z)**2)
        model.observe(x,label)
    ms=(perf_counter()-t)*1000
    return dict(early=float(np.mean(err[:36])),late=float(np.mean(err[36:])),
                exact=int(set(model.g[1:])==set(truth)),evals=model.evals,ms=ms,
                truth=list(map(factors,truth)),final=list(map(factors,model.g[1:])),trace=model.trace)
def trial2(seed):
    source=[learn(stream(seed,i,True)) for i in range(2)]
    library=tuple(sorted(set(source[0][1]+source[1][1])))
    out={}
    rng=np.random.default_rng([seed,99])
    for idx,task in enumerate(TESTS):
        data=target(seed,idx)
        out[task]={mode:run_arm(data,library,mode) for mode in rng.permutation(MODES).tolist()}
    return dict(seed=seed,source=source,library=library,sets=out)

if __name__=='__main__':
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv)>1 else 4) as ex:
        for row in ex.map(trial2,range(332000,332096)):print(json.dumps(row),flush=True)
