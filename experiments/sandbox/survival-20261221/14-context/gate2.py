import numpy as np
# Trace the given fast update until first admission. Conditional on a module initialized at b.
def probe(b,stream):
    q=np.array([.05,.95])
    m=np.array([0.,b]);var=np.array([1e-6,.2]);cnt=np.array([10.,5.])
    peak=0.
    for i,(f,y) in enumerate(stream,1):
        r=y-(m@q)*f
        z=r+(m@q)*f
        w=np.exp(-.1*r**2/.100001)
        pr=np.r_[.98*q,0]+.02*np.r_[cnt,.05]/(cnt.sum()+.05)
        v=.1+f*f*np.r_[var,2.]
        logits=np.log(pr+1e-12)-.5*w*(np.log(v)+(z-f*np.r_[m,0.])**2/v)
        p=np.exp(logits-logits.max());p/=p.sum()
        peak=max(p[-1],peak)
        if p[-1]>.65:return i,tuple(round(float(x),8) for x in (q[1],z,r,w,p[-1]))
        q=p[:2]/(p[:2].sum()+1e-12)
        if q[1]>.5 and q[1]>q[0]:
            k=var[1]*f/(.1+var[1]*w*f*f+1e-8)
            m[1]+=w*k*(z-m[1]*f)
            var[1]=max(1e-4,(1-w*k*f)*var[1])
            cnt[1]+=w
    return None,float(peak)
for b in (1.,2.,4.,6.,8.):
    print('sign reversal',b,probe(b,[(1.,b)]*100+[(1.,-b)]*400))
    print('gap',b,probe(b,[(0.,5.)]*100+[(1.,2.5)]))
assert probe(6.,[(0.,5.)]*100+[(1.,2.5)])[0]==101
