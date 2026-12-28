"""Post-hoc 2 x 2 x 2 intervention in archived 11C. No new procedure used for retention."""
from inputs import *
from summary import paired
import sys
out=Path(sys.argv[1]);out.mkdir(mode=0o700)
L=mine();N=len(L);I=np.arange(N)
X,D,U,E,RP,Y=(np.stack([r[j] for r in L]) for j in range(2,8))
orig=np.load(BASE/'results/mine.npz')
def ridge(H,z):
 T=H.transpose(0,2,1)
 return np.linalg.solve(T@H+np.eye(3),(T@z[:,:,None]))
def prepend(buf,ok,z):
 buf[ok,1:]=buf[ok,:-1]
 buf[ok,0]=z[ok]
def sim(A,B,C):
 # ABC=1 means block pre-240 experience in that role. A=base B=nearest C=scope calibration.
 hist=np.zeros((N,36,3));val=np.zeros((N,36))
 evidence=np.zeros((N,36,3));deviations=np.zeros((N,36))
 length=np.zeros(N,int);fresh=length.copy()
 gates=np.zeros((N,2));passed=gates.copy()
 rec=[];net=[];predicted=[]
 for t in range(360):
  if t==240 and C:evidence.fill(0);deviations.fill(0)
  train=hist*(np.arange(36)<(fresh if t>=240 and A else length)[:,None])[:,:,None]
  q=np.concatenate((np.ones((N,4,1)),X[:,t]),2)
  b=(q@ridge(train,val))[:,:,0].clip(-1,1)
  n=fresh if t>=240 and B else length
  d2=(hist[:,None,:,1:]-X[:,t,:,None,:])**2
  d2=np.where((np.arange(36)<n[:,None])[:,None,:,None],d2,np.inf)
  j=np.stack((d2.sum(-1).argmin(2),d2[:,:,:,0].argmin(2),d2[:,:,:,1].argmin(2)),2)
  z=np.where(n[:,None,None]>0,val[I[:,None,None],j]-b[:,:,None],0)
  p=(b+(z@ridge(evidence,deviations))[:,:,0]).clip(-1,1)
  scores=(5+4*p+np.array([0,0,3,3]))*np.array([1.,1.,.9**2,.9**2])-D[:,t]-np.array([0,0,.65,.65])
  ready=((gates>=2)&(passed>=.75*gates)).all(1)
  scores[~ready,2:]=-np.inf
  pick=np.where(E[:,t],RP[:,t],scores.argmax(1))
  lock=pick>=2
  good=U[:,t,:]<.9
  try_b=lock&good[:,0]
  gates[:,0]+=lock;passed[:,0]+=try_b;gates[:,1]+=try_b;passed[:,1]+=try_b&good[:,1]
  ok=~lock|good.all(1)
  v=np.where(ok,Y[I,t,pick],0.)
  gain=(5+4*v+3*lock)*ok-D[I,t,pick]-.65*lock
  prepend(evidence,ok,z[I,pick]);prepend(deviations,ok,v-b[I,pick])
  prepend(hist,ok,q[I,pick]);prepend(val,ok,v)
  length+=ok
  if t>=240:fresh+=ok
  rec.append(pick);net.append(gain);predicted.append(p)
 return np.stack(rec,1),np.stack(net,1),np.stack(predicted,1)
results={};extra={}
for code in ['000','001','010','011','100','101','110','111']:
 actions,gain,p=sim(*map(int,code))
 assert np.array_equal(actions[:,:240],orig['learn_pick'][:,:240])
 ref={'000':'learn','001':'clear_rules','110':'clear_examples','111':'clear_both'}.get(code)
 if ref:
  assert np.array_equal(actions,orig[ref+'_pick'])
  assert np.max(abs(gain-orig[ref+'_net']))<1e-12
  assert np.max(abs(p-orig[ref+'_p']))<1e-10
 extra[code+'_q']=actions[:,240:];extra[code+'_g']=gain[:,240:]
 results[code]=gain[:,240:].reshape(48,3,120)
 print(code,np.round(results[code].sum(2).mean(0),3),round(results[code].sum(2).mean(),3),ref)
np.savez_compressed(out/'trajectories.npz',**extra)
rows=[]
for h in [12,24,48,120]:
 for k,idx in [('all',[0,1,2]),('shift',[1,2])]+[(c,[i]) for i,c in enumerate(CASES)]:
  M={a:v[:,idx,:h].sum(-1).mean(-1) for a,v in results.items()}
  effects={a+'-000':v-M['000'] for a,v in M.items() if a!='000'}
  effects.update({'110-111':M['110']-M['111'],'110-100':M['110']-M['100'],'110-010':M['110']-M['010'],
  'interaction_AB_keep_C':M['110']-M['100']-M['010']+M['000']})
  for j in range(3):
   effects['marginal_'+'ABC'[j]]=sum((v if a[j]=='1' else -v) for a,v in M.items())/4
  for e,v in effects.items():
   r=paired(v,1);rows.append(dict(h=h,kind=k,effect=e,**r))
   if h==120 and e in ('110-111','110-000','100-000','010-000','interaction_AB_keep_C') and k!='shift':
    print(k,e,*[round(float(r[i]),3) for i in ['mean','lo','hi']])
with (out/'factorial.csv').open('x',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print('PASS identical predictions, actions and rewards in original four controls')
