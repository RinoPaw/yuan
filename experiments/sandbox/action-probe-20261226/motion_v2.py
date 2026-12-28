"""Deterministic instrument for the movement proposal, not a deployed Yuan."""
from math import hypot, sin, cos, radians, sqrt, ceil
from pathlib import Path
from itertools import product
from functools import lru_cache
import sys,csv,json,time,resource
from collections import Counter
from statistics import fmean
FS=(.35,.5,.7)
DS=(5.,5.5,6.,6.5,7.)
BS=(.5,1.,2.)
ANGLES=(0.,.01,5.,15.,30.,45.,60.,75.,85.,89.99,90.)
WORLDS=tuple(product((0,1),(0,1),BS)) # both, local, b. Multiplicity implements equal weights.
R=.33
S=(0.,0.,0.,0.)
COUNT=Counter()
def angle(a):
    if a==0:return (1.,0.)
    if a==90:return (0.,1.)
    return cos(radians(a)),sin(radians(a))
def gains(f,h,x):
    both,local,b=h
    return (1.,1.) if local and x>=b else (f,f if both else 1.)
def advance(s,a,g):
    x,y,u,v=s
    k=.8-.001*hypot(u,v)
    U=k*u+.4*g[0]*a[0]
    V=k*v+.4*g[1]*a[1]
    return (x+.1*U,y+.1*V,U,V)
def toward(s,j,d):
    x,y=s[:2]
    dx,dy=(6-x,-y) if j==0 else (-x,d-y)
    z=hypot(dx,dy)
    return dx/z,dy/z
def contact(s,q,d):
    X,Y=q[:2]
    if X<6-R and Y<d-R:return None
    dx,dy=X-s[0],Y-s[1]
    k=dx*dx+dy*dy
    if not k:return None
    for j,(cx,cy) in enumerate(((6.,0.),(0.,d))):
        x,y=cx-s[0],cy-s[1]
        beta=x*dx+y*dy
        disc=beta*beta-k*(x*x+y*y-R*R)
        if disc<0:continue
        frac=(beta-sqrt(max(0.,disc)))/k
        if -1e-10<=frac<=1+1e-10:
            return j,max(0.,min(1.,frac))
    return None
def price(length,t):
    return length/24+t/60
@lru_cache(maxsize=90000)
def direct(s,j,d,f,both,b):
    # Predicted cost of the ordinary aim-at-target servo in one hypothesis.
    dist=0.
    for i in range(300):
        g=(1.,1.) if s[0]>=b else (f,f if both else 1.)
        q=advance(s,toward(s,j,d),g)
        dx=.1*hypot(q[2],q[3])
        hit=contact(s,q,d)
        if hit:
            r=hit[1]
            return price(dist+r*dx,.1*(i+r)),i+1
        dist+=dx
        s=q
    raise AssertionError('direct failed')
def select(s,H,d,f):
    costs=[0.,0.]
    for j in (0,1):
        for both,local,b in H:
            c,n=direct(s,j,d,f,both,b if local else 999.)
            COUNT['models']+=n
            costs[j]+=c
    return int(costs[1]<costs[0]-1e-12)
def filter_set(s,a,q,H,f):
    keep=[]
    for h in H:
        p=advance(s,a,gains(f,h,s[0]))
        if abs(p[2]-q[2])+abs(p[3]-q[3])<1e-10:keep.append(h)
    COUNT['models']+=len(H)
    assert keep
    return tuple(keep)
def estimate(s,a,q,g):
    k=.8-.001*hypot(*s[2:])
    return tuple(min(1.,max(.01,(q[i+2]-k*s[i+2])/(.4*a[i]))) if abs(a[i])>1e-10 else g[i] for i in (0,1))
def simple(s,d,g):
    fees=[]
    for x,y in ((6-s[0],-s[1]),(-s[0],d-s[1])):
        l=hypot(x,y)
        fees.append(price(l-R,.5*hypot(x/g[0],y/g[1])*(1-R/l)))
    return int(fees[1]<fees[0]-1e-12)
