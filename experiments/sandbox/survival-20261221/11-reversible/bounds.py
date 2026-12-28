"""One-shot privileged masks on a copy of the 07 estimator, never deployed."""
import numpy as np, csv, json, gzip, time, copy, inspect
import yuan as y, models
from summary import *
from models import Plane,Online,Lean
src=inspect.getsource(Plane)
src=src.replace('class Plane(Lean):','class Masked(Lean):\n    hint=None')
src=src.replace('        a,b,c=np.unravel_index', '''        if self.hint:
            hint,ax,cut=self.hint
            if hint=='edge':
                h=int((A[:,ax]<=cut).sum())
                if h<3 or n-h<3:return
                pos=(ax+1)*(n-5)+h-3
                b,c=np.unravel_index(val[pos].argmin(),val[pos].shape)
                self.split=ax;self.cut=float(cut)
                self.left=leaf(pos+1,b);self.right=leaf(pos+1+m,c)
                return
            val[:n-5]=np.inf
            if hint=='axis':
                other=(2-ax)*(n-5)
                val[other:other+n-5]=np.inf
        a,b,c=np.unravel_index''').replace('if val[a,b,c]>=base[l]','if not self.hint and val[a,b,c]>=base[l]')
exec(src,models.__dict__)
class Five(Online):
    def __init__(self):
        super().__init__();self.h=models.RLSLinearHead(5,False)
    def observe(self,xz,target):
        x,z=xz;u=np.array([x,z,x*x,x*z,z*z])
        self.h.observe(u,u,u,target)
    def predict(self,F):
        x,z=F[:,1:3].T
        return self.h.predict(np.column_stack((x,z,x*x,x*z,z*z)),None,None)
class Periodic(Lean):
    def __init__(self):
        super().__init__('periodic');self.model=y.Model()
    def observe(self,xz,target):
        self.new.append((*xz,float(target)))
        if len(self.new)==y.B:
            data=np.array(self.new);self.new=[]
            self.model=y.fit((0,1,2,6,3,7),y.features(data[:,:2]),data[:,2])
def run(i,log):
    seed=91483001+i
    env=np.random.default_rng(seed*43)
    boundary=int(env.integers(90,151));u=env.uniform(.25,.75)
    wx,wz=env.choice([-1,1],2)*[u,1-u]
    ax=i%2;direction=(-1)**((i//2)%2);cut=np.random.default_rng(seed*83).uniform(-.35,.35)
    def answer(X):
        x,z=X.T
        return np.where(direction*(X[:,ax]-cut)>0,-1.,1.)*(wx*x+wz*z)
    class Truth(Lean):
        def predict(self,F):return answer(F[:,1:3])
        def observe(self,xz,target):pass
    def world(label,X,noise):
        x,z=X.T
        if q.t<240:val=wx*x+wz*z if q.t<boundary else .75*np.sin(np.pi*z)
        else:val=answer(X)
        stats[:]=[float(np.mean((q.brain.model.predict(y.features(X))-val)**2))]
        return np.clip(val+noise,-1,1)
    stats=[];y.world=world
    for mode in ['hybrid','time','type','axis','edge','truth','lean','five','periodic']:
        if mode in ('hybrid','lean','five','periodic'):
            q=y.Experiment(seed)
            q.brain={'hybrid':lambda:models.Masked('hybrid'),'lean':lambda:Lean('lean'),'five':Five,'periodic':Periodic}[mode]()
            for t in range(240):q.step()
            if mode=='hybrid':anchor=copy.deepcopy(q)
        else:
            q=copy.deepcopy(anchor)
            if mode=='truth':q.brain=Truth('truth')
            elif mode!='time':q.brain.hint=(mode,ax,cut)
        b=q.brain
        if mode in ['time','type','axis','edge']:
            first=b.observe
            def reset(xz,target):
                b.past=[]
                del b.observe
                return first(xz,target)
            b.observe=reset
        t0=time.process_time();L=[]
        for _ in range(120):
            info=[b.split,b.cut,len(b.past),b.changes]
            r=q.step()['row']
            L.append([r['net'],r['pick'],int(r['y'] is None),int(r['explore']),stats[0],*info])
        cpu=time.process_time()-t0
        log.write(json.dumps([seed,mode,L],allow_nan=False,separators=(',',':'))+'\n')
        U=[v[0] for v in L]
        yield dict(seed=seed,model=mode,axis=ax,cut=cut,net=sum(U),n12=sum(U[:12]),n24=sum(U[:24]),n48=sum(U[:48]),n60=sum(U[:60]),last=sum(U[60:]),life=int(np.min(24+np.cumsum(np.array(U)-5.25))>0),mse=np.mean([v[4] for v in L]),cpu=cpu,resets=b.changes-L[0][8])
if __name__=='__main__':
    out=[]
    with gzip.open(sys.argv[1]+'.jsonl.gz','xt',compresslevel=2) as f:
        for i in range(int(sys.argv[2]),int(sys.argv[3])):
            out.extend(run(i,f))
            if i%8==0:print(i,time.ctime(),flush=True)
    export(sys.argv[1],out)
