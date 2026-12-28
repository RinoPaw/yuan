"""Replay without importing either scheduler. Small posterior checks via separate lists."""
from pathlib import Path
import numpy as np, sys, time
S,T,W=256,512,1536
path=Path(sys.argv[1]);path.mkdir()
def same(x,y):
    assert np.array_equal(x,y),(np.shape(x),np.shape(y))
def close(x,y):
    global worst
    e=float(np.abs(x-y).max())
    worst=max(e,worst)
    assert e<2e-10,e
def check(wanted,arr):
    assert (wanted==arr).all()
def oldmix(hist,tau):
    # Each row is (mass, successes, length), oldest to newest.
    p=[]; first=[(0.,.5,0.,0.,0.)]
    for i,bit in enumerate(hist):
        p=[(i*m,e,r) for m,e,r in p]+[(1.,0,0)]
        new=[]
        for m,e,r in p:
            n=e if bit else r-e
            new.append((m*(2*n+1)/(2*r+2),e+int(bit),r+1))
        total=sum(x[0] for x in new)
        p=[(m/total,e,r) for m,e,r in new]
        raw=sum(m*e/r for m,e,r in p)
        smooth=sum(m*(e+.5)/(r+1) for m,e,r in p)
        uniform=sum(e/r for m,e,r in p)/len(p)
        share=sum(m*max(0,r-max(0,len(p)-tau))/r for m,e,r in p)
        span=sum(m*r for m,e,r in p)
        first.append((raw,((i+1)*smooth+.5)/(i+2),uniform,share,span))
    return np.array(first)
def prefix(x):
    return np.concatenate([np.zeros_like(x[:1]),x[:-1]])
def xy(s):
    return np.stack((s.real,s.imag),-1)
def phase(x,ang):
    return xy((x[...,0]+1j*x[...,1])*np.exp(1j*ang))
def score(real,goal):
    return ((real-goal)**2).sum(2)+.05
def probe(x,r):
    return np.sign(x*r).astype(np.int8)
