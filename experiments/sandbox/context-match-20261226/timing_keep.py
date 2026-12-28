"""Post hoc matched timing control. External evaluator reveals actual cut retrospectively.
Only pre-change matches blocked; retain all post-change samples on delayed alarm."""
from inputs import *
from readout import *
from summary import paired
import sys
out=Path(sys.argv[1]);out.mkdir(mode=0o700)
L=mine();N=len(L);I=np.arange(N)
X,D,U,E,RP,Y=(np.stack([r[j] for r in L]) for j in range(2,8))
data=np.load(BASE/'results/mine.npz');P=data['learn_p'];pick0=data['learn_pick']
obs=data['learn_seen'];original=data['learn_net']
f=np.take_along_axis(P,pick0[:,:,None],axis=2)[:,:,0]
assert np.ptp(P[:,240,:].reshape(48,3,4),axis=1).max()==0
assert np.ptp(pick0[:,240].reshape(48,3),axis=1).max()==0
assert np.ptp(X.reshape(48,3,360,4,2),axis=1).max()==0
se=(f-obs)**2
def delayed(k):
 # Readout for base and gain statistics. A read pointer alone blocks stale nearest feedback.
 b=Readout('learn',N,2)
 fresh=np.zeros(N,int);g=np.zeros((N,2));attempted=g.copy()
 net=[];acts=[]
 for t in range(360):
  q=X[:,t]
  est,_=b.predict(q)
  if t>=240+k:
   # Keep retrieval from the true change onwards, granted by evaluator. Fit still uses full buffer.
   _,base,_=b.pending
   valid=np.arange(CAP)[None,:]<fresh[:,None]
   d=np.where(valid[:,None,:,None],(q[:,:,None,:]-b.x[:,None,:,:])**2,np.inf)
   index=np.concatenate((d.sum(-1).argmin(2)[:,:,None],d.argmin(2)),axis=2)
   z=np.where((fresh>0)[:,None,None],b.y[I[:,None,None],index]-base[:,:,None],0)
   est=np.clip(base+(z@solve(b.z,b.r))[:,:,0],-1,1)
   b.pending=(q,base,z)
  sc=5+4*est
  sc[:,2:]=(sc[:,2:]+3)*(.9**2)-.65
  sc-=D[:,t]
  legal=((attempted>=2)&(g>=.75*attempted)).all(1)
  sc[~legal,2:]=-np.inf
  a=np.where(E[:,t],RP[:,t],sc.argmax(1))
  seal=a>=2
  active=np.column_stack([seal,seal&(U[:,t,0]<.90)])
  attempted+=active;g+=active&(U[:,t]<.90)
  ok=~seal|(U[:,t]<.90).all(1)
  y=np.where(ok,Y[I,t,a],np.nan)
  b.observe(a,y)
  if t>=240:fresh+=ok
  gain=(5+4*np.nan_to_num(y)+3*seal)*ok-D[I,t,a]-.65*seal
  net.append(gain);acts.append(a)
 sel=np.stack(acts,1);reward=np.stack(net,1)
 assert np.array_equal(sel[:,:240+k],pick0[:,:240+k])
 if k==0:
  with np.load(BASE/'factorial/trajectories.npz') as old:assert np.array_equal(sel[:,240:],old['010_q'])
 return sel[:,240:],reward[:,240:]
def meanerr(k):
 s=se[:,240:240+k];n=np.isfinite(s).sum(1)
 return (np.nansum(s,axis=1)/np.maximum(1,n)).reshape(48,3)
def export(name,rows):
 with (out/name).open('x',newline='') as file:
  w=csv.DictWriter(file,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
rows=[];detail=[];traces={}
for k in (0,1,12,24,48):
 a,reward=delayed(k);traces['pick'+str(k)]=a;traces['net'+str(k)]=reward
 gap=(reward-original[:,240:]).sum(1).reshape(48,3)
 mse=meanerr(k)
 hit=(mse[:,1:]>mse[:,0,None]).astype(float)+.5*(mse[:,1:]==mse[:,0,None])
 for i in range(48):
  for j,c in enumerate(CASES):
   detail.append(dict(delay=k,root=61243001+i,kind=c,error=mse[i,j],gain=gap[i,j]))
 for kind,idx in [('all',[0,1,2]),('shift',[1,2]),('noise',[0]),('patch',[1]),('flip',[2])]:
  r=paired(gap[:,idx].mean(1),1)
  rows.append(dict(delay=k,kind=kind,**r))
 print(k,'comparison shifted > noise, same root, ties=.5',hit.mean(0),'empty',int((~np.isfinite(obs[:,240:240+k]).any(axis=1)).sum()),'mean net gain by scenario',gap.mean(0).round(3),'pooled',round(gap.mean(),3))
export('effect.csv',rows);export('roots.csv',detail)
np.savez_compressed(out/'trajectories.npz',**traces)

def read(name):
 with name.open() as f:return {(r['root'],r['kind'],r['delay']):float(r['gain']) for r in csv.DictReader(f)}
orig=read(BASE/'timing/roots.csv');new=read(out/'roots.csv')
contrasts=[]
for k in ('0','1','12','24','48'):
 for kind,tags in [('all',CASES),('shift',CASES[1:]),('noise',CASES[:1])]:
  q=np.array([np.mean([new[str(s),t,k]-orig[str(s),t,k] for t in tags]) for s in range(61243001,61243049)])
  row=paired(q,1);contrasts.append(dict(delay=k,kind=kind,**row))
  if kind=='shift':print('paired shift keep fresh effect',k,*[round(row[j],4) for j in ('mean','lo','hi')])
export('vs_all.csv',contrasts)