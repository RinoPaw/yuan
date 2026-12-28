"""Continuous work, delayed receipts. No access by controller to hidden changes."""
from pathlib import Path
import sys, time, resource
import numpy as np

S, T = 256, 512
names = ['fixed','rare','edge','often','split','unequal','swap','joint']
rate = np.array([[0,0],[.005,.005],[.015,.015],[.08,.08],[0,.08],[.002,.025],[0,.08],[.015,.015]])
periods = [2,4,8,16]
gaps = [2,3,4,6,8,12,16]
hazards = [.001,.0025,.005,.01,.015,.02,.025,.03,.05]
POLS = (['never','always','turn']+['every%d'%p for p in periods]+['gap%d'%p for p in gaps]+
        ['h%g'%h for h in hazards]+['pool','freq','one','all','local','contest','oracle','shuffle'])
W = S * len(names) * 2
B = 2-2*np.cos(.19)+.05
def generate():
    r = np.random.default_rng(262612260407)
    source=np.load('../revision-scope-20261226/original/common.npz')
    a,g=source['ac'],source['goal']
    ac=np.stack((a.real,a.imag),-1)
    go=np.stack((g.real,g.imag),-1)
    ac[np.abs(ac)<1e-10]=0
    assert (np.argmin(((go[:,None,:]-ac[None,:,:])**2).sum(2)+.05*(ac**2).sum(1),axis=1)==np.arange(8)).all()
    kind,speed,scene=np.indices((len(names),2,S)).reshape(3,-1)
    rot = r.integers(8,size=W,dtype=np.int8)
    order = np.empty((T,W),np.int8)
    order[0] = r.integers(8,size=W)
    for t in range(1,T):
        turn=r.random(W)<np.where(speed,.65,.20)
        order[t]=(order[t-1]+turn*r.integers(1,8,size=W))%8
    n = r.choice(np.array([1,4],np.int8),size=(T,W))
    h=rate[kind].copy()
    exchange=r.random(W)<.5
    h[exchange]=h[exchange,::-1]
    coin=r.random((T,W,2))
    joint=kind==7
    coin[:,joint,1]=coin[:,joint,0]
    h2=h.copy()
    h2[kind==6]=h2[kind==6,::-1]
    flips=coin<np.where((np.arange(T)>=T//2)[:,None,None],h2[None],h[None])
    state=np.where(np.cumsum(flips,axis=0)%2,-1,1).astype(np.int8)
    eps=r.normal(0,.04,(T,W,3,2)).astype(np.float32)
    # No policy gets a reading for an uncommanded axis. All legal signed commands
    # with nonzero projection have the same decoded measurement on this sample.
    assert np.max(np.abs(eps)) < np.min(abs(ac[ac!=0]))
    return dict(ac=ac,go=go,kind=kind,speed=speed,scene=scene,rot=rot,order=order,n=n,h=h,h2=h2,
                state=state,eps=eps)

def div(x,y):
    return x/np.maximum(y,1)
class Tracker:
    def __init__(self,w):
        self.last=np.ones((w,2),np.int8)
        self.age=np.ones((w,2),np.int16)
        self.err=np.zeros((w,2),np.int32)
        self.total=self.err.copy()
        self.samples=self.err.copy()
        self.borrow=np.zeros(w,np.int32)
        self.stay=self.borrow.copy()
        self.opps=self.borrow.copy()
    def decide(self,a,g,n,turn,t):
        active=a!=0
        d=self.age
        m=np.column_stack((np.ones_like(n),n))
        charge=4*np.abs(a*g)
        def needs(q,reps=m):
            loss=(charge*np.minimum(.5,q)).sum(1)
            return loss[:,None]*reps > .10
        q=d*div(self.err,self.total)
        can=active&(d>1)
        take=can&(self.borrow<self.stay)[:,None]
        estimate=np.where(take,self.last[:,::-1],self.last)
        cq=np.where(take,div(self.borrow,self.opps)[:,None],q)
        decisions=dict(never=False,always=True,turn=turn[:,None])
        for p in periods: decisions['every%d'%p]=(t%p==0)
        oldest=(d*active).max(1)
        for p in gaps: decisions['gap%d'%p]=(oldest>=p)[:,None]
        for p in hazards:
            decisions['h%g'%p]=needs((1-(1-2*p)**d)/2)
        decisions['pool']=needs(d*div(self.err.sum(1),self.total.sum(1))[:,None])
        decisions['freq']=needs(div(self.err,self.samples))
        decisions['one']=needs(q,1)
        decisions['all']=needs(q,n[:,None])
        decisions['local']=needs(q)
        decisions['contest']=needs(cq)
        return decisions, estimate, take
    def observe(self,active,read):
        opp=active&(self.age>1)
        bad=(read!=self.last)
        self.borrow+=((read!=self.last[:,::-1])&opp).sum(1).astype(np.int32)
        self.stay+=(bad&opp).sum(1).astype(np.int32)
        self.opps+=opp.sum(1).astype(np.int32)
        self.err+=bad&active
        self.total+=self.age*active
        self.samples+=active
        self.last[active]=read[active]
        self.age[active]=0
        self.age+=1

def simulate(z):
    tracker=Tracker(W)
    masks={k:np.empty((T,W,2),bool) for k in POLS}
    borrow=np.empty((T,W,2),bool)
    wrong=np.empty((3,T,W,2),bool)
    base=np.empty((T,W,2),np.int8)
    latest=np.ones(W,np.int8)
    survival=np.ones((W,2))
    joint=z['kind']==7
    for i in range(T):
        # The scheduler receives current task, time and history only.
        ix=(z['order'][i]-z['rot'])%8
        a=z['ac'][ix]; g=z['go'][ix]; n=z['n'][i]
        active=a!=0
        turn=z['order'][i]!=z['order'][max(i-1,0)]
        asks, alternative, borrow[i]=tracker.decide(a,g,n,turn,i+1)
        base[i]=tracker.last
        # Privileged reference isolated from scheduler memory.
        survival*=1-2*(z['h'] if i<T//2 else z['h2'])
        oq=(1-survival)/2
        oq[joint]=z['h'][joint]
        os=np.where(joint[:,None],latest[:,None],tracker.last)
        asks['oracle']=((4*np.abs(a*g)*oq).sum(1)[:,None]*np.column_stack((np.ones_like(n),n)))>.10
        for k,d in asks.items(): masks[k][i]=d
        # The environment produces actual feedback AFTER all requests.
        sign=z['state'][i]
        for u,point in enumerate([tracker.last,alternative,os]):
            wrong[u,i]=active&(point!=sign)
        # Decode one actual working observation (never probe arm).
        # Bound in generate() makes it identical for every arm, incl. after probing.
        cmd=a*tracker.last
        read=np.where((cmd*sign+z['eps'][i,:,0])*cmd>0,1,-1).astype(np.int8)
        tracker.observe(active,read)
        latest=np.where(active[:,0],read[:,0],read[:,1])
        survival[active]=1
    rng=np.random.default_rng(262612260408)
    masks['shuffle'][:]=rng.permuted(masks['local'],axis=0)
    assert np.array_equal(masks['shuffle'].sum(0),masks['local'].sum(0))
    assert np.array_equal(masks['one'][:,:,0],masks['local'][:,:,0])
    assert np.array_equal(masks['all'][:,:,1],masks['local'][:,:,1])
    return masks,wrong,base,borrow

def output(path,z,masks,wrong,base,borrow):
    np.savez(path/'world.npz',**z)
    np.savez(path/'actions.npz',policies=np.array(POLS),base=base,wrong=wrong,borrow=borrow,
             flags=np.packbits(np.stack([masks[k] for k in POLS],-1),axis=-1),worlds=np.array(names))
    ix=(z['order']-z['rot'])%8
    penalties=4*np.abs(z['ac'][ix]*z['go'][ix])
    n=z['n']
    intervals={'entire':slice(None),'first48':slice(0,48),'before48':slice(208,256),
               'after48':slice(256,304),'tail128':slice(-128,None)}
    stats=['paid','extra','probe','bad_steps','steps','bad_order','avoidable','waste']
    out=np.empty((len(intervals),len(POLS),W,2,len(stats)))
    for k,name in enumerate(POLS):
        miss=wrong[{'contest':1,'oracle':2}.get(name,0)]
        weight=(miss*penalties).sum(-1)
        for b,delay in enumerate((1,n)):
            ask=masks[name][:,:,b]
            bad=(weight>0)&~ask
            extra=.10*ask+weight*delay*(~ask)
            columns=(n*B+extra,extra,ask,bad*delay,n+2*ask,bad,(weight>0)&ask,(weight==0)&ask)
            for j,(lab,sl) in enumerate(intervals.items()):
                for c,v in enumerate(columns):
                    out[j,k,:,b,c]=np.mean(v[sl],axis=0)
    np.savez(path/'summary.npz',values=out,intervals=np.array(list(intervals)),stats=np.array(stats))
    print('size',T,W,'max abs sensor noise',abs(z['eps']).max(),'floor per move',B)
    print('main excess cost/contract')
    print(' '.join('%s=%.6f'%(k,v) for k,v in zip(POLS,out[0,:,:12*S,:,1].mean((1,2)))))

if __name__=='__main__':
    start=time.process_time()
    path=Path(sys.argv[1]); path.mkdir()
    print(sys.version,np.__version__,flush=True)
    z=generate()
    data=simulate(z)
    output(path,z,*data)
    print('CPU',time.process_time()-start,'peak KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
