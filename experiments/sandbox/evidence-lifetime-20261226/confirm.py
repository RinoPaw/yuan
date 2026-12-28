"""Alternative decompositions, no re-fitting. Compare against matched-count expectations."""
import csv, sys, time,resource
from pathlib import Path
import numpy as np
from confirm_engine import pack,learner,S,W,T,win
p=Path(sys.argv[1]);p.mkdir()
z=np.load('second/world.npz')
a=np.load('second/decisions.npz')
d=np.load('second/diagnosis.npz')
pre,y,last,err=pack(z['seen'])
first=a['pol'].tolist()
names=a['world'].tolist()
n=z['n']
tau=z['tau']
ix=(z['order']-z['rot'])%8
charge=4*np.abs(z['ac'][ix]*z['go'][ix])
rep=np.stack((np.ones_like(n),n),2)
f=a['flags']
loss=a['loss']
assert np.allclose(loss,rep*(charge*err).sum(2,keepdims=True))
periods={'primary':(0,128),'whole':(-1,T),'early':(0,48),'late':(96,32),'return':(144,48)}
groups={'main':slice(4),'unchanged':slice(2),'shift':slice(2,4)}
groups.update({k:slice(i,i+1) for i,k in enumerate(names)})
def at(value):
    return value[pre,np.arange(W*2)].reshape(T,W,2)
def avg(t):
    return np.array([t.mean(0) if lo<0 else t[tau+lo+np.arange(size)[:,None],np.arange(W)].mean(0)
        for lo,size in periods.values()])
def orig(k):
    return ((f>>first.index(k))&1).astype(bool)
flags={}
cost={}; probes={}
def measure(k,mask):
    if k in first: assert np.array_equal(mask,orig(k)),k
    flags[k]=np.packbits(mask,axis=0)
    cost[k]=avg(np.where(mask,.1,loss))
    probes[k]=avg(mask)
def q(k,r):
    measure(k,rep*(charge*np.minimum(.5,at(r))).sum(2,keepdims=True)>.1)
def fresh(r):
    return (r*count+.5)/(count+1)
def four(tag,raw,smooth):
    q(tag,raw)
    q(tag+'_smooth',smooth)
    q(tag+'_fresh',fresh(raw))
    q(tag+'_both',fresh(smooth))
start=time.process_time()
L,D=y.shape
count=np.arange(L)[:,None]
C=y.cumsum(0,dtype=np.int32)
blind=np.zeros((L,D))
blind[0]=.5
for i in range(1,L):
    r=np.arange(i,0,-1)[:,None]
    blind[i]=((C[i]-C[:i]+.5)/(r+1)).mean(0)
tab=learner(y)
four('freq',tab['freq'],tab['smooth'])
assert np.array_equal(orig('smooth'),np.unpackbits(flags['freq_smooth'],axis=0).astype(bool))
# Uniform over suffixes, independent of likelihood scores.
simple=np.empty_like(blind)
simple[0]=0
for i in range(1,L):
    simple[i]=((C[i]-C[:i])/np.arange(i,0,-1)[:,None]).mean(0)
four('blind',simple,blind)
for k in win:
    for mode in ['win','exp']:
        key=mode+str(k); raw=tab[key]
        mass=np.minimum(count,k) if mode=='win' else (1.-(2.**(-1./k))**count)/(1.-2.**(-1./k))
        q(key,raw)
        q(key+'_both',fresh((raw*mass+.5)/(mass+1)))
for k in ['always','never','local']:
    measure(k,orig(k))
refs=list(cost)
measure('rate',orig('rate'))
measure('mix',orig('mix'))
measure('full',orig('full'))
# Reconstruct smoothed mixture without next-observation hazard, by replaying
# suffix counts. No phase or rate labels visible.
w=np.zeros((L,D),float)
sm=np.zeros((L,D),float); sm[0]=.5
for i in range(1,L):
    r=np.arange(i,0,-1)[:,None]
    old=C[i-1]-C[:i]
    pred=(old+.5)/r
    w[:i-1]*=i-1
    w[i-1]=1.
    w[:i]*=np.where(y[i],pred,1-pred)
    w[:i]/=w[:i].sum(0)
    sm[i]=(w[:i]*((old+y[i]+.5)/(r+1))).sum(0)
q('mix_smooth',sm)
q('full',fresh(sm))
mixq=d['mixq']
idx=pre.reshape(T,W,2)
measure('mix_fresh',rep*(charge*np.minimum(.5,(mixq*idx+.5)/(idx+1))).sum(2,keepdims=True)>.1)
probes['perm_mean']=probes['full']
cost['perm_mean']=.1*probes['full']+(1-probes['full'])*avg(loss)
pol=list(cost)
x=np.array(list(cost.values())).reshape(len(pol),len(periods),6,S,2)
u=np.array(list(probes.values())).reshape(x.shape)
np.savez(p/'data.npz',names=names,methods=pol,ref=refs,cost=x,probes=u,flags=np.array(list(flags.values())),
         flag_keys=list(flags),periods=np.array(list(periods)))
rng=np.random.default_rng(5122626122620)
boot=np.column_stack([rng.multinomial(128,np.ones(128)/128,4000) for _ in range(2)])/256
with (p/'paired.csv').open('x',newline='') as out:
    w=csv.writer(out)
    w.writerow('group period ref selected extra probes full_extra full_probes saved_by_full lo hi'.split())
    for g,sl in groups.items():
        for i,b in enumerate(periods):
            v=x[:,i,sl].mean((1,3))
            mu=v.mean(1)
            prob=u[:,i,sl].mean((1,2,3))
            bs=boot@v.T
            cur=pol.index('full')
            for j,k in enumerate(pol+['best']):
                ref=(np.argmin(mu[:len(refs)]) if k=='best' else j)
                samples=(bs[:,:len(refs)].min(1) if k=='best' else bs[:,ref])-bs[:,cur]
                lo,hi=np.quantile(samples,[.025,.975])
                vals=[mu[ref],prob[ref],mu[cur],prob[cur],mu[ref]-mu[cur],lo,hi]
                w.writerow([g,b,k,pol[ref],*vals])
                if ((g,b) in [('main','primary'),('unchanged','primary'),('back','return'),('main','whole'),('shift','early')] and
                    (k in ['freq','best'] or (g=='main' and b=='primary' and k in ['mix','perm_mean','blind_both','freq_both','mix_smooth','mix_fresh','always']))):
                    print(g,b,k,pol[ref],np.round(vals,6).tolist())
print('policies',len(flags),'CPU',time.process_time()-start,'peak KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
