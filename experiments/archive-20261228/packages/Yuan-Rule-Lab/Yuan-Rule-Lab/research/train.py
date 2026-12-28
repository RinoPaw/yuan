"""Two lookup programs with a learned branch vs. a two hidden layer MLP.
Usage: python research/train.py. Features are defined after material choice.
The observed result is used only in fitting/scoring. No simulator import."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[k]='1'
from pathlib import Path
import csv,json,itertools,hashlib
import numpy as np
root=Path(__file__).resolve().parent
raw=list(csv.DictReader((root/'events.csv').open()))
mask=lambda tag: np.array([r['split']==tag for r in raw])
tr,va,te=map(mask,['train','validation','test'])
hard=np.array([r['unseen']=='1' for r in raw])
unpack=lambda a:(a[:,None]>>(np.arange(8)*3))%8
values=np.array([[int(r[k]) for k in ['maker','partner','material','target']] for r in raw],dtype=int)
a,b,g,y=values.T
A,B,Y=map(unpack,[a,b,y])
M=np.stack([g//4,g%4],1)
src=np.concatenate([A,B],1)
programs=[''.join(p) for n in range(4) for p in itertools.product('AB',repeat=n)]
# Unary and binary matches. Source roles and positions are unrestricted.
def preds(X):
    ans=[]
    for p in programs:
        index=np.tile(np.arange(8),(len(X),1))
        for c in p:
            idx=index+(8 if c=='B' else 0)
            index=np.take_along_axis(X,idx,1)
        ans.append(index)
    return np.stack(ans,1)
def tests(X,M):
    return np.column_stack([np.ones(len(X),bool),X%4==M[:,0,None]]),np.column_stack([np.ones(len(X),bool),X%4==M[:,1,None]])
def symbolic(x,m,y):
    ok=(preds(x)==y[:,None,:]).all(axis=2)
    l,r=tests(x,m)
    ix=[(i,j) for i in range(17) for j in range(17)]
    ix.sort(key=lambda q:sum(int(k!=0) for k in q))
    T=np.stack([l[:,i]&r[:,j] for i,j in ix]).astype('f')
    yes=T@ok.astype('f')
    no=ok.sum(0)-yes
    k=int(np.argmax(yes.max(1)+no.max(1)))
    return dict(cond=list(ix[k]),hit=int(yes[k].argmax()),miss=int(no[k].argmax()),constant=int(ok.sum(0).argmax()))
def predict(model,x,m):
    l,r=tests(x,m)
    i,j=model['cond']
    p=preds(x)
    return p[np.arange(len(x)),np.where(l[:,i]&r[:,j],model['hit'],model['miss'])],p[:,model['constant']]
def neural():
    X=np.concatenate([np.eye(8)[src].reshape(len(src),-1),np.eye(4)[M].reshape(len(M),-1)],axis=1).astype('f')
    rng=np.random.default_rng(241224)
    params=[]
    for i,j in [(136,128),(128,128),(128,64)]:
        params.extend([(rng.standard_normal((i,j))*np.sqrt(2/i)).astype('f'),np.zeros(j,dtype='f')])
    m=[np.zeros_like(p) for p in params]
    v=[np.zeros_like(p) for p in params]
    def net(x,ps):
        w,u,h,k,t,c=ps
        b=np.maximum(x@w+u,0)
        d=np.maximum(b@h+k,0)
        return b,d,(d@t+c).reshape(-1,8,8)
    step=0;best=-1;curve=[]
    for epoch in range(1,41):
        ids=rng.permutation(np.flatnonzero(tr))
        for off in range(0,len(ids),128):
            batch=ids[off:off+128];x=X[batch]
            p,q,z=net(x,params)
            dz=np.exp(z-z.max(axis=2,keepdims=True));dz/=dz.sum(axis=2,keepdims=True)
            dz[np.arange(len(batch))[:,None],np.arange(8),Y[batch]]-=1
            dz=dz.reshape(-1,64)/(8*len(batch))
            dq=(dz@params[4].T)*(q>0)
            dp=(dq@params[2].T)*(p>0)
            step+=1
            for i,grad in enumerate([x.T@dp,dp.sum(0),p.T@dq,dq.sum(0),q.T@dz,dz.sum(0)]):
                m[i]=.9*m[i]+.1*grad
                v[i]=.999*v[i]+.001*grad*grad
                params[i]-=.002*m[i]/(1-.9**step)/(np.sqrt(v[i]/(1-.999**step))+1e-8)
        val=(net(X[va],params)[2].argmax(2)==Y[va]).all(1).mean()
        curve.append(float(val))
        if val>best:
            best=val;best_epoch=epoch;weights=[p.copy() for p in params]
    np.savez_compressed(root/'observer.npz',*weights)
    return net(X,weights)[2].argmax(2),best_epoch,curve
def gated():
    # Give a neural gate the same lookup primitive and material match features.
    # Use the observed table as the target; ties/other answers give no gradient.
    L,R=tests(src,M)
    x=np.concatenate([L[:,1:],R[:,1:]],axis=1).astype('f')
    candidates=preds(src)[:,[programs.index("AB"),programs.index("BA")]]
    good=(candidates==Y[:,None,:]).all(2)
    assert good.any(1).all()
    ids=np.flatnonzero(tr&(good.sum(1)==1))
    t=good[:,1:2].astype('f')
    rng=np.random.default_rng(241224)
    params=[(rng.standard_normal((32,16))*.2).astype('f'),np.zeros(16,'f'),(rng.standard_normal((16,1))*.2).astype('f'),np.zeros(1,'f')]
    ma=[np.zeros_like(p) for p in params];v=[np.zeros_like(p) for p in params]
    def net(X,w):
        h=np.maximum(X@w[0]+w[1],0)
        return h,1/(1+np.exp(-np.clip(h@w[2]+w[3],-60,60)))
    best=-1;step=0
    for epoch in range(1,41):
        order=rng.permutation(ids)
        for off in range(0,len(ids),128):
            sub=order[off:off+128]
            h,z=net(x[sub],params)
            d=(z-t[sub])/len(sub)
            dh=(d@params[2].T)*(h>0)
            step+=1
            for i,grad in enumerate([x[sub].T@dh,dh.sum(0),h.T@d,d.sum(0)]):
                ma[i]=.9*ma[i]+.1*grad
                v[i]=.999*v[i]+.001*grad*grad
                params[i]-=.002*ma[i]/(1-.9**step)/(np.sqrt(v[i]/(1-.999**step))+1e-8)
        pick=(net(x[va],params)[1].ravel()>.5).astype(int)
        score=good[va][np.arange(len(pick)),pick].mean()
        if score>best:
            best=score;best_epoch=epoch;weights=[p.copy() for p in params]
    np.savez_compressed(root/'gate.npz',*weights)
    pick=(net(x,weights)[1].ravel()>.5).astype(int)
    return candidates[np.arange(len(x)),pick],best_epoch,len(ids)

gate,gate_epoch,usable=gated()
model=symbolic(src[tr],M[tr],Y[tr])
net,epoch,curve=neural()
symbol,single=predict(model,src,M)
methods={'search':symbol,'gate':gate,'neural':net,'fixed':single,'copy':A}
def evaluate(p,sel):
    hits=p[sel]==Y[sel]
    return {'exact':int(hits.all(1).sum()),'digits':int(hits.sum())}
out=dict(gate_epoch=gate_epoch,gate_records=usable,models=model,programs=programs,epoch=epoch,curve=curve,sha256=hashlib.sha256((root/'events.csv').read_bytes()).hexdigest())
for label,sel in [('train',tr),('validation',va),('test',te),('unseen',hard)]:
    out[label]={'n':int(sel.sum()),'worlds':len(set(int(r['seed']) for r,k in zip(raw,sel) if k)),**{name:evaluate(p,sel) for name,p in methods.items()}}
    print(label,out[label])
print('selected epoch',epoch,model)
with (root/'predictions.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['seed','id','unseen','true',*methods])
    for j in np.flatnonzero(te):
        w.writerow([raw[j]['seed'],raw[j]['id'],int(hard[j]),y[j],*[int(p[j]@(8**np.arange(8))) for p in methods.values()]])
(root/'scores.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
# For the browser, compress identical training examples without losing counts.
compact,counts=np.unique(values[tr],axis=0,return_counts=True)
out['rows']=np.column_stack([compact,counts]).tolist()
out['questions']=[[int(raw[j]['seed']),int(raw[j]['id']),*values[j].tolist(),int(net[j]@(8**np.arange(8))),int(gate[j]@(8**np.arange(8)))] for j in np.flatnonzero(hard)]
(root.parent/'data'/'observer.json').write_text(json.dumps(out,separators=(',',':')))
print('training patterns',len(compact))
