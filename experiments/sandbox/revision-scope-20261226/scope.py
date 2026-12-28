"""Scope of revisions after a surprising action. Development test only."""
import csv,sys,time,resource,hashlib,json
from pathlib import Path
import numpy as np
from numpy.random import default_rng,SeedSequence
old=Path('../body-scope-20261226')
S=256
G=8
D=S*2*8
FEE=.05
W=('stable','one_flip','both_flip','one_lost','detach','hidden_flip','world_axis','rotate60','half')
MAIN=W[:5]
mpairs=(('one_flip','both_flip'),('one_lost','detach'),('stable','hidden_flip'))
def rows(f):
    with open(f) as s:return list(csv.DictReader(s))
def save(f,r):
    with open(f,'x',newline='') as s:
        z=csv.DictWriter(s,fieldnames=list(r[0]));z.writeheader();z.writerows(r)
def cm(x):
    return x[...,0]+1j*x[...,1]
def unit_cost(a):
    return FEE*abs(a)**2
def read():
    manifest=old/'SHA256SUMS'
    assert hashlib.sha256(manifest.read_bytes()).hexdigest()=='428102a98e1bac8d97c906e1a20dceb0c26ad31ffdcb6422e62d883cded22b86'
    for line in manifest.read_text().splitlines():
        sha,fn=line.split(None,1)
        assert hashlib.sha256((old/fn).read_bytes()).hexdigest()==sha
    p=old/'original'
    codes=rows(p/'labels.csv')
    ix=[int(x['index']) for x in codes if (x['policy'],x['n'],x['sigma'],x['swap'],x['model'])==('cover','4','0.04','0','joint') and float(x['w'])!=.5]
    assert len(ix)==2 and [float(codes[i]['w']) for i in ix]==[0,1]
    with np.load(p/'inputs.npz') as d:
        ac=cm(d['A']);goal=cm(d['G'])
    with np.load(p/'trials.npz') as d:
        P=d['prediction'][ix,:,1].transpose(1,0,2,3)
        T=d['truth'][ix,:,1].transpose(1,0,2,3)
        ai=d['choice'][ix,:,1].transpose(1,0,2)
    with np.load(old/'second.npz') as d:
        eps=np.broadcast_to(cm(d['noise'])[:,None,:],ai.shape).copy()
    ua=ac[ai];assert np.all(abs(ua)>.99999)
    def effect(a,M):
        return (a.real*cm(M[...,0,:])[...,None]+a.imag*cm(M[...,1,:])[...,None]).ravel()
    with np.load(old/'second.npz') as d:
        for i,k in enumerate(ix):
            assert np.allclose(effect(ua,T).reshape(ai.shape)[:,i]+eps[:,i],cm(d[str(k)+'_response']),atol=1e-12,rtol=0)
    return dict(ac=ac,goal=goal,ai=ai.ravel(),P=P,T=T,ix=ix,eps=eps.ravel(),u=ua.ravel(),
                pu=effect(ua,P),pv=effect(1j*ua,P),tu=effect(ua,T),tv=effect(1j*ua,T))
def plant(name,z,theta):
    t,b=z['tu'],z['tv']
    if name=='world_axis':
        # Reflect inputs about a plane fixed in world coordinates, unrelated to u.
        delta=theta-np.angle(z['u'])
        return (-np.cos(2*delta)*t-np.sin(2*delta)*b,-np.sin(2*delta)*t+np.cos(2*delta)*b)
    if name=='rotate60':return t*np.exp(1j*np.pi/3),b*np.exp(1j*np.pi/3)
    a,c={'stable':(1,1),'one_flip':(-1,1),'both_flip':(-1,-1),'one_lost':(0,1),'detach':(0,0),
         'hidden_flip':(1,-1),'half':(.5,.5)}[name]
    return a*t,c*b
def score(t,b,ctx):
    x,q,g,charge=ctx
    dest=t[:,None]*x+b[:,None]*q
    return abs(dest[:,None,:]-g[None,:,None])**2+charge[None,None,:]
def choose(loss):return np.argmin(loss,axis=-1).astype(np.int8)
def readcost(loss,cmd):return np.take_along_axis(loss,cmd[...,None],axis=-1)[...,0]
def panel(v):
    return np.broadcast_to(v[:,None],(D,G))
def block(v):
    return np.broadcast_to(v,(D,G)).reshape(S,-1).mean(axis=1)
def all_predictions(pu,pv,y,ctx):
    # Controller inputs contain no mechanism label, test outcome, prior truth or oracle cost.
    assert min(abs(pu))>1e-10
    B=pv*(y/pu)
    cL=score(y,pv,ctx); cB=score(y,B,ctx); pooled=(cL+cB)*.5
    m=choose(pooled)
    value=pooled.min(axis=2)-.5*(cL.min(axis=2)+cB.min(axis=2))
    assert value.min()>-1e-12
    local,global_=choose(cL),choose(cB)
    conflict=local!=global_
    assert np.all(value[~conflict]<1e-12)
    # Limit the action to either sign of u or idle; v not trusted.
    restricted=choose(np.where(abs(ctx[1][:,None,:])<1e-9,cL,np.inf))
    return dict(local=local,glob=global_,mix=m,restricted=restricted,B=B,V=value,
                conflict=conflict,old=choose(score(pu,pv,ctx)))
def after(y,obs,pv,B,ctx):
    # Given paired observations, use measured v, or impose the nearest of the two continuations.
    win_global=abs(B-obs)<abs(pv-obs)
    fitted=np.where(win_global,B,pv)
    return choose(score(y,obs,ctx)),choose(score(y,fitted,ctx)),fitted,win_global
