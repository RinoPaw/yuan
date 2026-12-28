import numpy as np,math
# Optimistic odds against permanent zero alone, denominator drops every other alternative
p=(.02*.05/(15+12000+.05)+1e-12)/(.02*10/(15+12000+.05)+1e-12)
odds=p*math.exp(.100001/(2*.1*.1*math.e))
print('prior odds bound',p,'posterior odds bound',odds,'prob bound',odds/(1+odds))
r=np.linspace(0,10,10001)
w=np.exp(-.1*r**2/.100001)
best=0.
for phi in np.r_[0,np.geomspace(1e-5,1e4,1801)]:
    v0=.1+1e-6*phi**2
    v1=.1+2*phi**2
    v=p*np.exp(.5*w*(np.log(v0/v1)+r**2*(1/v0-1/v1)))
    best=max(best,float(np.max(v/(1+v))))
print('grid upper envelope',best)
assert best<=odds/(1+odds)<.031
def alarm(scale,regular):
    ema=M=1.
    rng=np.random.default_rng(431)
    peak=M
    for i in range(12000):
        # Constant versus a random sign, same squared error, empty predictor
        z=scale*(1 if regular else rng.choice([-1,1]))
        delta=min(.8,max(-.8,(z*z-ema)/(ema+.05)))
        M=max(1.,M*(1+.2*delta))
        peak=max(peak,M);ema=.99*ema+.01*z*z
        if i>=399 and M>=100:return (i+1,M)
    return (None,peak)
for scale in (1.,2.,6.):
    a,b=alarm(scale,True),alarm(scale,False)
    assert a==b
    print('scale, constant, random sign',scale,a,b)
