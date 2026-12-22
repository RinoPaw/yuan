import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[key] = '1'
import numpy as np
import gzip, hashlib, json, pathlib, sys, time
from env_lab import build_episode_data, CausalStreamState, eval_physics
from yuan_dyn import eval_exprs, nig_log_evidence, mdl_prior

ROOT=pathlib.Path(__file__).resolve().parent
N=320; START=120; W=80
ARMS=('adapter','plain_lag_swap','fixed_poly2','cusum_global','cusum_scoped','no_time','wrong_order')
CASES=('global','local','sham')
RAW=('adapter','plain_lag_swap','no_time','wrong_order')
STRONG=('plain_lag_swap','fixed_poly2','cusum_global','cusum_scoped')
PAIR=[(i,j) for i in range(7) for j in range(i,7)]
BIAS=(('bias',),('in',0),('mul',('in',1),('in',3)))
def ridge(F,y):
    return np.linalg.solve(F.T@F+.05*np.eye(F.shape[1]),F.T@y)
def polynomial(z):
    return np.array([1,*z,*[z[i]*z[j] for i,j in PAIR]])
def inputs(seed):
    rng=np.random.default_rng(seed)
    x=build_episode_data(rng,N)[:,0,:]
    state=CausalStreamState()
    d,m=np.array([state.step(v)[1:] for v in x]).transpose(1,0,2)
    g=d[:,5]
    h=np.array([[g[max(0,t-l)] for l in range(3)] for t in range(N)])
    wrong=np.zeros_like(h)
    for t in range(4,N):
        wrong[t]=g[rng.integers(t-3,size=3)]
    context=np.array([rng.permutation(2) for _ in range(N//2)]).flatten()
    onset=int(rng.integers(168,193))
    loc=int(rng.integers(2))
    global_lags=rng.permutation([1,2])
    local_lag=int(rng.integers(1,3))
    noise=rng.normal(0,.02,N)
    noise[onset:onset+10]+=rng.normal(0,.13,10)
    return x,d,m,h,wrong,context,onset,loc,global_lags,local_lag,noise

def guided_basis(x,h,native):
    if not native:
        return np.array([[1,x[0],x[1]*x[3],v] for v in h])
    dx=np.zeros((3,10)); dx[:,5]=h
    return eval_exprs(BIAS+(('diff',5),),np.broadcast_to(x,(3,10)),dx,np.zeros((3,10)))

class Arm:
    def __init__(self,name):
        self.name=name
        self.anchor=[None,None]
        self.active=[0,0]
        self.params=[None,None]
        self.tables=[[],[]]
        self.flags=[None,None]
        self.score=[0.,0.]
        self.exposures=[0,0]
        self.alarm_evidence=[None,None]
        self.fit_count=0
        self.candidates=0
        self.rows_features=0
        self.startup_scores=[None,None]

    def row(self,x,h):
        features=guided_basis(x,h,self.name!='plain_lag_swap')
        if self.name in RAW:
            self.rows_features+=3
            return features,None
        self.rows_features+=4
        return features,polynomial(np.r_[x[[0,1,3,5]],h])

    def warm_boundary(self):
        for s,history in enumerate(self.tables):
            allf=np.array([r[0] for r in history])
            y=np.array([r[2] for r in history])
            ws=[]; values=[]
            for lag in range(3):
                F=allf[:,lag]
                if self.name in ('adapter','no_time','wrong_order'):
                    evidence,w,_,_=nig_log_evidence(F,y)
                    values.append(float(evidence-mdl_prior(BIAS+(('diff',5),),10)))
                else:
                    w=ridge(F,y)
                    values.append(float(-np.sum((F@w-y)**2)))
                ws.append(w)
                self.fit_count+=1
                self.candidates+=1
            idx=int(np.argmax(values))
            self.startup_scores[s]=values
            self.anchor[s]=(idx,ws[idx])
            self.active[s]=idx
            if self.name not in RAW:
                self.refit(s)

    def refit(self,s):
        rows=self.tables[s][-48:]
        self.params[s]=ridge(np.array([r[1] for r in rows]),np.array([r[2] for r in rows]))
        self.fit_count+=1
        self.candidates+=1

    def step(self,t,s,x,h,y):
        F,P=self.row(x,h)
        self.exposures[s]+=1
        if t<START:
            if t>=3:
                self.tables[s].append((F,P,y,t))
            return None
        idx,w=self.anchor[s]
        predictions=F@w
        self.candidates+=3
        if self.name in RAW:
            pred=predictions[self.active[s]]
        else:
            pred=P@self.params[s]
        self.candidates+=1
        conditioned_error=(float(predictions[idx])-y)**2
        self.tables[s].append((F,P,y,t))
        if self.flags[s] is None:
            self.score[s]=max(0.,self.score[s]+conditioned_error-.008)
            if self.score[s]>.06:
                self.flags[s]=t
                if self.name in RAW:
                    recent=self.tables[s][-8:]
                    scores=np.sum(np.array([(f@w-yy)**2 for f,_,yy,_ in recent]),axis=0)
                    self.candidates+=3*len(recent)
                    self.active[s]=int(np.argmin(scores))
                    self.alarm_evidence[s]=[float(a) for a in scores]
                elif self.name.startswith('cusum_'):
                    for k in (range(2) if self.name=='cusum_global' else (s,)):
                        self.tables[k]=self.tables[k][-8:]
                        self.refit(k)
        if self.name not in RAW and self.exposures[s]%4==0:
            self.refit(s)
        return float(pred)

def eval_arm(name,x,h,reordered,c,y,onset,truth):
    arm=Arm(name)
    history=np.zeros_like(h) if name=='no_time' else (reordered if name=='wrong_order' else h)
    since=time.perf_counter_ns()
    pred=np.full(N,np.nan)
    for t in range(N):
        if t==START:
            arm.warm_boundary()
        v=arm.step(t,int(c[t]),x[t],history[t],float(y[t]))
        if v is not None: pred[t]=v
    wall=(time.perf_counter_ns()-since)/1e6
    assert wall < 3000., (name,'common wall ceiling exceeded',wall)
    sq=(y-pred)**2
    sites=[]
    for s in (0,1):
        keep=(c==s)&(np.arange(N)>=onset)&(np.arange(N)<onset+W)
        flag=arm.flags[s]
        if flag is None: label='miss' if truth[s] else 'quiet'
        elif flag<onset: label='premature'
        elif not truth[s]: label='false-site-or-sham'
        elif flag-onset<=24: label='hit'
        else: label='late'
        sites.append(dict(site=s,changed=bool(truth[s]),post_n=int(keep.sum()),post_sse=float(sq[keep].sum()),
                          post_mse=float(sq[keep].mean()),declared_at=flag,
                          delay=None if flag is None else flag-onset,
                          event=label,initial_lag=arm.anchor[s][0],selected_lag=arm.active[s],
                          shadow_sse=arm.alarm_evidence[s]))
    return dict(sites=sites,wall_ms=wall,fits=arm.fit_count,candidate_scores=arm.candidates,
                feature_vectors=arm.rows_features,startup_scores=arm.startup_scores),pred

def run_pair(i,trace):
    seed=int(hashlib.sha256(f'LEO-20261222-0941/A/hidden-delay/dev/{i:02d}'.encode()).hexdigest()[:16],16)
    x,d,m,h,wrong,c,t0,loc,gl,ll,noise=inputs(seed)
    episodes={}
    for case in CASES:
        truth=(gl if case=='global' else np.array([ll*(s==loc) for s in (0,1)]) if case=='local' else np.zeros(2,int))
        label_lag=np.where(np.arange(N)>=t0,truth[c],0)
        private_dx=d.copy(); private_dx[:,5]=h[np.arange(N),label_lag]
        y=eval_physics('headwind',x,private_dx,m)[0]+noise
        # Calibration: unchanged replay equals direct archived source label bit-for-bit.
        if case=='sham':
            np.testing.assert_array_equal(y,eval_physics('headwind',x,d,m)[0]+noise)
        arms={}
        trace_pred={}
        for name in ARMS:
            arm_results, pred=eval_arm(name,x,h,wrong,c,y,t0,truth)
            arms[name]=arm_results
            trace_pred[name]=pred[START:].tolist()
        trace.write(json.dumps(dict(pair=i,scenario=case,observable_site=c[START:].tolist(),
                                    target=y[START:].tolist(), predictions=trace_pred),allow_nan=False)+'\n')
        episodes[case]=dict(onset=t0,truth_lag=[int(a) for a in truth],arms=arms)
    def siterows(name):
        return [r for case in CASES for r in episodes[case]['arms'][name]['sites']]
    xs=siterows('adapter'); idx=[j for j,xr in enumerate(xs) if xr['changed']]
    sse={name:sum(siterows(name)[j]['post_sse'] for j in idx) for name in ARMS}
    mse_other={}
    for j, xr in enumerate(xs):
        if not xr['changed']:
            base=min(siterows(n)[j]['post_mse'] for n in ('fixed_poly2','cusum_scoped'))
            mse_other[j]=xr['post_mse']<=base+max(.1*base,.002)
    measures=dict(
        detection=all(xr['event']=='hit' for xr in xs if xr['changed']),
        zero_false=all(xr['event']!='premature' if xr['changed'] else xr['event']=='quiet' for xr in xs),
        all_error_gates=all(sse['adapter']<=.9*sse[name] for name in ARMS if name!='adapter'),
        unchanged_safety=all(mse_other.values()))
    labels={name:dict(hit=sum(xr['event']=='hit' for xr in siterows(name)),
                      premature=sum(xr['event']=='premature' for xr in siterows(name)),
                      false_scope=sum(xr['event']=='false-site-or-sham' for xr in siterows(name)),
                      miss=sum(xr['event']=='miss' for xr in siterows(name)),
                      late=sum(xr['event']=='late' for xr in siterows(name))) for name in ARMS}
    return dict(pair=i,seed_hex=f'{seed:016x}', episodes=episodes,changed_sse=sse,events=labels,
                gates=measures,joint_success=all(measures.values()),
                reproduced={name:abs(sse[name]-sse['adapter'])<=max(1e-9,.02*sse['adapter']) for name in STRONG})

def run():
    assert (ROOT/'LOCK.sha256').is_file()
    for line in (ROOT/'LOCK.sha256').read_text().splitlines():
        h,p=line.split()
        assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
    rows=[]
    with gzip.open(ROOT/'predictions.jsonl.gz','xt',encoding='utf8') as tf, (ROOT/'paired.jsonl').open('x') as pf:
        for i in range(1,17):
            row=run_pair(i,tf)
            pf.write(json.dumps(row,allow_nan=False)+'\n')
            pf.flush()
            rows.append(row)
            xs=row['changed_sse']
            print(f"PAIR {i:02d} A={xs['adapter']:.9f} plain={xs['plain_lag_swap']:.9f} poly={xs['fixed_poly2']:.9f} scoped={xs['cusum_scoped']:.9f} gates={row['gates']}",flush=True)
    summary=dict(
      pairs=len(rows),joint_success=sum(r['joint_success'] for r in rows),
      reproduction_counts={a:sum(r['reproduced'][a] for r in rows) for a in STRONG},
      passed_gates={k:sum(r['gates'][k] for r in rows) for k in rows[0]['gates']},
      arm_events={a:{k:sum(r['events'][a][k] for r in rows) for k in rows[0]['events'][a]} for a in ARMS},
      median_changed_sse={a:float(np.median([r['changed_sse'][a] for r in rows])) for a in ARMS},
      median_hit_delay={a:float(np.median(ds)) if (ds:=[site['delay'] for r in rows for ep in r['episodes'].values() for site in ep['arms'][a]['sites'] if site['event']=='hit']) else None for a in ARMS},
      maximum_arm_wall_ms={a:max(ep['arms'][a]['wall_ms'] for r in rows for ep in r['episodes'].values()) for a in ARMS})
    (ROOT/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    print('SUMMARY '+json.dumps(summary,ensure_ascii=False),flush=True)

if __name__=='__main__': run()

