"""Run on a single CPU with independent rows. Results directory must not exist."""
from inputs import *
from readout import *
import sys,time,resource
def save(name,L):
 with (out/name).open('x',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(L[0]));w.writeheader();w.writerows(L)
def timing(task,method,t0,count):
 elapsed=time.process_time()-t0
 costs.append(dict(task=task,method=method,cpu_seconds=elapsed,batch_steps=count,us_per_stream_step=elapsed*1e6/count))
 print(task,method,round(elapsed,3),flush=True)
def diagnostic():
 A=passive();N=len(A);T=240
 Q=np.zeros((N,T,2));O=np.full((N,T),np.nan);Y=O.copy();entry=[]
 for i,(_,_,t,_,x,o,y,*_) in enumerate(A):
  Q[i,120-t:]=x;O[i,120-t:]=o;Y[i,120-t:]=y
 ref=np.stack([a[-1] for a in A]);true=Y[:,120:];assert np.isfinite(true).all()
 outputs={k:ref[:,:,j].clip(-1,1) for k,j in [('hybrid',2),('five',6),('periodic',7),('lean',5)]}
 for method in METHODS:
  clock=time.process_time()
  b=Readout(method,N,2);rng=np.random.default_rng(76901)
  preds=[];weights=[]
  for t in range(T):
   p,w=b.predict(Q[:,t:t+1],keys(method,rng,N,6))
   if t>=120:preds.append(p[:,0])
   if t>=120 and method=='learn':weights.append(w[:,:,0])
   b.observe(np.zeros(N,int),O[:,t])
  outputs[method]=np.stack(preds,axis=1)
  if method=='learn':W=np.stack(weights,axis=1)
  assert np.ptp(outputs[method][:,0].reshape(48,6),axis=1).max()<1e-10
  assert np.allclose(outputs[method][::6,:13],outputs[method][5::6,:13],rtol=0,atol=1e-10)
  timing('11B',method,clock,N*T)
 bad=(ref[:,:,2]*true<0)&(ref[:,:,4]*true<0)
 for m,p in outputs.items():
  losses=(p-true)**2
  for i,(s,k,warm,j,_,_,_,axis,mask,L) in enumerate(A):
   for h in (12,24,48,108):
    a=slice(j,j+h);l=losses[i,a];ch=mask[warm:][a];fault=bad[i,a]
    entry.append(dict(seed=s,kind=k,method=m,h=h,mse=l.mean(),changed_n=int(ch.sum()),changed_sum=l[ch].sum(),
      kept_n=int((~ch).sum()),kept_sum=l[~ch].sum(),wrong_n=int(fault.sum()),wrong_sum=l[fault].sum(),
      axis_gap=np.mean(abs(W[i,a,axis+1])-abs(W[i,a,2-axis])) if m=='learn' and k in ('patch','delay') else ''))
 save('passive.csv',entry)
 np.savez_compressed(out/'passive.npz',W=W,**outputs)
def skills_advance(attempt,dice,success,tries):
 req=np.stack([attempt,attempt&(dice[:,0]<.9)],1)
 tries+=req;success+=req&(dice<.9)
 return ~attempt|np.all(dice<.9,axis=1)
