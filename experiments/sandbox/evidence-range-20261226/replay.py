"""No work.py imports. Rebuild all requests, execute signed probes and work in XY."""
from pathlib import Path
import numpy as np
import csv,sys,time,resource
begin=time.process_time()
path=Path(sys.argv[1]);path.mkdir()
z=dict(np.load('original/world.npz'))
a=dict(np.load('original/actions.npz'))
s=dict(np.load('original/summary.npz'))
pol=a['policies'].tolist()
T,W=z['n'].shape
assert T==512 and W==4096 and len(pol)==31
assert np.array_equal(z['scene'],np.tile(np.arange(256),16))
assert np.array_equal(z['kind'],np.repeat(np.arange(8),512))
assert np.array_equal(z['speed'],np.tile(np.repeat([0,1],256),8))
assert np.isin(z['n'],[1,4]).all()
assert (z['state'][:,z['kind']==7,0]==z['state'][:,z['kind']==7,1]).all()
def prior(x):
    return np.pad(x.cumsum(axis=0)[:-1],[(1,0)]+[(0,0)]*(x.ndim-1))
def dot(x,y):
    return (x*y).sum(-1)
def xy(x):
    return np.stack((x.real,x.imag),axis=-1)
def unit(x):
    return np.exp(1j*x)
def rotate(v):
    return xy((v[...,0]+1j*v[...,1])*unit(rot))
def dec(command,report):
    return np.where(command*report>0,1,-1)
def assert_eq(x,y):
    assert np.array_equal(x,y),np.count_nonzero(x!=y)
def ex(x):
    return x[...,None]
def compare(x,y):
    diff=abs(x-y).max()
    assert diff<2e-11,diff
    return float(diff)
def prefix(x):
    return np.concatenate([np.zeros_like(x[:1]),x[:-1]])
def score(real):
    return ((real-goal)**2).sum(-1)+.05
def act_cost(plan):
    # Execute pair in the plane, verify cancellation and decode measured half difference.
    xp=plan*sign
    xm=-plan*sign
    compare(rotate(xp)+rotate(xm),np.zeros_like(sign))
    observed=(xp+noise[:,:,1,:]-xm-noise[:,:,2,:])/2
    sign_paid=dec(plan,observed)
    corrected=u*sign_paid
    compare(corrected,u*sign)
    for cmd in [plan,corrected]:
        res=cmd*sign
        reading=dec(cmd,res+noise[:,:,0,:])
        assert_eq(reading[mask],meas[mask])
        compare(dot(cmd,cmd),1.)
    first=score(rotate(plan*sign))
    correct=score(rotate(corrected*sign))
    direct=np.stack((first+(n-1)*correct,first*n),-1)
    verified=ex(n*correct+.10)
    bad=first>correct+1e-9
    return direct,verified,ex(bad),ex(n*correct)
