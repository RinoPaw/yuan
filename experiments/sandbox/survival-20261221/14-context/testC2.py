from measure import predict,np,csv,gzip,time,resource
import ecologyC as e
names=['auto','offset','ridge','local','year','mean','lagTemp','matched']
def lags(x):
    seq=x[:, :,0]
    return [0,99]+[int(1+np.argmin([np.mean((seq[1:t-k+1]-seq[k+1:t+1])**2) for k in range(1,t)])) for t in range(2,len(x))]
def run(x,y,tie,l,m):
    H=[[0],[0]]
    xx=np.concatenate([x,np.roll(x[:,:,:1],1,axis=0)],axis=-1)
    xx[0]=0
    for t in range(1,25):
        p=[];reads=0
        for j in (0,1):
            h=H[j]
            if m in ['auto','offset','year']:
                k=12 if m=='year' else l[t]+int(m=='offset')
                if t-k in h:
                    z=y[t-k,j];reads+=1
                else:z=predict('mean',x,y,t,j,h)
            elif m in ['lagTemp','matched']:
                z=predict('local',xx if m=='lagTemp' else x,y,t,j,[i for i in h if i>=2])
            else:z=predict(m,x,y,t,j,h)
            p.append(z)
        a=int(tie[t]) if p[0]==p[1] else int(p[1]>p[0])
        yield [m,t*4,l[t],reads,*x[t].ravel(),*y[t],*p,a,y[t,a]]
        H[a].append(t)
if __name__=='__main__':
    with gzip.open('C2.csv.gz','xt',compresslevel=2) as f:
        w=csv.writer(f)
        w.writerow('s period c m d lag reads te qe tw qw ye yw pe pw a gain'.split())
        for s in range(367000,367128):
            tie=np.random.default_rng([s,41]).integers(2,size=25)
            for u in [48,int(np.random.default_rng([s,49]).choice([43,45,47,49,51,53]))]:
                for c in (1,2):
                    v=np.stack([e.plot(s,j,(c>>j)&1,u)[0] for j in (0,1)],axis=1)
                    x,y=v[:,:,:2],v[:,:,2]
                    l=lags(x)
                    for m in names:
                        w.writerows([s,u,c,*row] for row in run(x,y,tie,l,m))
    print(time.process_time(),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
