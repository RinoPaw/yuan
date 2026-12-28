"""Recompute with independent expressions. No import of the runner."""
import csv, numpy as np
from pathlib import Path
p=Path('original')
d=dict(np.load(p/'inputs.npz'))
a=dict(np.load(p/'trials.npz'))
labels=list(csv.DictReader(open(p/'labels.csv')))
idx={(x['policy'],int(x['n']),float(x['sigma']),float(x['w']),int(x['swap']),x['model']):int(x['index']) for x in labels}
assert len(idx)==400
act=d['A']; goals=d['G']
M=d['M']
def moves(T):
    return np.einsum('ji,...ik->...jk',act,T)
def cost(y):
    return (1+(y*y).sum(axis=-1)[...,None,:]-2*np.einsum('gi,...ai->...ga',goals,y)
            +np.r_[np.full(8,.05),0])
def check_scores():
    worst=0
    for i in range(len(labels)):
        t=moves(a['truth'][i]);v=moves(a['prediction'][i])
        c=cost(t); implied=cost(v)
        j=a['choice'][i]
        cp=np.take_along_axis(implied,j[...,None],axis=-1)[...,0]
        assert (cp-implied.min(axis=-1)).max()<1e-10
        paid=np.take_along_axis(c,j[...,None],axis=-1)[...,0]
        regret=paid-c.min(axis=-1)
        vals=np.stack([(np.linalg.norm(v[...,:8,:]-t[...,:8,:],axis=-1)**2).mean(-1),
                       regret.mean(-1),(regret<1e-10).mean(-1),(j==8).mean(-1),
                       (paid-.05*(j!=8)).mean(-1),paid.mean(-1)],axis=-1)
        worst=max(worst,abs(vals-a['metrics'][i]).max())
    print('scoring rows',a['choice'].size,'max abs err',worst)
    assert worst<1e-9
check_scores()
for k,i in idx.items():
    policy,n,s,w,sw,model=k
    if sw:
        base=idx[policy,n,s,w,0,model]
        assert np.array_equal(a['prediction'][base],a['prediction'][i])
        assert np.array_equal(a['choice'][base],a['choice'][i])
        assert np.allclose(a['truth'][i,:,1],-a['truth'][base,:,1])
    if policy=='repeat' and w==1.:
        assert np.array_equal(a['prediction'][i],a['prediction'][idx[policy,n,s,0.,sw,model]])
print('indistinguishable pairs PASS')
# Independently reconstruct inputs and solve by least squares rather than calling pinv.
mx=0.;checked=0
for b in range(256):
    P=d['P'][b];pref=d['prefix'][b];C=d['C'][b]
    rot=d['Z'][b]
    old=d['old'][b]
    used=np.flatnonzero((pref**2).sum(0))
    vacant=np.setdiff1d(np.arange(4),used)
    U=np.r_[pref,np.eye(4)[np.r_[vacant,vacant]]]
    clean=U@old
    for n in (2,4):
        obs=clean[:4+n]+.04*d['sx'][b,:4+n]
        for w in (0.,1.):
            y=clean[:4+n,0:2] if w else clean[:4+n,2:4]
            Y=y@C+.04*d['sy'][b,:4+n]
            B=np.linalg.lstsq(obs,Y,rcond=None)[0]
            k=idx['cover',n,.04,w,0,'joint']
            for j,(r1,r2) in enumerate(((1,1),(1,-1),(1,0),(0,1),(0,0))):
                F=np.c_[r1*M@rot,r2*M@rot]+.04*d['sf'][b]
                E=.5*(F[:2]-F[2:])@B
                mx=max(mx,abs(E-a['prediction'][k,b,j]).max())
                checked+=1
                assert np.allclose(a['truth'][k,b,j],(r1 if w else r2)*rot@C)
print('fitted matrices',checked,'max abs err',mx)
assert mx<1e-10
for model in ('joint','single'):
    for n in (2,4):
        x={m:np.stack([a['metrics'][idx[m,n,.04,w,0,model],:,1,2] for w in (0.,1.)]).mean(axis=0) for m in ('cover','cycle','uniform')}
        dif=x['cover']-x['cycle']
        print(model,n,'mean optimal',[(k,v.mean()) for k,v in x.items()], 'case wins ties losses',sum(dif>0),sum(dif==0),sum(dif<0))
# Fixed choices, evaluate expected benefit of a move vs idle on the null-effect task.
for model in ('joint','single'):
    for s in (0.,.04):
        k=idx['cover',4,s,0.,0,model]
        y=moves(a['prediction'][k,:,4])
        predicted_gain=1-cost(y).min(-1)
        print('drop',model,s,'idle',a['metrics'][k,:,4,3].mean(),'max gain median, p95',np.quantile(predicted_gain,[.5,.95]))
