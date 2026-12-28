from settled import *
from math import exp,sin,tanh,pi
def climate(storm):
    M=18.;se=sw=6.;out=[]
    h=(1+tanh(58/8))/2
    G=lambda a,b:exp(-(a/b)**2)
    H=G(58,15)*(18-12*G(22-72,13))
    delta=-.35*H+2-2*G(94,20)*G(-42,18)
    ce=.45*G(6-5*sin(22/12),20);cw=.4*G(100-5*sin(22/12),20)
    for d in range(96):
        t=14+10*sin(2*pi*(d+.5)/48)+delta-18*(storm and d in [52,53])
        wind=(9 if storm and d==73 else 3)*(1+.5*G(58,15)-.5*G(-10,22)*G(8,20))
        assert wind<6
        re=16.*(d%4==0 and not(storm and 56<=d<=71));rw=16.*(d%4==2)
        qe=(se+re/2)/4;qw=(sw+rw/2)/4
        se=3*qe;sw=3*qw
        M=max(0.,min(30.,M+(h*re+(1-h)*rw)/2+h*ce*qe+(1-h)*cw*qw)-1-.06*max(t,0)-.05*wind)
        out.append((t,min(M/12,1.)))
    return out
climates=[climate(False),climate(True)]
def after(phase,b,a,d,dt,weather,pick):
    g=[25,70,100,100][phase]
    for i,(T,w) in enumerate(climates[weather][d:d+dt]):
        if i==0 and pick:
            g=b=a=0.;continue
        if g<100:
            new=min(100.,g+max(0.,min(25.,T)-5))
            b=min(1.,b+w*max(0.,new-max(40,g))/60)
            if (g<40 and new>=20 and T<4) or (new==100 and b<.3):
                g=b=a=0.
            else:g=new
        else:
            a+=2**((T-15)/10)
            if a>=6:g=b=a=0.
    if g!=100:return 0.,0.
    return 6*b*min(1.,2*(1-a/6)),(1+2*min(2,int(3*b)))*(1 if a<3 else .5)
def generate(s):
    r=np.random.default_rng(s)
    for t in range(432):
        d,dt,w,p,h,coin,access=[int(i) for i in r.integers([0,2,0,0,0,0,0],[84,13,2,4,2,2,2])]
        x=states[int(r.integers(36))]
        b=0. if not p else r.random()*.5 if p==1 else r.uniform(.3,1.)
        a=0. if p<2 else r.random()*3+3*(p==3)
        no=after(p,b,a,d,dt,w,False)
        yes=after(p,b,a,d,dt,w,True) if p>=2 else no
        pick=int(h and p>=2)
        y,seen=yes if pick else no
        yield [s,t,*x,d,dt,w,p,b,a,pick,coin,access,y,seen,no[0],yes[0],home(x,x[0]),branch(x,y,3,seen)]
if __name__=='__main__':
    import gzip
    with gzip.open('fruit.csv.gz','xt',compresslevel=2) as f:
        wr=csv.writer(f)
        wr.writerow('s t distance energy shelf date elapsed storm phase b age picked tie access y seen unpicked pickedY home go'.split())
        for s in range(380000,380256):wr.writerows(generate(s))