def audit(folder):
    global worst
    z=dict(np.load(folder+'/world.npz'))
    a=dict(np.load(folder+'/decisions.npz'))
    d=dict(np.load(folder+'/diagnosis.npz'))
    pol=a['pol'].tolist()
    tau=z['tau']
    flags=a['flags']
    trim=(1<<pol.index('reset'))-1
    def ask(k):return ((flags>>pol.index(k))&1).astype(bool)
    ix=np.arange(T)[:,None]
    # Complementary histories stay indistinguishable until the observation diverges.
    changed=(z['seen'][:,4*S:5*S]!=z['seen'][:,5*S:]).any(2)
    before=prefix(changed.cumsum(0))==0
    assert (changed& (ix<=tau[4*S:5*S])).sum()==0
    same((flags[:,4*S:5*S]&trim)[before],(flags[:,5*S:]&trim)[before])
    same(d['mixq'][:,4*S:5*S][before],d['mixq'][:,5*S:][before])
    assert np.all((tau[:4*S]>=160)&(tau[:4*S]<240))
    same(flags[:,2*S:3*S][ix<tau[:S]+144],flags[:,3*S:4*S][ix<tau[:S]+144])
    print(folder,'matched decisions before divergence',before.sum()*2*pol.index('reset'),
          'median orders to first distinct reading',np.median(np.where(changed.any(0),changed.argmax(0),T)-tau[-S:]))
    for k in range(6):
        sl=slice(S*k,S*(k+1))
        n=z['n'][:,sl]
        ang=z['order'][:,sl].astype(float)*np.pi/4+.19
        rot=z['rot'][sl].astype(float)*np.pi/4
        goal=xy(np.exp(1j*ang))
        target=xy(np.exp(1j*(ang-rot)))
        step=xy(np.exp(1j*np.round((ang-rot)/(np.pi/4))*np.pi/4))
        step[np.abs(step)<1e-9]=0
        use=step!=0
        slow=z['slow'][sl]
        ts=tau[sl]
        low=np.broadcast_to(np.arange(2)==slow[:,None],step.shape)
        risk=np.array([.005,.025]) if k==1 else np.array([0.,.08])
        ps=np.where(low,risk[0],risk[1])
        if k in (2,3):
            flip=(ix>=ts)&((k==2)|(ix<ts+144))
            ps[flip]=ps[flip,::-1]
        if k>=4:
            ps[ts,np.arange(S),slow]=1.
            assert use[ts,np.arange(S)].all()
            if k==5:ps[ix>ts]=.08
        close(ps,z['prob'][:,sl])
        state=np.cumprod(np.where(z['u']<ps,-1.,1.),axis=0)
        same(state,z['state'][:,sl])
        eps=z['eps'].astype(float)
        seen=probe(step,step*state+eps[:,:,0])
        same(seen,z['seen'][:,sl])
        previous=prefix(np.maximum.accumulate(use*(ix+1)[:,:,None],axis=0))
        h=np.concatenate([np.ones_like(seen[:1]),seen])
        stale=np.take_along_axis(h,previous,axis=0)
        same(stale,d['last'][:,sl])
        bad=use&(stale!=seen)
        same(bad,d['err'][:,sl])
        cmd=step*stale
        first=cmd*state
        plus=first+eps[:,:,1]
        minus=-first+eps[:,:,2]
        confirmed=probe(cmd,(plus-minus)/2)
        same(confirmed,seen)
        correct=confirmed*step
        for actual in (cmd,correct):
            same(probe(actual,actual*state+eps[:,:,0]),seen)
        close(phase(first,rot)+phase(-first,rot),np.zeros_like(first))
        true=score(phase(correct*state,rot),goal)
        cost=score(phase(first,rot),goal)
        close(true,a['base'])
        no=np.stack([cost+true*(n-1),cost*n],2)
        yes=(n*true+.1)[:,:,None]
        close(no-(n*true)[:,:,None],a['loss'][:,sl])
        rep=np.stack([np.ones_like(n),n],2)
        def need(q):return (((4*np.abs(step*target))*np.minimum(.5,q)).sum(2)[:,:,None]*rep>.10)
        E=prefix(bad.cumsum(0))
        N=prefix(use.cumsum(0))
        same(N,d['used_before'][:,sl])
        same(need(E/np.maximum(N,1)),ask('freq')[:,sl])
        same(need((E+.5)/(N+1)),ask('smooth')[:,sl])
        same(need(E/np.maximum(1,previous)*((ix+1)[:,:,None]-previous)),ask('local')[:,sl])
        same(need(d['mixq'][:,sl]),ask('mix')[:,sl])
        prior=np.ones((S,2)); odds=np.empty_like(step)
        for t in range(T):
            prior*=1-2*ps[t]
            odds[t]=(1-prior)/2
            prior[use[t]]=1
        same(need(odds),ask('rate')[:,sl])
        # Independently evaluate signed command effects when only one axis is wrong.
        q=d['mixq'][:,sl]
        reason=need(q*(~bad))&~need(q*bad)&(use.all(2)&(bad.sum(2)==1))[:,:,None]
        same(reason,((a['wrong_reason'][:,sl]>>pol.index('mix'))&1).astype(bool))
        # Compare actual XY charge for every forward execution and matching stored means.
        if folder=='original':
            stats=np.load('summary/score.npz')
            raw=stats['x'][:,stats['periods'].tolist().index('primary'),k,:,:,0]
            policies=pol
        else:
            stats=np.load('confirmation_run/data.npz')
            raw=stats['cost'][:,0,k]
            policies=stats['methods'].tolist()[:-1]
            keys=stats['flag_keys'].tolist()
            compressed=stats['flags']
        jobs=ts+np.arange(128)[:,None]
        ids=np.arange(S)
        for j,name in enumerate(policies):
            if folder=='original':
                take=ask(name)[:,sl]
            else:
                take=np.unpackbits(compressed[keys.index(name),:,sl],axis=0).astype(bool)
                if name in pol:same(take,ask(name)[:,sl])
            actual=np.where(take,yes,no)
            if folder!='original':actual-=(n*true)[:,:,None]
            close(actual[jobs,ids].mean(0),raw[j])
        # Independently rebuild individual candidate segments. Compute prefix again.
        for scene in [13,194]:
            iq=[]
            for axis in range(2):
                events=bad[use[:,scene,axis],scene,axis]
                age=N[:,scene,axis]
                limit=int(age[ts[scene]])
                table=oldmix(events,limit)
                cut=int(age[273])
                close(oldmix(events[:cut],limit),table[:cut+1])
                r=table[age]
                close(r[:,0],q[:,scene,axis])
                close(r[:,3],d['old'][:,sl][:,scene,axis])
                close(r[:,4],d['span'][:,sl][:,scene,axis])
                iq.append(r)
            for j,name in enumerate(['mix','full','blind']):
                f=np.stack([v[:,j] for v in iq],1)
                check((np.sum(4*np.abs(step[:,scene]*target[:,scene])*np.minimum(.5,f),axis=1)[:,None]*rep[:,scene])>.1,ask(name)[:,sl][:,scene])
    print(folder,'scored',len(policies),'policies, all scenes. 24 independent axis recursions plus prefixes.',flush=True)
worst=0.
t=time.process_time()
for folder in ['original','second']:audit(folder)
print('max error',worst,'CPU',time.process_time()-t)
(path/'verified.txt').write_text('Both batches passed. Max difference %.15g\n'%worst)
