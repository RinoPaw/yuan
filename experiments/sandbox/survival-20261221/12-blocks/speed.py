from blocks12 import *
import planner,inspect,csv
from planner import design,nig_log_evidence
class Fast(Player):
    inv=None
    def refit(self,z,y):
        n=self.n
        if self.inv is None or not self.online:
            F=design(self.g,self.X[:n])
            A=F.T@F+nig_log_evidence.__defaults__[0]*np.eye(F.shape[1])
            self.w=np.linalg.solve(A,F.T@self.Y[:n])
            if self.online:self.inv=np.linalg.inv(A)
        else:
            v=self.inv@z
            u=v/(1.+z@v)
            self.w+=u*(y-z@self.w)
            self.inv-=np.outer(u,v)
    def step(self,x,y):
        if (self.n+1)%6==0 and self.n+1<self.h:
            self.inv=None
            return super().step(x,y)
        z=design(self.g,x[None,:])[0]
        pred=float(z@self.w)
        self.X[self.n]=x;self.Y[self.n]=y;self.n+=1
        self.refit(z,y)
        return pred
def test(pol,data,k):
    X,Y,cap=data
    a=time.process_time_ns();b=time.perf_counter_ns()
    m=(Player if k=='old' else Fast)(pol,cap,6,60)
    m.online=k=='online'
    assert not pol.learn
    m.cost['routing']+=1
    p=[];path=[]
    for t,(x,y) in enumerate(zip(X,Y),1):
        p.append(m.step(x,y))
        if t%6==0:path.append(m.g)
    pol.finish(m)
    wall=(time.perf_counter_ns()-b)/1e6;cpu=(time.process_time_ns()-a)/1e6
    return np.array(p),(m.calls,path,m.cost),cpu,wall
modes=['old','solve','online']
with open('timing.csv','x') as f:
    out=csv.writer(f)
    out.writerow(['seed','task','mode','cpu','wall','maxerr','path','calls','cost'])
    for seed in range(354100,354112):
        lib,_=acquire(seed)
        rng=np.random.default_rng([seed,715])
        pp={k:init('warmGateRandom',seed,lib) for k in modes}
        for j,(data,_) in enumerate(stream(seed)):
            R={k:test(pp[k],data,k) for k in rng.permutation(modes).tolist()}
            ref=R['old']
            for k,(p,a,cpu,wall) in R.items():
                out.writerow([seed,j,k,cpu,wall,np.max(np.abs(p-ref[0])),int(a[1]==ref[1][1]),int(a[0]==ref[1][0]),int(a[2]==ref[1][2])])
        f.flush();print(seed,flush=True)
