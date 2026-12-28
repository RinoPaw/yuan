from testC2 import *
def probe(x,y,tie):
    H=[[0],[0]]
    l=lags(x)
    for t in range(1,25):
        r=[predict('ridge',x,y,t,j,H[j]) for j in (0,1)]
        def vote(p):
            return int(tie[t]) if p[0]==p[1] else int(p[1]>p[0])
        a=vote(r)
        row=[4*t,l[t],*y[t],a,y[t,a]]
        for k in (l[t],l[t]+1):
            p=[y[t-k,j] if t-k in H[j] else predict('mean',x,y,t,j,H[j]) for j in (0,1)]
            z=vote(p)
            row.extend([z,y[t,z]])
        yield row
        H[a].append(t)
U=[43,44,45,47,48,49,51,52,53]
M=np.zeros((128,9,2,11,3))
with gzip.open('D.csv.gz','xt') as f:
    w=csv.writer(f)
    w.writerow('s u c d lag ye yw a gain auto autoGain offset offGain'.split())
    for i,s in enumerate(range(368000,368128)):
        tie=np.random.default_rng([s,41]).integers(2,size=25)
        for j,u in enumerate(U):
            for c in (1,2):
                v=np.stack([e.plot(s,k,(c>>k)&1,u)[0] for k in (0,1)],axis=1)
                for row in probe(v[:,:,:2],v[:,:,2],tie):
                    w.writerow([s,u,c,*row])
                    if row[0]>=56:M[i,j,c-1,row[0]//4-14]=row[5::2]
I=np.random.default_rng(989).integers(128,size=(20000,128))
def ci(z):return np.round([z.mean(),*np.quantile(z[I].mean(1),[.025,.975])],6)
V=M.mean((2,3))
for j,u in enumerate(U):print(u,V[:,j].mean(0).round(4),ci(V[:,j,1]-V[:,j,0]))
ix=np.array(U)%4==0
for q in (ix,~ix):
    m=V[:,q].mean(1)
    print('aligned',bool(q[1]),m.mean(0),ci(m[:,1]-m[:,0]),ci(m[:,1]-m[:,2]))
g=V[:,:,1]-V[:,:,0]
print('difference',ci(g[:,ix].mean(1)-g[:,~ix].mean(1)))
print('CPU and RSS',time.process_time(),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
