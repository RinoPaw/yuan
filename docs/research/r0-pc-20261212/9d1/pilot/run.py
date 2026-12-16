import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import math,itertools,json,hashlib,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
from collections import deque
import numpy as np
ROOT=Path(__file__).resolve().parent
H=12000
SPLITS=((.003,.003),(.00335,.00265))
LAGS=((0,0),(40,180),(180,40))
ARMS=("mapping","fixed","weak","predict","adaptive")
def delta(x,p):return (p-x+4)%8-4
def clip(x,a,b):return max(a,min(b,x))
def run(job):
 split,lags,arm,seed=job
 rng=np.random.default_rng(seed)
 x=float(rng.uniform(0,8));v=0.;b=.075 if seed%2==0 else -.075
 phase=float(rng.uniform(0,2*math.pi))
 noise=rng.normal(size=(H,7))*[.006,.015,.015,.01,.01,.01,.01]
 probe=rng.choice([-.5,.5],20)
 stock=[1.,1.];E=[1.5,1.5];q=[deque([0.]*l) for l in lags]
 late=[0.,0.];pend=[0.,0.];regen=1-math.exp(-1/300)
 burden=xy=xx=0.;prevu=prevv=0.;bh=.075;vh=pos=0.;anchor=None;start=0;k=0;fraction=.55;prior_e=None;nominal=np.array([.5,-.5]);intercept=np.array([.035,.035]);model=np.column_stack([intercept,nominal]);P=np.array([np.diag([2.,40.]) for _ in range(2)]);history=[];ops=0
 tr=np.empty((H,27))
 for t in range(H):
  bias=(split[0]-.003)*(1 if (t//1800)%2==0 else -1);ops=0
  shift=.35*math.sin(2*math.pi*t/700+phase)
  d=[delta(x,(4*k+shift)%8) for k in range(2)]
  c=[stock[k]*math.exp(-.5*(d[k]/.55)**2) for k in range(2)]
  vo=v+noise[t,0];eo=[E[k]+noise[t,k+1] for k in range(2)]
  go=[c[k]*d[k]/.55**2+noise[t,k+3] for k in range(2)]
  co=[max(0.,c[k]+noise[t,k+5]) for k in range(2)]
  if 0<t<=20:xy+=prevu*(vo-.7*prevv);xx+=prevu**2
  if t==20:bh=math.copysign(clip(abs(xy/max(xx,1e-9)),.035,.12),xy)
  if t:
   vh=.75*(.7*vh+bh*prevu)+.25*vo
   pos=(pos+vh)%8
  if t<20:u=float(probe[t])
  else:
   for j in range(2):
    off=.3025*go[j]/max(co[j],.01)
    if co[j]>(.12 if anchor is None else .07) and abs(off)<.95:
     estimate=(pos+off-4*j)%8
     if anchor is None:anchor=estimate;start=t
     else:anchor=(anchor+.15*delta(anchor,estimate))%8
   if anchor is None:desired=.08
   else:
    if (t-start)%300==0:
     if prior_e is not None:
      y=np.array(eo)-prior_e
      xvec=np.array([1.,fraction-.55])
      for j in range(2):
       if max(eo[j],prior_e[j])<1.93:
        err=float(y[j]-model[j]@xvec)
        intercept[j]=.65*intercept[j]+.35*(y[j]-nominal[j]*(fraction-.55))
        if arm=="adaptive":
         gain=P[j]@xvec/(.92+xvec@P[j]@xvec)
         model[j]+=gain*err
         P[j]=(P[j]-np.outer(gain,xvec@P[j]))/.92
         model[j,0]=clip(model[j,0],-.35,.35)
         model[j,1]=clip(model[j,1],.05,1.5) if j==0 else clip(model[j,1],-1.5,-.05)
     if arm=="mapping":fraction=.7 if bias>0 else (.4 if bias<0 else .55)
     elif arm=="fixed":fraction=.55
     elif arm=="weak":fraction=.65 if eo[0]<eo[1]-.08 else (.45 if eo[1]<eo[0]-.08 else .55)
     else:
      opts=(.35,.4,.45,.5,.55,.6,.65,.7,.75)
      base=intercept if arm=="predict" else model[:,0]
      slope=nominal if arm=="predict" else model[:,1]
      def score(p):
       future=np.minimum(2,np.array(eo)+base+slope*(p-.55))
       return min(future)+.1*sum(future)-.06*abs(p-.55)
      fraction=max(opts,key=score)
      ops+=len(opts)*2
     prior_e=np.array(eo);history.append([t,*eo,fraction,*intercept,*model.flatten()])
    k=int((t-start)%300>=round(300*fraction))
    desired=clip(.25*delta(pos,(anchor+4*k)%8),-.15,.15)
   u=clip((desired-.7*vh)/bh,-.65,.65)
  prevv,prevu=vo,u
  v1=.7*v+b*u;x1=(x+v1)%8
  shift1=.35*math.sin(2*math.pi*(t+1)/700+phase)
  costs=[.003+bias+.003*u*u+.000002+2e-8*ops,.003-bias];old=E.copy();sold=stock.copy()
  takes=[];dels=[];spills=[];defs=[];renewals=[]
  for k in range(2):
   take=min(1.25*stock[k],.05*stock[k]*math.exp(-.5*(delta(x1,(4*k+shift1)%8)/.55)**2))
   depleted=stock[k]-take/1.25;renew=(1-depleted)*regen;stock[k]=depleted+renew
   assert abs(1.25*(stock[k]-sold[k])+take-1.25*renew)<1e-10
   if lags[k]:dq=q[k].popleft();q[k].append(take)
   else:dq=take
   pend[k]+=take-dq
   assert abs(pend[k]-sum(q[k]))<1e-8
   raw=E[k]+dq-costs[k];sp=max(0.,raw-2);df=max(0.,-raw);E[k]=clip(raw,0,2)
   assert abs(E[k]-old[k]-dq+costs[k]+sp-df)<1e-10
   assert 0<=stock[k]<=1 and 0<=E[k]<=2
   if t>=H//2:late[k]+=dq-costs[k]
   takes.append(take);dels.append(dq);spills.append(sp);defs.append(df);renewals.append(renew)
  tr[t]=[t,x,v,u,*old,*E,*sold,*stock,*takes,*dels,*pend,*costs,x1,*spills,*defs,*renewals]
  x,v=x1,v1;burden+=sum(max(0,.5-e) for e in E)
  if min(E)<=0:break
 n=t+1;alive=bool(n==H and min(E)>0)
 tag=f"{split[0]}_{lags[0]}_{lags[1]}_{arm}_{seed}"
 path=ROOT/"traces"/(tag+".npz")
 np.savez(path,trace=tr[:n],decisions=np.array(history),columns="t x v u E W next_E next_W R0 R1 next_R0 next_R1 intakeE intakeW deliveryE deliveryW pendingE pendingW costE costW next_x spillE spillW deficitE deficitW renewalE renewalW".split())
 return dict(split=split,lags=lags,arm=arm,seed=seed,steps=n,alive=alive,burden=(burden+H-n)/H,late_net=[z/(H//2) for z in late] if alive else None,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
def main():
 (ROOT/"traces").mkdir(exist_ok=False)
 jobs=list(itertools.product(SPLITS,LAGS,ARMS,range(6230,6238)))
 cfg=dict(horizon=H,splits=SPLITS,lags=LAGS,arms=ARMS,seeds=list(range(6230,6238)),workers=min(24,os.cpu_count()),source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),note="9D1 exploratory fixed/weak/predict/adaptive and privileged context mapping; static vs alternating demand bias; same navigation; proxy compute charge per tick and prediction operation")
 (ROOT/"config.json").write_text(json.dumps(cfg,indent=2))
 start=time.time();rows=[]
 with ProcessPoolExecutor(max_workers=cfg["workers"]) as ex:
  fs=[ex.submit(run,j) for j in jobs]
  with (ROOT/"runs.jsonl").open("x") as f:
   for fut in as_completed(fs):
    r=fut.result();rows.append(r);f.write(json.dumps(r)+"\n");f.flush()
    if len(rows)%12==0:print(len(rows),"/",len(jobs),flush=True)
 groups=[]
 for s,l,a in itertools.product(SPLITS,LAGS,ARMS):
  rs=[r for r in rows if r["split"]==s and r["lags"]==l and r["arm"]==a];sv=[r for r in rs if r["alive"]]
  groups.append(dict(split=s,lags=l,arm=a,alive=len(sv),mean_life=float(np.mean([r["steps"] for r in rs])),burden=float(np.mean([r["burden"] for r in rs])),late_net=np.mean([r["late_net"] for r in sv],axis=0).tolist() if sv else None))
 (ROOT/"summary.json").write_text(json.dumps(dict(lives=len(rows),ticks=sum(r["steps"] for r in rows),seconds=time.time()-start,groups=groups),indent=2))
 print("DONE",len(rows),flush=True)
if __name__=="__main__":main()
