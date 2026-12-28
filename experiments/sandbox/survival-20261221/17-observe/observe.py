from settled import *
import gzip,time,resource
class Learn:
    def __init__(self,n):
        self.P=np.tile(np.eye(n),(2,1,1))
        self.w=np.zeros((2,n))
    def take(self,z,coin):
        a,b=self.w@z
        return int(coin if a==b else b>a)
    def update(self,a,z,y):
        v=self.P[a]@z
        k=v/(1+z@v)
        self.w[a]+=k*(y-self.w[a]@z)
        self.P[a]-=np.outer(k,v)
def grade(y):return 0 if y<=0 else 1 if y<2 else 3 if y<4 else 5
def feature(x):
    return np.array([1.,x[0]/12,x[1]/12,x[2]/6])
def run(s):
    r=np.random.default_rng(s)
    n=432
    obs=[states[i] for i in r.integers(36,size=n)]
    fruit=r.uniform(0,6,n)*(r.random(n)<.5)
    coin=r.integers(2,size=n)
    agents=[Learn(4),Learn(4)]
    rows=[]
    for t,(x,y) in enumerate(zip(obs,fruit)):
        z=feature(x)
        act,late=[g.take(z,coin[t]) for g in agents]
        m=grade(y);base=home(x,x[0])
        go=branch(x,y,3.,m);slow=branch(x,y,1.5,m)
        gain=go if act else base
        gain2=slow if late else base
        agents[0].update(act,z,gain)
        agents[1].update(late,z,gain2)
        consumes=int(x[2]>0 and (not act or m==0 or tree(x,m)<=home(x,3.)))
        rows.append([s,t,*x,y,m,coin[t],act,late,base,go,slow,gain,gain2,consumes])
    rand=r.permutation([v[8] for v in rows])
    return [a+[b] for a,b in zip(rows,rand)]
if __name__=='__main__':
    with gzip.open('B.csv.gz','xt',compresslevel=2) as f:
        w=csv.writer(f)
        w.writerow('s t d e q y cue tie act late home go slow gain gain2 consume random'.split())
        for s in range(378000,378256):w.writerows(run(s))
    print(time.process_time(),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