def crystals():
 A=mine();N=len(A);ix=np.arange(N)
 X,dist,dice,coin,random_choice,truth=(np.stack([z[j] for z in A]) for j in range(2,8))
 sealed=np.array([0,0,1,1],bool)
 odds=np.array([1.,1.,.9**2,.9**2])
 runs={};L=[]
 for method in METHODS+['clear_rules','clear_examples','clear_both']:
  clock=time.process_time()
  b=Readout('learn' if method.startswith('clear') else method,N,2)
  rng=np.random.default_rng(76902)
  success=np.zeros((N,2),int);tries=success.copy()
  rewards=[];moves=[];quality=[];forecasts=[]
  for t in range(360):
   if t==240:
    b.cut(method in ('clear_examples','clear_both'),method in ('clear_rules','clear_both'))
   p,_=b.predict(X[:,t],keys(method,rng,N,3))
   score=odds*(5+4*p+3*sealed)-dist[:,t]-.65*sealed
   ready=np.all((tries>=2)&(success*4>=3*tries),axis=1)
   legal=~sealed|ready[:,None]
   pick=np.where(coin[:,t],random_choice[:,t],np.where(legal,score,-np.inf).argmax(1))
   ok=skills_advance(sealed[pick],dice[:,t],success,tries)
   seen=np.where(ok,truth[ix,t,pick],np.nan)
   b.observe(pick,seen)
   net=ok*(5+4*np.nan_to_num(seen)+3*sealed[pick])-dist[ix,t,pick]-.65*sealed[pick]
   rewards.append(net);moves.append(pick);quality.append(seen);forecasts.append(p)
  gain=np.stack(rewards,1);sel=np.stack(moves,1)
  assert np.ptp(sel[:,:240].reshape(48,3,240),axis=1).max()==0
  assert np.all(sel[coin]==random_choice[coin])
  if method.startswith('clear'):assert np.array_equal(sel[:,:240],runs['learn_pick'][:,:240])
  runs[method+'_pick']=sel;runs[method+'_net']=gain;runs[method+'_seen']=np.stack(quality,1)
  runs[method+'_p']=np.stack(forecasts,1)
  timing('11C',method,clock,N*360)
 for i,(s,k,*_,ref) in enumerate(A):
  arms={m[:-4]:(r[i,240:],runs[m[:-4]+'_pick'][i,240:]) for m,r in runs.items() if m.endswith('_net')}
  arms.update(ref)
  for m,(g,q) in arms.items():
   L.append(dict(seed=s,kind=k,method=m,first24=g[:24].sum(),first48=g[:48].sum(),net=g.sum(),
    survive=int(np.min(24+np.cumsum(g)-5.25*np.arange(1,121))>0),
    disagreement=int(np.sum(q!=arms['base'][1])),sealed=int(np.sum(q>=2)),fail=int(np.sum((q>=2)&(np.max(dice[i,240:],axis=1)>=.9)))))
 save('mine.csv',L)
 np.savez_compressed(out/'mine.npz',**runs)
def orchard():
 X,home,go,tie,access,stored=fruit();N,T,D=X.shape;L=[];raw={}
 for mode in ['roll','common']:
  variants={'old':stored[mode],'shelf':X[:,:,2]==0,'always':np.ones_like(tie),'never':np.zeros_like(tie)}
  for method in METHODS:
   clock=time.process_time();rng=np.random.default_rng(76903)
   b=Readout(method,N,D);a=[];vals=[]
   for t in range(T):
    p,_=b.predict(X[:,t:t+1],keys(method,rng,N,1))
    pred=p[:,0]*6
    take=np.where(pred==home[:,t],tie[:,t],pred>home[:,t])
    b.observe(np.zeros(N,int),np.where(take if mode=='roll' else access[:,t],go[:,t]/6,np.nan))
    a.append(take);vals.append(pred)
   variants[method]=np.stack(a,1);raw[mode+'_'+method+'_p']=np.stack(vals,1)
   timing('17C_'+mode,method,clock,N*T)
  for m,a in variants.items():
   raw[mode+'_'+m+'_pick']=a
   score=np.where(a,go,home);opens=a.sum(1)
   for i in range(N):
    L.append(dict(seed=380000+i,kind=mode,method=m,meal=score[i].mean(),go_rate=opens[i]/T,
       n_go=int(opens[i]),n_disagree=int(np.sum(a[i]!=variants['base'][i])),
       first48=score[i,:48].mean(),last48=score[i,-48:].mean()))
 save('fruit.csv',L)
 np.savez_compressed(out/'fruit.npz',**raw)
if __name__=='__main__':
 out=Path(sys.argv[1]);out.mkdir(mode=0o700,exist_ok=False)
 costs=[]
 for task in [diagnostic,crystals,orchard]:task()
 save('time.csv',costs)
 print('DONE maxrss_kib',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
