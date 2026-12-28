import numpy as np
D=6
N=60
PHASES=('start','repeat','noise','transfer','change','return')
# C=(3,1), D=(2,1) plus changing side terms. F,G,H appear once each.
ORDER=('AABCDE','AACCDD','AFGHDE','ABDCCD','IJIJIJ','ABCCDD')
# E regular quadratic, I,J new regime, J introduces (2,2)
def stream(seed):
    rng=np.random.default_rng(seed)
    contexts=rng.permutation(8).tolist()
    for phase,items in zip(PHASES,ORDER):
        for tag in rng.permutation(list(items)):
            a,b,c,d,e,f=map(int,rng.permutation(D))
            frame=contexts.pop() if tag=='D' else 0
            sides=[[(d,)],[(b,d)],[(c,c)],[(e,f)],[(a,)],[(b,)],[(a,c)],[(b,b)]][frame]
            terms={'A':[(a,a,a)],'B':[(a,b,c)],'C':[(a,a,a,b)],
                   'D':[(a,a,b)]+sides,'E':[(a,b)],'F':[(a,a,a,a)],
                   'G':[(a,a,b,c)],'H':[(a,b,c,d)],'I':[(a,),(d,e)],
                   'J':[(b,b,c,c),(d,)]}[str(tag)]
            if phase=='start':
                X=rng.uniform(-.4,1.6,(N,D))
            elif phase=='transfer':
                X=rng.uniform(-1.35,.9,(N,D))
            else:
                X=rng.uniform(-1.1,1.1,(N,D))
            weight=rng.uniform(.65,1.05,len(terms))*rng.choice([-1.,1.],len(terms))
            y=sum(w*np.prod(X[:,j],axis=1) for w,j in zip(weight,terms))
            labels=y+rng.normal(0,.04,N)
            yield (X,labels),(phase,str(tag),[tuple(sorted(j)) for j in terms],y)
