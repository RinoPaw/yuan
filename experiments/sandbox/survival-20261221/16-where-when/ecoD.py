import numpy as np
from math import sin,pi
def weather(s,u):
    n=np.arange(96)[:,None]%48
    T=14+10*np.sin(2*pi*(np.arange(96)[:,None]%u)/u)+np.array([0.,-2.])
    R=16.*(n%4==np.array([0,2]))
    start=56
    if s:
        rng=np.random.default_rng(s)
        start=int(rng.integers(54,61))
        T+=rng.uniform(-1.5,1.5,T.shape)
        R*=rng.uniform(.8,1.2,R.shape)
    return T,R,start
def plot(s,j,drought,u,dates):
    T,R,start=weather(s,u)
    if drought:R[start:start+16,j]=0
    b=[[(100.,1.,1.),(70.,.5,0.)],[(25.,0.,0.),(55.,.25,0.)]][j]
    S,M=6.,18.
    temp=[];water=[];out=[];daily=[]
    for d in range(97):
        skip=set()
        if d in dates:
            y=0.
            for k,(g,p,a) in enumerate(b):
                if g==100:
                    y=max(y,6*p*min(1.,2*(1.-a/6)))
                    skip.add(k);b[k]=(0.,0.,0.)
            out.append([sum(temp[-4:])/4,sum(water[-4:])/4,y])
        if d==96:break
        t,r=float(T[d,j]),float(R[d,j])
        q=(S+r/2)/4;S=3*q
        M=max(0.,min(30.,M+r/2+(.4 if j else .2)*q)-(1+.06*max(0.,t)+.15))
        temp.append(t);water.append(q)
        for k,(g,p,a) in enumerate(b):
            if k in skip:continue
            if g<100:
                ng=min(100.,g+max(0.,min(t,25.)-5))
                p=min(1.,p+min(1.,M/12)*max(0.,ng-max(g,40.))/60)
                lost=(g<40 and ng>=20 and t<4) or (ng==100 and p<.3)
                b[k]=(0.,0.,0.) if lost else (ng,p,0.)
            else:
                a+=2**((t-15)/10)
                b[k]=(0.,0.,0.) if a>=6 else (g,p,a)
        daily.append([S,M,q,*b[0],*b[1]])
    return np.array(out),np.array(daily)
