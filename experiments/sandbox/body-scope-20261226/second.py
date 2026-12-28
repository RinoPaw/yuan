"""Second increment after one real push. Post-hoc diagnosis only."""
import numpy as np,csv
from pathlib import Path
p=Path('original')
data=dict(np.load(p/'inputs.npz'))
a=dict(np.load(p/'trials.npz'))
A,G=data['A'],data['G']
labels=list(csv.DictReader(open(p/'labels.csv')))
def costs(V):
    y=A@V
    return np.square(y[...,None,:,:]-G[:,None,:]).sum(-1)+.05*np.square(A).sum(-1)
def observed_update(P,U,obs):
    pred=(U[...,None,:]@P)[...,0,:]
    outer=U[..., :,None]
    sign=np.where((obs*pred).sum(-1)<0,-1.,1.)[...,None,None]
    return {'ignore':P,'direction':P+outer*(obs-pred)[...,None,:],
            'binary_prior':P*sign,'restart_on_reverse':np.where(sign<0,outer*obs[...,None,:],P)}
rng=np.random.default_rng([30219,78119,26621,982136])
noise=.04*rng.standard_normal((256,8,2))
save={'noise':noise}
results=[]
for x in labels:
    if not (x['policy']=='cover' and x['n']=='4' and x['sigma']=='0.04' and x['w']!='0.5' and x['model']=='joint'):continue
    i=int(x['index']);orig=a['prediction'][i,:,1]
    ix=a['choice'][i,:,1]
    assert np.all(ix!=8)
    dirs=A[ix]
    truth=a['truth'][i,:,1]
    oldcost=costs(truth)
    first=np.take_along_axis(oldcost,ix[...,None],axis=-1)[...,0]
    assert np.allclose(first.mean(-1),a['metrics'][i,:,1,5])
    # Only the chosen response is returned.
    response=(dirs@truth)+noise
    prior=np.broadcast_to(orig[:,None],(256,8,2,2))
    proposals=observed_update(prior,dirs,response)
    save[str(i)+'_response']=response
    for tag,model in proposals.items():
        second=costs(model).argmin(-1)
        realc=np.broadcast_to(oldcost[:,None],(256,8,8,9))
        paid=np.take_along_axis(realc,second[...,None],axis=-1)[...,0]
        diff=paid-realc.min(-1)
        assert np.min(diff)>-1e-9
        if tag=='ignore':
            assert np.all(second==ix[:,None])
            assert abs(first.mean()-paid.mean())<1e-12
        # Split by relation of the two intended displacement directions.
        ii,jj=np.indices((8,8))
        save[str(i)+'_'+tag]=second.astype('u1')
        row=[(diff<1e-10).mean(),first.mean(),paid.mean(),paid.mean()+first.mean(),diff.mean(),
             (diff[:,(ii-jj)%4==0]<1e-10).mean(),(diff[:,(ii-jj)%4==2]<1e-10).mean()]
        results.append((x['swap'],tag,row))
np.savez_compressed('second.npz',**save)
with open('second.csv','x',newline='') as f:
    w=csv.writer(f)
    w.writerow(['swap','update','hit2','first_cost','second_cost','sum','regret2','parallel_hit','cross_hit'])
    for s,t in sorted(set((s,t) for s,t,r in results)):
        z=np.mean([r for a,b,r in results if a==s and b==t],axis=0)
        print(s,t,*np.round(z,6))
        w.writerow([s,t,*z])
