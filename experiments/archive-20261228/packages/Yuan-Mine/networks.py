"""Pretrained tanh controls for the archived 03-crystals experiment. Python + numpy."""
import numpy as np, json, csv, sys, hashlib
from pathlib import Path
from multiprocessing import Pool
import yuan as y
import run_compare as arc
from functools import lru_cache
# Batches hold independent games. Every game has its own trained parameters.
@lru_cache(None)
def tape(start,n):
    xs=[];dd=[];tt=[];ee=[];fp=[]
    for i in range(start,start+n):
        r=np.random.default_rng(i)
        for k in range(480):
            x=r.uniform(-1,1,(4,2)); d=r.uniform(.2,1.4,4); noise=r.normal(0,.035,4)
            dice=r.random(2); coin=r.random(); rand=r.integers(4)
            xs.append(x);dd.append(d);tt.append(y.world('ABAC'[k//120],x,noise));ee.append(dice);fp.append(rand if coin<.22 else -1)
    def pack(v):
        a=np.array(v);return np.ascontiguousarray(a.reshape(n,480,*a.shape[1:]).swapaxes(0,1))
    return tuple(map(pack,[xs,dd,tt,ee,fp]))
def packnet(net):
    return np.r_[net.W1[0],net.W1[1],net.b1,net.W2.ravel(),net.b2]
def forward(p,x):
    a,b,c,d=np.split(p[:,None,:-1],4,axis=2)
    h=np.tanh(x[:,:,:1]*a+x[:,:,1:]*b+c)
    return (h*d).sum(2)+p[:, -1:],h,d
def grads(p,x,t,wt,l2=0):
    s,h,d=forward(p,x)
    err=(s-t)*wt; q=err[:,:,None]*d*(1-h**2)
    gr=np.concatenate([(q*x[:,:,:1]).sum(1),(q*x[:,:,1:]).sum(1),q.sum(1),(err[:,:,None]*h).sum(1),err.sum(1,keepdims=True)],axis=1)
    if l2:
        u=(p.shape[1]-1)//4
        gr[:,:2*u]+=l2*p[:,:2*u];gr[:,3*u:-1]+=l2*p[:,3*u:-1]
    return gr
def adam(p,g,m,v,t,lr):
    m=.9*m+.1*g; v=.999*v+.001*g*g
    return p-lr*(m/(1.-.9**t))/(np.sqrt(v/(1.-.999**t))+1e-8),m,v
def pretrain(width):
    seed=411000+width
    rng=np.random.default_rng(seed)
    p=np.stack([packnet(arc.NumPyMLP(width,seed+j+30)) for j in range(8)])
    m=np.zeros_like(p);v=m.copy()
    for k in range(4000):
        x=rng.uniform(-1,1,(8,128,2));target=np.clip(x[:,:,0]*x[:,:,1]+rng.normal(0,.035,(8,128)),-1,1)
        g=grads(p,x,target,1/128)
        p,m,v=adam(p,g,m,v,k+1,.01 if k<3200 else .002)
    test=rng.uniform(-1,1,(8,4096,2))
    print('pretrain',width,np.mean((forward(p,test)[0]-test[:,:,0]*test[:,:,1])**2,axis=1),flush=True)
    np.save('p'+str(width)+'.npy',p)
def play(start,n,p0,recipe):
    stream=tape(start,n)
    opt,lr,window,steps=recipe
    p=p0[np.arange(n)%len(p0)].copy()
    m=np.zeros_like(p);v=m.copy()
    attempts=np.zeros((n,2));succ=attempts.copy();sealed=np.array([False,False,True,True]);ix=np.arange(n)
    hist=np.zeros((n,window,2));quality=np.zeros((n,window));count=np.zeros(n,dtype=int)
    rewards=[];age=np.zeros((n,1))
    for X,d,T,dice,fp in zip(*stream):
        pred=forward(p,X)[0]
        ready=((attempts>=2)&(succ>=attempts*.75)).all(axis=1)
        scores=y.utilities(pred,d,sealed)
        choice=np.where(fp>=0,fp,np.where(ready[:,None]|~sealed,scores,-np.inf).argmax(1))
        s=sealed[choice]
        tried=np.column_stack([s,s&(dice[:,0]<.9)])
        attempts+=tried;succ+=tried&(dice<.9)
        ok=~s|(dice<.9).all(1); t=T[ix,choice]
        rewards.append(ok*(5+4*t+3*s)-d[ix,choice]-.65*s)
        if opt=='freeze':continue
        active=ix[ok]; j=count[active]%window
        hist[active,j]=X[active,choice[active]];quality[active,j]=t[active];count[active]+=1
        w=np.minimum(count[active],window)[:,None]
        wt=(np.arange(window)<w)/w
        for _ in range(steps):
            g=grads(p[active],hist[active],quality[active],wt,1e-4 if opt=='sgd' else 0)
            if opt=='sgd':p[active]-=lr*g
            else:
                age[active]+=1
                p[active],m[active],v[active]=adam(p[active],g,m[active],v[active],age[active],lr)
    return np.array(rewards).T
cfgs=[('sgd',lr,1,1) for lr in (.01,.03,.08,.15)]+[('adam',lr,w,s) for w in [12,36] for lr in [.005,.02,.05] for s in [1,4]]
def dev(args):
    h,recipe=args
    data=play(83230001,48,np.load(f'p{h}.npy'),recipe)
    return [h,*recipe,float(data.sum(1).mean())]
def save(a,seed,name):
    with open('network-'+name+'.csv','w') as f:
        w=csv.writer(f);w.writerow(['seed','method','net','A1','B','A2','C'])
        for i,r in enumerate(a):
            w.writerow([seed+i,name,r.sum(),*r.reshape(4,120).sum(1)])
    print(name,a.sum(1).mean(),a.reshape(-1,4,120).sum(2).mean(0),flush=True)
def evaluate(args):
    h,recipe=args
    a=play(83241001,192,np.load(f'p{h}.npy'),recipe)
    save(a,83241001,f"h{h}_{recipe[0]}{recipe[1]}w{recipe[2]}s{recipe[3]}")
def original():
    net=arc.NumPyMLP(32,20261224);cfg=arc.MLPConfig();net.pretrain_phase_a(cfg)
    for label,r in [('mlp_frozen',('freeze',0,1,0)),('mlp_online',('sgd',.03,1,1))]:
        A=play(83162001,192,packnet(net)[None],r)
        save(A,83162001,label)
        means=json.load(open('original.json'))['model_means'][label]
        assert abs(A.sum(1).mean()-means['net_total_mean'])<1e-7
        assert np.allclose(A.reshape(-1,4,120).sum(2).mean(0),means['phase_means'],atol=1e-7)
        for j in [0,8,17,123]:
            obs=arc.replay_seed(83162001+j,label,net,cfg)
            assert abs(A[j].sum()-obs['net_total'])<1e-7
if __name__=='__main__':
    with Pool(5) as pp:
        pp.map(pretrain,[4,7])
        grid=pp.map(dev,[(h,r) for h in [4,7] for r in cfgs])
        with open('dev.csv','w') as f:
            w=csv.writer(f);w.writerow(['h','optimizer','lr','buffer','steps','net']);w.writerows(grid)
        todo=[];best={}
        for h in [4,7]:
            win=max([r for r in grid if r[0]==h],key=lambda r:r[-1])
            print('best on dev',win,flush=True)
            best[h]=win[1:-1]
            for r in [('freeze',0,1,0),('sgd',.03,1,1),tuple(best[h])]:
                if (h,r) not in todo:todo.append((h,r))
        Path('selected.json').write_text(json.dumps(best))
        pp.map(evaluate,todo)
    original()