def simulate(f,d,h,kind,alpha=None):
    # h is used by plant only. Control uses f known from a common observed calibration.
    s=S; H=WORLDS; g=(f,1.); distance=0.; flips=0; chosen=-1; lock=-1
    nmodels=COUNT['models']; source=''; history=[]; shrink=[]
    for t in range(300):
        if t==0 and alpha is not None:
            a=angle(alpha);j=-1
        else:
            if kind=='local':j=simple(s,d,g)
            elif kind in ('east','north'):j=int(kind=='north')
            elif kind in ('masked','read'):
                if lock<0:
                    # The pose may itself expose the first feedback. Lock uses origin (same for both).
                    # The feedback arm sees only the updated candidate set, never the new pose at choice.
                    lock=select(S,H if kind=='read' else WORLDS,d,f)
                j=lock
            else:j=select(s,H,d,f)
            if chosen>=0 and chosen!=j:flips+=1
            chosen=j
            a=toward(s,j,d)
        q=advance(s,a,gains(f,h,s[0]))
        if kind=='local':g=estimate(s,a,q,g)
        if kind=='greedy' or (kind=='read' and t==0):
            new=filter_set(s,a,q,H,f)
            if len(new)!=len(H):shrink.append(str(t+1)+'/'+str(len(new)))
            H=new
        history.append('PEN'[j+1])
        dll=.1*hypot(*q[2:])
        hit=contact(s,q,d)
        if hit:
            end,r=hit
            walk=distance+r*dll
            secs=.1*(t+r)
            full=distance+dll
            k=.8-.001*hypot(*q[2:])
            stopped=full+k*dll
            stopmiss=hypot(q[0]+.1*k*q[2]-(6 if end==0 else 0),q[1]+.1*k*q[3]-(d if end==1 else 0))>R+1e-10
            return dict(goal='EN'[end],energy=price(walk,secs),metres=walk,seconds=secs,
                        full=price(full,.1*(t+1)),brake=price(stopped,.1*(t+2)),
                        miss=int(stopmiss),turns=flips,history=''.join(history),
                        evidence=' '.join(shrink),models=COUNT['models']-nmodels,angle=alpha)
        distance+=dll
        s=q
    raise AssertionError((f,d,h,kind,alpha,'300 steps'))

def envelope(length,f,best_release=999.,start_gain=None):
    # Upper envelope for axial component or speed. Once released, never reduce again.
    u=x=0.
    for i in range(300):
        g=(1. if x>=best_release else f) if start_gain is None else start_gain
        u=(.8-.001*u)*u+.4*g
        if x+.1*u>=length:
            return price(length,.1*i+(length-x)/u)
        x+=.1*u
    raise AssertionError('bound')
def bounds(f,d,h):
    both,local,b=h
    # East needs net x >=6-R. North without x>=b needs y>=d-R.
    east=envelope(6-R,f,b if local else 999.)
    north=envelope(d-R,f if both else 1.)
    # via the line x=b: reflect origin about the line then use triangle inequality.
    # For BOTH the norm is bounded by the x-only series up to earliest possible exit.
    via=envelope(hypot(2*b,d)-R,f if both else 1.,b if local else 999.)
    return east,north,via,min(east,north,via)
def pair_bound(f,d,both,b):
    a,c=(bounds(f,d,(both,l,b)) for l in (0,1))
    return min(a[1],.5*(min(a[0],a[2])+min(c[0],c[2])))
