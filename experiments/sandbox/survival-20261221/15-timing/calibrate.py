from timing import *
from functools import lru_cache
M=['ridge','direct','original','half','shared','local','trust']
def play(s,u,c,w):
    x,y,z,l,tie=world(s,u,c)
    @lru_cache(None)
    def fit(t,j,h):
        return predict('ridge',x,y,t,j,h)
    for name in M:
        H=[(0,),(0,)]
        N=[0.,0.];D=[0.,0.]
        for t in range(1,25):
            k=t-l[t]
            base=[fit(t,j,H[j]) for j in (0,1)]
            mem=[y[k,j] if k in H[j] else None for j in (0,1)]
            diff=[v-base[j] if v is not None else 0. for j,v in enumerate(mem)]
            init=float(name=='trust')
            def alpha(j):
                return min(1.,max(0.,N[j]/D[j])) if D[j]>0 else init
            wt=[alpha(j if name=='local' else 0) for j in (0,1)]
            def blend(wts):
                return [mem[j] if wts[j]==1. and mem[j] is not None else base[j]+wts[j]*diff[j] for j in (0,1)]
            direct=[m if m is not None else base[j] for j,m in enumerate(mem)]
            mid=blend([.5,.5])
            mixed=blend(wt)
            p=mixed
            if name=='ridge':p=base
            elif name=='direct':p=direct
            elif name=='half':p=mid
            elif name=='original':
                p=[m if m is not None else predict('mean',x,y,t,j,H[j]) for j,m in enumerate(mem)]
            a=vote(p,tie[t]);r=y[t,a]
            extra=[vote(v,tie[t]) for v in (mixed,direct,mid)]
            w.writerow([s,u,c,name,4*t,l[t],tie[t],*y[t],*base,*[-1 if z is None else z for z in mem],*wt,*p,a,r,*extra])
            i=a if name=='local' else 0
            N[i]+=diff[a]*(r-base[a])
            D[i]+=diff[a]**2
            H[a]+= (t,)

U=[43,44,45,47,48,49,51,52,53]
if __name__=='__main__':
    with gzip.open('B.csv.gz','xt',compresslevel=1) as f:
        w=csv.writer(f)
        w.writerow('seed u c method day lag coin ye yw be bw me mw ae aw pe pw action gain mixed direct half'.split())
        for s in range(370000,370128):
            for u in U:
                for c in [1,2]:play(s,u,c,w)
            if (s-370000)%16==15:print(s,time.process_time(),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
