"""Analysis driver for the copied simulator. No server entry points."""
import copy, itertools, time, pathlib, sys, csv, json, gzip, platform
import numpy as np
from test_ood_adapt import AdaptOOD
from run_stage2 import build_shuffled_pool, SIGMA_OBS, make_backbone, SCHEDULE
from env_lab import CausalStreamState, eval_physics
from env_stage2 import update_energy

def segment(state,lo,hi,terrain,flip,inputs):
    xs,nd,nc=inputs
    d,c,o,cs,E=state
    t0=time.process_time_ns()
    records=[]
    for t in range(lo,hi):
        if E<=0: break
        X=xs[t]
        A=cs.peek_features(X)
        pd,vd,sd=d.predict_mean_var(*A)
        pc,vc,sc=c.predict_mean_var(*A)
        cp=np.maximum(0.,pc+1.645*np.sqrt(np.maximum(np.maximum(vc,o.ood_var(X)),0.)+max(sc,1e-6)))
        ok=E+.65-cp>.35
        u=X[:,0]
        def choose(mask):
            if (ok&mask).any():return int(np.argmax(np.where(ok&mask,pd-cp,-1e9)))
            return int(np.argmin(np.where(mask,cp,np.inf)))
        j=choose(np.ones(8,dtype=bool))
        g=0
        if E<=1.5:
            j=int(u.argmin());g=1
        elif E<3.5 and u[j]>1.5:
            j=choose(u<=1.5);g=2
        if flip:
            xx,dx,mx=[a.copy() for a in A]
            if terrain=='mud':
                xx[:,4]=1-xx[:,4];mx[:,4]=1-mx[:,4];dx[:,4]*=-1
            else: xx[:,1]*=-1
            ds,co=eval_physics(terrain,xx,dx,mx)
        else: ds,co=eval_physics(terrain,*A)
        slotd,slotc=d._map_idx(),c._map_idx()
        cost=co[j]+nc[t]
        x,dx,mx=cs.step(X[j])
        d.observe(x,dx,mx,ds[j]+nd[t]);c.observe(x,dx,mx,cost)
        o.update(x,cost-pc[j],np.sqrt(max(vc[j]+max(sc,1e-6),1e-6)))
        finish,alive=update_energy(E,cost,.65,5.)
        records.append([t+1,j,float(E),float(u[j]),float(ds[j]),float(co[j]),float(cost),float(pd[j]),float(pc[j]),float(cp[j]),slotd,slotc,g,float(finish)])
        E=finish
    state[-1]=E
    return records,time.process_time_ns()-t0

def inputs_for(seed):
    rng=np.random.default_rng(seed*131+19)
    xs,_=build_shuffled_pool(rng,640,'hazard')
    return xs,rng.normal(0,SIGMA_OBS,640),rng.normal(0,SIGMA_OBS,640)
def one(seed,model,inputs,log):
    order=list(itertools.permutations(SCHEDULE[:3]))[(seed-62641001)%6]
    lens=np.random.default_rng(seed*937).permutation([110,140,180,210]).tolist()
    state=[*make_backbone('Yuan-Atomic-Time' if model=='Y' else 'SINDy-Poly2-Time'),AdaptOOD(10,gamma=.95),CausalStreamState(),2.5]
    t=0;pt=0;pre=[]
    for ter,n in zip(order,lens):
        rec,ns=segment(state,t,t+n,ter,False,inputs)
        pre+=rec;pt+=ns;t+=n
    def out(key,rows):log.write(json.dumps([seed,model,key,rows],separators=(',',':'),allow_nan=False)+'\n')
    out('pre',pre)
    out('snapshot',[[h.brain.exprs,h.brain.w.tolist(),[[e,w.tolist()] for e,w,_,_ in h.bank],h.probs.tolist()] for h in state[:2]])
    for scene,ter in [('return',order[0]),('flip',order[0]),('stay',order[2]),('new','static_ctrl')]:
        initial={}
        for arm in (['keep','clear','neutral'] if model=='Y' else ['keep','clear']):
            fork=copy.deepcopy(state)
            if arm!='keep':
                for head in fork[:2]:
                    if arm=='clear':head.bank=[]
                    head.probs=np.zeros(len(head.bank)+1);head.probs[0]=1.;head.slot_streak={}
            rec,ns=segment(fork,t,640,ter,scene=='flip',inputs)
            out(scene+'-'+arm,rec)
            if rec:assert rec[0][2]==state[-1]
            assert len(rec)==lens[-1] or fork[-1]<=0
            b=dict(seed=seed,model=model,scene=scene,arm=arm,order='-'.join(order),lens='-'.join(map(str,lens)),start=state[-1],end=fork[-1],alive=int(fork[-1]>0),steps=len(rec),presteps=len(pre),prefix=sum(v[4] for v in pre),distance=sum(v[4] for v in rec),utility=sum(v[4]-v[5] for v in rec),d20=sum(v[4] for v in rec[:20]),d40=sum(v[4] for v in rec[:40]),Dslot=sum(v[10]>0 for v in rec),Cslot=sum(v[11]>0 for v in rec),Drecall=fork[0].stats['recall']-state[0].stats['recall'],Crecall=fork[1].stats['recall']-state[1].stats['recall'],Dstore=len(state[0].bank),Cstore=len(state[1].bank),Dactive=state[0]._map_idx(),Cactive=state[1]._map_idx(),cpu_ms=(pt+ns)/1e6,candidates=sum(h.cand_evals for h in fork[:2]))
            b['total']=b['prefix']+b['distance']
            yield b
def run(start,n,name):
    print(platform.python_version(),np.__version__,time.ctime(),flush=True)
    with gzip.open(name+'.jsonl.gz','xt',compresslevel=2) as log,open(name+'.csv','x') as f:
        writer=None
        for i in range(start,start+n):
            seed=62641001+i
            ins=inputs_for(seed)
            for m in ('YP' if i%2==0 else 'PY'):
                for b in one(seed,m,ins,log):
                    if writer is None:
                        writer=csv.DictWriter(f,fieldnames=list(b))
                        writer.writeheader()
                    writer.writerow(b)
            f.flush()
            print(i,seed,time.ctime(),flush=True)
if __name__=='__main__':run(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])