def save(out,name,rows):
    with open(out/(name+'.csv'),'x',newline='') as z:
        w=csv.DictWriter(z,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def check():
    a=angle(0); out=[]
    for f in FS:
        s=advance(S,a,(f,1.))
        stop=advance(s,(0.,0.),(f,1.))
        assert abs(s[0]-.04*f)<1.e-14
        for h in WORLDS:
            p=advance(S,a,gains(f,h,0.))
            assert p==s
            row=dict(f=f,both=h[0],local=h[1],b=h[2],common_cost=price(stop[0],.2))
            for x,name in [(0.,'inside'),(3.,'outside')]:
                for aa in (0,90):
                    v=advance(S,angle(aa),gains(f,h,x))
                    row[name+str(aa)]=round(100*hypot(v[0],v[1]),10)
            out.append(row)
        for both,b in product((0,1),BS):
            s=q=S
            for i in range(30):
                test_a=angle([0,45,90,135,180,225,270,315][i%8])
                assert s[0]<b
                s=advance(s,test_a,gains(f,(both,0,b),s[0]))
                q=advance(q,test_a,gains(f,(both,1,b),q[0]))
                assert s==q
        assert advance(S,angle(90),gains(f,(0,1,.5),0))!=advance(S,angle(90),gains(f,(1,1,.5),0))
    return out

def main(out):
    out.mkdir()
    save(out,'checks',check())
    rows=[]; costs=[]; grid=[]; sensor=[]; prices=[]
    for f in FS:
        for a in ANGLES:
            va,vb=(advance(S,angle(a),(f,k)) for k in (1.,f))
            sensor.append(dict(f=f,angle=a,sep=abs(va[3]-vb[3]),
                               exact=int(abs(va[3]-vb[3])>1e-10),round01=int(round(va[3],2)!=round(vb[3],2))))
    save(out,'sensor',sensor)
    for f,d in product(FS,DS):
        t0=time.process_time()
        direct.cache_clear()
        first=select(S,WORLDS,d,f)
        acts={}
        for z in ('east','north','local','greedy'):
            acts[z]=[simulate(f,d,h,z) for h in WORLDS]
        for a in ANGLES:
            A=[simulate(f,d,h,'greedy',a) for h in WORLDS]
            acts[a]=A
            for h,v in zip(WORLDS,A):
                grid.append(dict(f=f,d=d,both=h[0],local=h[1],b=h[2],**v))
        # Perfect enumeration of the discrete hypothesized plant distribution, not access to actual case.
        best=min(ANGLES,key=lambda a:fmean(v['energy'] for v in acts[a]))
        est=sum(r['models']+len(r['history']) for a in ANGLES for r in acts[a])
        eps=(.01,89.99)[first]
        assert all(abs(u['energy']-w['energy'])<1e-10 for u,w in zip(acts['greedy'],acts[(0.,90.)[first]]))
        for label,a in [('active',best),('tiny',eps),('diagonal',45.),('lateral',90.)]:
            acts[label]=acts[a]
        for label in ('masked','read'):
            acts[label]=[simulate(f,d,h,label,best) for h in WORLDS]
        blind=min(('east','north'),key=lambda k:fmean(v['energy'] for v in acts[k]))
        acts['blind']=acts[blind]
        for i,h in enumerate(WORLDS):
            both,loc,b=h
            be,bn,bv,known=bounds(f,d,h)
            pair=pair_bound(f,d,both,b)
            oracle=min((acts['east'][i],acts['north'][i]),key=lambda x:x['energy'])
            base=dict(f=f,d=d,both=both,local=loc,b=b)
            assert abs(acts['east'][i]['energy']-be)<1e-10
            assert abs(acts['north'][i]['energy']-bn)<1e-10
            assert known<=oracle['energy']+1e-10
            costs.append(dict(**base,lb_E=be,lb_N=bn,lb_exit_N=bv,lb_true=known,lb_paired=pair,
                              oracle=oracle['energy'],oracle_goal=oracle['goal']))
            for label in ('east','north','blind','local','greedy','tiny','diagonal','lateral','active','masked','read','oracle'):
                v=oracle if label=='oracle' else acts[label][i]
                assert known<=v['energy']+1e-10
                rows.append(dict(**base,policy=label,**v))
        for label in ('east','north','local','greedy','tiny','diagonal','lateral','active','masked','read'):
            assert fmean(x['energy'] for x in acts[label])>=fmean(x['lb_paired'] for x in costs[-12:])-1e-10
        prices.append(dict(f=f,d=d,first='EN'[first],active_angle=best,prior_steps=est,
                            cache_misses=direct.cache_info().misses,cpu_all=time.process_time()-t0))
        print('group',f,d,'first',first,'angle',best, 'cpu',round(time.process_time()-t0,3),flush=True)
    save(out,'policies',rows);save(out,'bounds',costs);save(out,'candidates',grid);save(out,'planning',prices)
    mini=[]
    for name,ok in [('all',lambda r:True),('central',lambda r:r['f']==.5 and r['b']==1 and r['d']==6),
                    ('two',lambda r:r['f']==.5 and r['b']==1 and r['d']==6 and r['both']==r['local'])]+[
                    ('D'+str(d),lambda r,d=d:r['d']==d) for d in DS]:
        for method in list(dict.fromkeys(r['policy'] for r in rows))+['uniform']:
            group=[r for r in (grid if method=='uniform' else rows) if ok(r) and (method=='uniform' or r['policy']==method)]
            item=dict(group=name,policy=method,n=len(group))
            item.update({k:fmean(r[k] for r in group) for k in ('energy','metres','seconds','turns','full','brake','miss','models')})
            item.update({'reach'+str(t):fmean(float(r['seconds']<=t) for r in group) for t in (4,6,8)})
            mini.append(item)
    save(out,'averages',mini)
    print('rows',len(rows),len(grid),'cpu',time.process_time(),'rss_kib',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print('all bound',fmean(x['lb_paired'] for x in costs),'true',fmean(x['lb_true'] for x in costs))
    print('policy | mean energy | time | full | miss | <=4,6,8')
    for r in mini:
        if r['group']=='all':
            print(r['policy'],*[round(r[k],7) for k in ('energy','seconds','full','miss','reach4','reach6','reach8')])
if __name__=='__main__':
    main(Path(sys.argv[1]))
