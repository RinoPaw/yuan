from visual16 import *
def trial(s,rep,f):
    d,err,v,snap,ans=samples(s,rep)
    buried=np.random.default_rng([s,777]).permutation(15)[:5]
    for hidden in (0,1):
        G=appearance([x[hidden:] for x in snap],15)
        for e in (.01,.03):
            p=np.cumsum(d+err*e,axis=0)+v
            L=((p[15:,None,:]-p[None,:15,:])**2).sum(-1)
            for removed in (0,1):
                keep=np.setdiff1d(np.arange(15),buried) if removed else np.arange(15)
                a,b,c=[keep[np.argmin(V[:,keep],axis=1)] for V in (L,G,L+G)]
                agree=np.where(a==b,a,-1)
                for i,r in enumerate(ans):
                    f.writerow([s,rep,hidden,e,removed,i,r,int(r in keep),a[i],b[i],c[i],agree[i]])
if __name__=='__main__':
    with gzip.open('D.csv.gz','xt') as o:
        f=csv.writer(o)
        f.writerow('s repeated hidden error removed i truth known location geometry sum agree'.split())
        for s in range(376000,376256):
            for rep in (0,1):trial(s,rep,f)
    print('CPU',time.process_time())
