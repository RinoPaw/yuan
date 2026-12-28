"""A small, testable decision core. Only the world/driver sees latent returns.
Python 3.12+, NumPy. No network or display dependencies.
"""
from dataclasses import dataclass
import numpy as np

B, W, CAP, SLOTS = 12, 36, 3, 4
PEN, MARGIN = .006, .002
# Features are deterministic and acyclic. 0 = bias; 1,2 = visible cues.
PARENTS = {3:(1,2), 4:(1,), 5:(2,), 6:(1,1), 7:(2,2), 8:(3,), 9:(4,2), 10:(1,5)}
NAMES = ['偏置','光泽 x','纹理 z','x × z','tanh(3x)','tanh(3z)','x²','z²','tanh(3xz)','tanh(3x) × z','x × tanh(3z)']
def features(X, mute=None):
    x, z = X.T
    f=[np.ones_like(x), x, z]
    if mute in (1,2):
        f[mute]=np.zeros_like(x)
    for i,src in PARENTS.items():
        y= np.tanh(3*f[src[0]]) if len(src)==1 else f[src[0]]*f[src[1]]
        f.append(y if mute!=i else np.zeros_like(x))
    return np.column_stack(f)

@dataclass(frozen=True)
class Model:
    graph: tuple = (0,1,2)
    weights: tuple = (0.,0.,0.)
    def predict(self, F):
        return F[:,self.graph] @ self.weights

def fit(g, F, y):
    X=F[:,g]
    w=np.linalg.solve(X.T@X + .04*np.eye(len(g)), X.T@y)
    return Model(g,tuple(map(float,w)))

def edits(g):
    mandatory=set(i for j in g[3:] for i in PARENTS[j])
    for i,pa in PARENTS.items():
        if i not in g and len(g)<CAP+3 and all(k in g for k in pa):
            yield 'grow',tuple(sorted(g+(i,)))
        elif i in g and i not in mandatory:
            yield 'prune',tuple(j for j in g if j!=i)

class Learner:
    """One observation at a time. Freeze the deployed predictor for B scored encounters."""
    def __init__(self,grow=True,memory=True,rich=False):
        self.model=Model(tuple(range(11)),(0.,)*11) if rich else Model()
        self.grow=grow and not rich
        self.memory=memory
        self.past=[]; self.new=[]; self.bank=[]; self.serial=0

    def observe(self,xz,target):
        self.new.append((*xz,float(target)))
        if len(self.new)<B: return None
        old=self.model
        v=np.array(self.new); V=features(v[:,:2]); y=v[:,2]
        def score(m):
            loss=float(np.mean((m.predict(V)-y)**2))
            return loss+PEN*(len(m.graph)-3),loss
        candidates=[('keep',old,None)]
        if self.past:
            u=np.array(self.past); F=features(u[:,:2]); t=u[:,2]
            candidates.append(('refit',fit(old.graph,F,t),None))
            if self.grow:
                candidates.extend((op,fit(g,F,t),None) for op,g in edits(old.graph))
        for key,m in self.bank:
            candidates.append(('recall',m,key))
        scores=[score(m) for _,m,_ in candidates]
        idx=min(range(len(scores)),key=lambda k:scores[k][0])
        if scores[idx][0]+MARGIN >= scores[0][0]: idx=0
        event,chosen,key=candidates[idx]
        # Only a deployed graph with good prospective evidence may enter memory.
        saved=None
        if self.memory and scores[0][1]<.045 and all(s[1]>1.25*scores[0][1]+MARGIN
                    for c,s in zip(candidates,scores) if c[0]=='recall'):
            self.serial+=1; saved=self.serial
            self.bank=(self.bank+[(saved,old)])[-SLOTS:]
        self.past=(self.past+self.new)[-W:]; self.new=[]
        u=np.array(self.past)
        self.model=chosen if event=='recall' else fit(chosen.graph,features(u[:,:2]),u[:,2])
        return dict(event=event,slot=key,saved=saved,loss=scores[0][1],
                    alt=scores[idx][1],graph=list(self.model.graph),
                    candidates=[dict(op=c[0],slot=c[2],graph=list(c[1].graph),cost=s[0],loss=s[1])
                                for c,s in zip(candidates,scores)])

# Each displayed site offers either an immediate fruit or a key then a sealed fruit.
# The inventory transitions are inferred from successful or failed attempts.
class Skills:
    def __init__(self): self.counts=[[0,0],[0,0]]
    def log(self,edge,ok):
        self.counts[edge][0]+=int(ok); self.counts[edge][1]+=1
    def ready(self):
        return all(n>=2 and k/n>=.75 for k,n in self.counts)

def utilities(pred,dist,sealed):
    # Per-encounter expected net energy, not energy per unit time.
    p=np.where(sealed,.90**2,1.)
    return p*(5+4*np.clip(pred,-1,1)+sealed*3.0)-dist-.65*sealed

def world(label,X,noise):
    x,z=X.T
    if label=='A': y=x*z
    elif label=='B': y=.80*np.tanh(3*x)
    elif label=='C': y=-x*z
    else: raise ValueError(label)
    return np.clip(y+noise,-1,1)

STEPS = 480

class Experiment:
    """One learner per session. A call draws one encounter, never a future one."""
    def __init__(self, seed=None):
        self.rng = np.random.default_rng(seed)
        self.brain = Learner()
        self.skills = Skills()
        self.t = 0

    def step(self):
        if self.t >= STEPS:
            raise StopIteration
        r = self.rng
        return self.observe_encounter(r.uniform(-1, 1, (4,2)), r.uniform(.2,1.4,4),
                                      r.normal(0,.035,4), r.random(2), r.random(),
                                      int(r.integers(4)))

    def observe_encounter(self, x, dist, noise, dice, coin, random_pick):
        """A deterministic transition, also used to check old experiment inputs."""
        label = 'ABAC'[self.t // 120]
        sealed = np.array([False,False,True,True])
        m, book = self.brain.model, self.skills
        f = features(x)
        scores = utilities(m.predict(f),dist,sealed)
        allowed = ~sealed | book.ready()
        explore = bool(coin < .22)
        choice = int(random_pick if explore else np.argmax(np.where(allowed,scores,-np.inf)))
        before = [c.copy() for c in book.counts]
        slots = [i for i,_ in self.brain.bank]
        outcome = world(label,x,noise)
        ok = True
        if sealed[choice]:
            ok = bool(dice[0]<.90)
            book.log(0,ok)
            if ok:
                ok = bool(dice[1]<.90)
                book.log(1,ok)
        base = float(outcome[choice])
        net = float(ok*(5+4*base+3*sealed[choice])-dist[choice]-.65*sealed[choice])
        event = self.brain.observe(x[choice],base) if ok else None
        self.t += 1
        row = dict(t=self.t,phase=label,graph=list(m.graph),w=list(m.weights),
                   feat=f[:,m.graph].tolist(),dist=dist.tolist(),scores=scores.tolist(),
                   allow=allowed.tolist(),pick=choice,explore=explore,slots=slots,edges=before,
                   y=base if ok else None,net=net,update=event,
                   learned=len(self.brain.new),samples=len(self.brain.past))
        return dict(row=row, truth=outcome.tolist())
