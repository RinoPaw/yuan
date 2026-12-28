"""Counterexamples to specificity of the four-choice curriculum score."""
import numpy as np, csv, gzip, json, time
from summary import export,table
from collections import defaultdict
def generate(seed,n):
    r=np.random.default_rng(seed)
    vals=[(r.uniform(-1,1,(4,2)),r.uniform(.2,1.4,4),r.normal(0,.035,4),r.random(2),r.random(),int(r.integers(4))) for _ in range(n)]
    X,dist,noise,dice,coin,pick=map(np.asarray,zip(*vals))
    x,z=X.transpose(2,0,1)
    rules=np.stack([x*z,.80*np.tanh(3*x),-x*z],axis=1)
    sealed=np.array([0,0,1,1],dtype=bool)
    scores=np.where(sealed,.90**2,1.)*(5+4*rules+sealed*3.)-dist[:,None,:]-.65*sealed
    zeros=np.where(sealed,.90**2,1.)*(5+sealed*3.)-dist-.65*sealed
    best=scores.argmax(axis=2);op=scores[:,:,:2].argmax(axis=2)
    b= zeros.argmax(axis=1)
    short=2+dist[:,2:].argmin(axis=1)
    shortopen=dist[:,:2].argmin(axis=1)
    series=np.repeat([0,1,0,2],120)[:n]
    state=dict(rules=rules,dist=dist,noise=noise,dice=dice,coin=coin,pick=pick,best=best,op=op,b=b,short=short,shortopen=shortopen,series=series)
    if n==480:
        yield 'source','ABAC',rules[np.arange(n),series],state
        return
    rg=np.random.default_rng(seed*43)
    start=int(rg.integers(90,151))
    u=rg.uniform(.25,.75);wx,wz=rg.choice([-1,1],2)*[u,1-u]
    offset=seed-91483001;ix=offset%2;sgn=(-1)**((offset//2)%2)
    th=np.random.default_rng(seed*83).uniform(-.35,.35)
    for env in ['product','additive']:
        first=x*z if env=='product' else wx*x+wz*z
        second=rules[:,1] if env=='product' else .75*np.sin(np.pi*z)
        for scene in ['A','C','patch','diag']:
            alt={'A':False,'C':True,'patch':sgn*(X[:,:,ix]-th)>0,'diag':sgn*((x+(-1)**ix*z)/np.sqrt(2)-th)>0}[scene]
            true=np.where(alt,-first,first)
            true[:start]=first[:start];true[start:240]=second[start:240]
            yield env,scene,true,state
def play(mode,true,rules,dist,noise,dice,coin,pick,best,op,b,short,shortopen,series):
    outcome=np.clip(true+noise,-1,1)
    k1=k2=n1=n2=0;model=None;L=[]
    for t in range(len(true)):
        ready=n1>=2 and n2>=2 and k1/n1>=.75 and k2/n2>=.75
        if mode=='uniform' or coin[t]<.22:j=int(pick[t])
        elif mode=='sealed':j=int(short[t])
        elif mode=='blind' or (mode=='last' and model==None):j=int(b[t] if ready else shortopen[t])
        else:
            h=series[t] if mode=='clock' else model
            j=int(best[t,h] if ready else op[t,h])
        ok=True
        if j>=2:
            n1+=1;ok=bool(dice[t,0]<.90);k1+=int(ok)
            if ok:n2+=1;ok=bool(dice[t,1]<.90);k2+=int(ok)
        base=outcome[t,j]
        net=float(ok*(5+4*base+3*(j>=2))-dist[t,j]-.65*(j>=2))
        if mode=='last' and ok:model=int(np.argmin(abs(rules[t,:,j]-base)))
        L.append([j,net,int(ok),model])
    return L
def add(env,scene,seed,name,L):
    U=[v[1] for v in L]
    def alive(x):return int((np.cumsum(np.array(x)-5.25)+24).min()>0)
    out.append(dict(env=env,scene=scene,seed=seed,name=name,total=sum(U),net=sum(U[240:360]),survive=alive(U),back=alive(U[240:360])))
out=[]
with gzip.open('audit.jsonl.gz','xt',compresslevel=2) as log:
    for n,base,num in [(480,83162001,192),(360,91483001,96)]:
        for seed in range(base,base+num):
            for env,scene,true,state in generate(seed,n):
                for mode in (['blind','sealed','uniform','last','clock'] if n==480 else ['last','clock','blind']):
                    L=play(mode,true,**state)
                    log.write(json.dumps([env,scene,seed,mode,L],separators=(',',':'))+'\n')
                    add(env,scene,seed,mode,L)
            if seed%24==0:print(seed,time.ctime(),flush=True)
ref={int(r['seed']):float(r['net']) for r in table('../03-crystals/crystal') if r['name']=='Yuan' and r['kind']=='game'}
import yuan as y
for a in map(json.loads,gzip.open('../03-crystals/crystal.jsonl.gz','rt')):
    seed,kind,model,scene,arm,L=a
    if kind=='game' and model=='Yuan':
        q=y.Experiment(seed)
        for old in L:
            row=q.step()['row']
            assert [row['pick'],row['net']]==old[:2]
        add('source','ABAC',seed,'Yuan',L)
        assert abs(out[-1]['total']-ref.pop(seed))<1e-6
assert not ref
export('audit',out)
g=defaultdict(list)
for r in out:g[r['env'],r['name']].append([r[k] for k in ('total','net','survive','back')])
for k,v in g.items():print(k,len(v),np.round(np.mean(v,axis=0),4),flush=True)