def main(out):
    out.mkdir()
    z=read()
    streams=SeedSequence([90716,52793,44081,2671]).spawn(5)
    rng=default_rng(streams[0])
    theta=np.repeat(rng.uniform(0,2*np.pi,S),16)
    noise=cm(.04*default_rng(streams[1]).standard_normal((D,2,2)))
    perm=default_rng(streams[2]).permutation(S)
    goalperm=np.argsort(default_rng(streams[3]).random((D,8)),axis=1)
    spoof=default_rng(streams[4]).permutation(D)
    u=z['u'];obs0=z['eps'];pu=z['pu'];pv=z['pv'];first_goal=np.tile(z['goal'],S*2)
    dirs=z['ac'][None,:]*np.conj(u[:,None])
    context=(dirs.real,dirs.imag,z['goal'],unit_cost(z['ac']))
    assert np.max(abs(abs(u)-1))<1e-12
    np.savez_compressed(out/'common.npz',**z,theta=theta,noise=noise,perm=perm,goalperm=goalperm,spoof=spoof)
    phase=(np.arange(G)[None,:]-np.arange(D)[:,None])%4
    cases=[];metrics=[];aggs=[];timing=[];shapes=[];paired_data={}
    cols=('paid','sum','first','work','hit','probe','idle','wrong','drift','regr','steps','better','worse','retain')
    def store_summary(name,fee,label,cards,r):
        cases.append(dict(i=len(cases),world=name,fee=fee,policy=label))
        per=np.stack([block(k) for k in cards],axis=1)
        assert np.all(np.isfinite(per))
        metrics.append(per)
        aggs.append(dict(**cases[-1],**dict(zip(cols,per.mean(axis=0)))))
        if fee==.10:
            for phase_name,keep in [('axial',phase==0),('diagonal',phase%2==1),('orthogonal',phase==2)]:
                timing.append(dict(world=name,policy=label,need=phase_name,**{k:np.broadcast_to(v,(D,G))[keep].mean() for k,v in zip(cols,cards)}))
    for world in W:
        t,b=plant(world,z,theta)
        y=t+obs0
        pre=all_predictions(pu,pv,y,context)
        # Freeze all probe decisions before either probe reading.
        thresholds=(.1,.2,.5)
        decisions={fee:(pre['V']>fee) for fee in thresholds}
        # These two potential observations are used only by the execution branches paying for them.
        plus=b+noise[:,0];minus=-b+noise[:,1]
        measured=.5*(plus-minus)
        follow,snap,fit,win=after(y,measured,pv,pre['B'],context)
        confused=choose(score(y,measured[spoof],context))
        cost=score(t,b,context)
        first=abs(t-first_goal)**2+unit_cost(u)
        base=readcost(cost,pre['mix']);best=cost.min(axis=2)
        bestwork=readcost(cost,follow)
        saved=dict(t=t,b=b,y=y,plus=plus,minus=minus,first=first,
                    V=pre['V'],B=pre['B'],snap_global=win,goal_cost=cost.min(axis=-1))
        saved['main_mask']=decisions[.1]
        paired_data[world]=dict(y=y,pre=pre,probe=decisions[.1],true=t)
        for fee in thresholds:
            mask=decisions[fee]
            empty=np.zeros((D,G),bool);always=~empty
            mix=pre['mix'];mv=(pv+pre['B'])*.5
            def add(label,probe=empty,initial=mix,final=follow,prior=mv,posterior=measured):
                cmd=np.where(probe,final,initial)
                estimate=np.where(probe,panel(posterior),panel(prior))
                paid_work=readcost(cost,cmd)
                total=paid_work+fee*probe
                v_err=abs(estimate-panel(b))**2
                # v changes > old v error is an evaluator-only harm diagnostic.
                harm=v_err>abs(panel(pv-b))**2+1e-12
                unchanged=abs(estimate-panel(pv))<1e-10
                cards=[total,total+first[:,None],first[:,None],paid_work,paid_work-best<1e-10,
                       probe,cmd==8,harm,v_err,paid_work-best,2*probe+(cmd!=8).astype(int),
                       base-total>1e-10,base-total< -1e-10,unchanged]
                store_summary(world,fee,label,cards,None)
                if fee==.1:
                    saved['cmd_'+label]=cmd.astype('u1');saved['ask_'+label]=probe
            add('old',initial=pre['old'],prior=pv)
            add('local',initial=pre['local'],prior=pv)
            add('global',initial=pre['glob'],prior=pre['B'])
            add('stop',initial=np.full((D,G),8),prior=np.zeros(D))
            add('only_u',initial=pre['restricted'],prior=np.zeros(D))
            add('mix')
            add('always',always)
            add('different',pre['conflict'])
            add('value',mask)
            add('value_snap',mask,final=snap,posterior=fit)
            add('shuffle',mask.reshape(S,2,8,8)[perm].reshape(D,G))
            add('goal_shuffle',np.take_along_axis(mask,goalperm,axis=-1))
            add('spoof',mask,final=confused,posterior=measured[spoof])
        np.savez_compressed(out/(world+'.npz'),**saved)
        print(world,'mean first',round(first.mean(),6),'probe rate',round(decisions[.1].mean(),6),flush=True)
    for w1,w2 in mpairs:
        a,b=paired_data[w1],paired_data[w2]
        assert np.array_equal(a['y'],b['y']) and np.array_equal(a['probe'],b['probe'])
        for k in a['pre']:assert np.array_equal(a['pre'][k],b['pre'][k])
    save(out/'index.csv',cases);save(out/'means.csv',aggs);save(out/'direction.csv',timing)
    np.savez_compressed(out/'by_scene.npz',metrics=np.stack(metrics),cols=cols)
    print('PASS paired inputs & pre-observation choices')
    print('cpu',time.process_time(),'rss_kib',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if __name__=='__main__':main(Path(sys.argv[1]))
