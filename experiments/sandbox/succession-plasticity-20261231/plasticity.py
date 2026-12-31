"""B. Freeze forecasts from an actual t138 body before applying new tasks."""
import copy, math, random, statistics
from common import *
check_sources()
sys.path.insert(0,dep("finite-maker"))
import trial as T
from machine import Body

N=128
FAMILIES={"ring":(1,2,3,4,5,6,7,0),"tail":(1,2,3,6,7,2,4,5)}
LOSSES=(3,4,5,6,7)
CUES=T.KEY
ORDER=T.ORDERED
PREFIX=T.SCRIPT
assert len(PREFIX)==138
PROB=.8
TICKS=8

class Noisy(Body):
    def signal(self,action,flow):
        if not flow and self.drop:
            return None,None
        return super().signal(action,flow)

def setup(labels,links,targets,skip):
    b=T.fork('12')
    for c in range(4):
        p=b.part('R'+str(c))
        p.data=tuple(labels[i] for i in p.data)
    for i,j in enumerate(links):
        b.part('W'+str(labels[i])).data=(labels[j],labels[i])
    goals=dict(zip(CUES,(labels[i] for i in targets)))
    a=T.span(b,'abundant',goals,1,16)
    assert b.e==26 and not b.stock
    arm='limit13' if skip is None else 'limit12'
    if skip is not None:
        T.ORDERED=tuple(k for k in ORDER if k!='W'+str(labels[skip]))
    try:
        z=T.span(b,arm,goals,17,63)
    finally:
        T.ORDERED=ORDER
    y=T.span(b,arm,goals,64,138)
    rows=a+z+y
    ok=all(r[3] for r in rows[113:121]+rows[130:138]) and T.view(b)==''.join(str(goals[c]) for c in CUES)
    links_now={i:p.data[0] for i in range(8) if (p:=b.part('W'+str(i)))}
    assert len(links_now)==8-int(skip is not None)
    assert T.code(b.part('M'))=='01'
    assert T.view(b)==rows[-1][-1]
    metrics=dict(old=int(ok),stock=len(b.stock),energy=b.e,builds=sum(bool(r[11]) for r in rows),
                 prev_hits=sum(r[3] for r in rows),writers=len(links_now))
    return b,rows,links_now,metrics

def dist(edges,src,target):
    seen=set()
    while src is not None and src not in seen:
        if src==target:return len(seen)
        seen.add(src)
        src=edges.get(src)
    return 99

def chance(d):
    return sum(math.comb(TICKS-1,k)*PROB**k*(1-PROB)**(TICKS-1-k)
               for k in range(d,TICKS))

def forecast(edges,tasks):
    return [chance(dist(edges,a,v)) for _,a,v in tasks]

def intervene(base,task,mask):
    c,_,v=task
    b=copy.deepcopy(base)
    b.__class__=Noisy
    T.SCRIPT=PREFIX+c*TICKS
    actions=[]
    for j in range(TICKS):
        b.drop=mask[j]
        t=139+j
        r=T.span(b,'abundant',{c:v},t,t)[0]
        actions.append([r[2],r[3],r[4],r[9],r[10],r[5],r[11],r[12],r[13]])
    T.SCRIPT=PREFIX
    return int(actions[-1][1]),actions

def main(out):
    out.mkdir()
    with (out/'bodies.csv').open('x',newline='') as stream, (out/'predictions.csv').open('x',newline='') as scores, archive(out/'events.jsonl.gz') as log:
        bodies,forecasts=Table(stream),Table(scores)
        for family,topo in FAMILIES.items():
            for seed in range(420000,420000+N):
                rng=random.Random('yuan-b-v1-'+str(seed))
                labels=rng.sample(range(8),8)
                targets=list(rng.choice([(1,2),(2,1)]))+[rng.randint(1,3) for _ in range(2)]
                targets += [rng.randint(1,3),rng.randint(2,3),rng.randint(1,3),rng.randint(1,3)]
                tasks=[(c,labels[a],labels[(a+j)%8]) for c,a in zip(CUES,targets) for j in range(1,8)]
                pool={}
                for k in (*LOSSES,None):
                    b,rows,edges,m=setup(labels,topo,targets,k)
                    assert all(b.act(c)==a for c,a,v in tasks)
                    pool[k]=(b,rows,edges,m,forecast(edges,tasks))
                ref=pool[3]
                for k in LOSSES:
                    assert pool[k][3]==ref[3]
                    assert [r[:5] for r in pool[k][1]]==[r[:5] for r in ref[1]]
                # Equal-budget baseline receives the intact diagram and known loss distribution.
                blind=[statistics.mean(pool[k][4][i] for k in LOSSES) for i in range(len(tasks))]
                # Stronger baseline can additionally see every current cue's first write availability.
                signatures={k:tuple(a in pool[k][2] for _,a,_ in tasks) for k in LOSSES}
                plans=[]
                for k,(_,_,edges,m,p) in pool.items():
                    key='full' if k is None else str(k)
                    group=[j for j in LOSSES if k is not None and signatures[j]==signatures[k]]
                    local=[statistics.mean(pool[j][4][i] for j in group) if group else p[i] for i in range(len(tasks))]
                    pred=dict(family=family,seed=seed,skip=key,**m,graph=statistics.mean(p),
                              count=statistics.mean(blind),onehop=statistics.mean(local))
                    forecasts.put(pred)
                    plans.append((k,pred,local))
                scores.flush()
                noise=random.Random('yuan-b-feedback-v1-'+str(seed))
                masks=[[noise.random()>=PROB for _ in range(TICKS)] for _ in tasks]
                dump(log,['world',family,seed,labels,targets,tasks,masks])
                for k,pred,local in plans:
                    b,rows,edges,m,p=pool[k]
                    y=[]; trials=[]
                    for i,task in enumerate(tasks):
                        result,trace=intervene(b,task,masks[i])
                        y.append(result);trials.append(trace)
                    mse=lambda z:statistics.mean((a-h)**2 for a,h in zip(z,y))
                    bodies.put(dict(**pred,hits=sum(y),brier=mse(p),base_brier=mse(blind),local_brier=mse(local)))
                    dump(log,['body',pred['skip'],rows,edges,p,blind,local,y,trials])
                if seed%32==31:print(family,seed,flush=True)
if __name__=='__main__':
    main(Path(sys.argv[1]))