intv=[slice(None),slice(48),slice(208,256),slice(256,304),slice(384,512)]
worst=0.
for start in range(0,W,256):
    sl=slice(start,start+256)
    rot=(np.pi/4)*z['rot'][sl].astype(float)
    angle=z['order'][:,sl].astype(float)*(np.pi/4)+.19
    goal=xy(unit(angle))
    g=xy(unit(angle-rot))
    # Quantize by angle in the calibrated frame, independently of ac/go arrays.
    u=np.round(xy(unit(np.rint((angle-rot)/(np.pi/4))*(np.pi/4))),14)
    u[abs(u)<1e-10]=0
    mask=u!=0
    n=z['n'][:,sl]
    sign=z['state'][:,sl]
    noise=z['eps'][:,sl].astype(float)
    meas=dec(u,u*sign+noise[:,:,0,:])
    assert_eq(meas[mask],sign[mask])
    times=np.arange(1,T+1)[:,None,None]
    prev=prefix(np.maximum.accumulate(times*mask,axis=0))
    age=times-prev
    hist=np.concatenate([np.ones_like(sign[:1]),meas])
    old=np.take_along_axis(hist,prev,axis=0)
    assert_eq(old,a['base'][:,sl])
    diff=mask&(meas!=old)
    e=prior(diff)
    total=prior(age*mask)
    assert_eq(total,prev)
    sample=prior(mask)
    def price(r,k=None):
        # Calculate cost difference directly by reversing one component at a time.
        inv=np.array([[-1,1],[1,-1]])
        penalty=((u[:,:,None,:]*inv-g[:,:,None,:])**2).sum(-1)-ex(((u-g)**2).sum(-1))
        risk=dot(penalty,np.minimum(.5,r))
        return ex(risk)*(rep if k is None else k)>.10
    rep=np.stack((np.ones_like(n),n),-1)
    m=np.unpackbits(a['flags'][:,sl],axis=-1,count=len(pol)).astype(bool)
    asks={k:m[...,i] for i,k in enumerate(pol)}
    def check(p,x):
        assert_eq(asks[p],np.broadcast_to(x,asks[p].shape))
    check('never',False);check('always',True)
    check('turn',ex(np.vstack((np.zeros_like(n[:1],bool),np.diff(z['order'][:,sl],axis=0)!=0))))
    for p in pol:
        if p.startswith('every'): check(p,times%int(p[5:])==0)
        if p.startswith('gap'): check(p,ex(((age>=int(p[3:]))&mask).any(-1)))
        if p.startswith('h'): check(p,price((1-(1-2*float(p[1:]))**age)*.5))
    check('pool',price(age*ex(e.sum(-1)/np.maximum(1,total.sum(-1)))))
    check('freq',price(e/np.maximum(1,sample)))
    risk=age*e/np.maximum(1,total)
    check('local',price(risk))
    check('all',price(risk,ex(n)))
    check('one',price(risk,1))
    assert_eq(asks['local'].sum(0),asks['shuffle'].sum(0))
    open_to=mask&(age>1)
    trials=prior(open_to).sum(2,keepdims=True)
    alts=prior((meas!=old[:,:,::-1])&open_to).sum(2,keepdims=True)
    reps=prior(diff&open_to).sum(2,keepdims=True)
    win=open_to&(alts<reps)
    assert_eq(win,a['borrow'][:,sl])
    est=np.where(win,old[:,:,::-1],old)
    check('contest',price(np.where(win,alts/np.maximum(1,trials),risk)))
    known=old
    if z['kind'][start]==7:
        assert np.all(z['kind'][sl]==7)
        known=np.broadcast_to(np.concatenate((np.ones_like(sign[:1,:,:1]),sign[:-1,:,:1])),sign.shape)
        oq=np.broadcast_to(z['h'][sl],age.shape)
    else:
        first=np.maximum(0,np.minimum(times,256)-prev)
        oq=.5*(1-(1-2*z['h'][sl])**first*(1-2*z['h2'][sl])**(age-first))
    check('oracle',price(oq))
    costs=[act_cost(u*p) for p in (old,est,known)]
    for k,p in enumerate(pol):
        branch={'contest':1,'oracle':2}.get(p,0)
        pred=(old,est,known)[branch]
        assert_eq((pred!=sign)&mask,a['wrong'][branch,:,sl])
        no,yes,incorrect,floor=costs[branch]
        f=asks[p]
        paid=np.where(f,yes,no)
        bad=incorrect&~f
        metrics=[paid,paid-floor,f,bad*rep,ex(n)+f*2,bad,incorrect&f,~incorrect&f]
        for j,iv in enumerate(intv):
            raw=np.stack([col[iv].mean(axis=0) for col in metrics],axis=-1)
            worst=max(worst,compare(raw,s['values'][j,k,sl]))
print('paired orders',W*T*2,'policies',len(pol),'decisions checked',W*T*2*len(pol))
print('worst absolute error',worst,'CPU',time.process_time()-begin,'peak KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
(path/'verified.txt').write_text('Decisions %d\nMax absolute discrepancy %.16g\n'%(W*T*2*len(pol),worst))
