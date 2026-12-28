from ecology import *
import csv,gzip,time,resource
methods=['local','joint','last','mean','ridge','year','clear']
def predict(m,x,y,t,j,h):
    if m=='year':
        if t-12 in h:return y[t-12,j]
        m='mean'
    h=[i for i in h if i>0 and (m!='clear' or t<12 or i>=12)]
    if not h:return 0.
    if m=='last':return y[h[-1],j]
    z=y[h,j]
    if m=='mean':return z.mean()
    v=x if m=='joint' else x[:,j:j+1]
    U=v[h].reshape(len(h),-1);a=v[t].ravel()
    scale=np.ptp(U,axis=0);scale[scale==0]=1
    if m=='ridge':
        u=U.mean(0);V=(U-u)/scale
        w=np.linalg.solve(V.T@V+np.eye(2),V.T@(z-z.mean()))
        return np.clip(z.mean()+((a-u)/scale)@w,0.,6.)
    dist=np.sum(((U-a)/scale)**2,axis=1)
    return z[-1-np.argmin(dist[::-1])]
def play(x,y,s,c,full,m,tie,start):
    h=[[0],[0]]
    for t in range(1,25):
        p=[predict(m,x,y,t,j,h[j]) for j in range(2)]
        a=int(tie[t]) if p[0]==p[1] else int(p[1]>p[0])
        yield [s,c,full,m,t*4,start,*x[t].ravel(),*y[t],*p,a,y[t,a]]
        for j in range(2):
            if full or j==a:h[j].append(t)
if __name__=='__main__':
    with gzip.open('traces.csv.gz','xt',compresslevel=2) as f, gzip.open('plots.csv.gz','xt') as g:
        w=csv.writer(f);q=csv.writer(g)
        w.writerow('s c full m d start te qe tw qw ye yw pe pw a gain'.split())
        q.writerow('s j dry d S M Q g1 b1 a1 g2 b2 a2'.split())
        for s in [0,*range(366000,366128)]:
            start=weather(s)[2]
            tie=np.random.default_rng([s,41]).integers(2,size=25)
            plots={}
            for j in (0,1):
                for dry in (0,1):
                    plots[j,dry],dd=plot(s,j,dry)
                    if not dry:base=dd
                    else:assert np.array_equal(base[:start],dd[:start])
                    for d,r in enumerate(dd):q.writerow([s,j,dry,d,*r])
            for c in ([0,1] if not s else range(4)):
                v=np.stack([plots[j,(c>>j)&1] for j in (0,1)],axis=1)
                for full in [0,1]:
                    for m in methods:
                        w.writerows(play(v[:,:,:2],v[:,:,2],s,c,full,m,tie,start))
    print(time.process_time(),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
