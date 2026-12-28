from measure import *
S=np.zeros((128,4,2,len(methods),24,4))
B=np.zeros((2,2,len(methods),24))
n=0
with gzip.open('traces.csv.gz','rt') as f:
    for r in csv.DictReader(f):
        s,c,b,d,a,start=map(lambda k:int(r[k]),'s c full d a start'.split())
        m=methods.index(r['m']);t=d//4-1
        pe,pw,ye,yw,g=map(lambda k:float(r[k]),'pe pw ye yw gain'.split())
        assert (ye,yw)[a]==g and (pe,pw)[a]==max(pe,pw)
        if s==0:B[c,b,m,t]=g
        else:
            err=[(pe-ye)**2,(pw-yw)**2]
            S[s-366000,c,b,m,t]=[g,err[c==1],max(ye,yw),d>=start+20]
        n+=1
assert n==(128*4+2)*2*len(methods)*24
print('rows',n)
I=np.random.default_rng(934).integers(128,size=(20000,128))
def interval(z):
    return np.round([z.mean(),*np.quantile(z[I].mean(1),[.0125,.9875])],6).tolist()
with open('metrics.csv','x') as f:
    w=csv.writer(f);w.writerow('feedback scenario time method energy oracle unchangedMSE meanDiff lo hi'.split())
    for b in range(2):
        print('feedback',b,'native A and E-dry',B[:,b,:,12:].mean(-1).round(3))
        for key,L in [('side',[1,2]),('normal',[0]),('both',[3])]:
            R=S[:,L,b,:,12:]
            for t in ['all','rain']:
                mask=R[:,:,:,:,3] if t=='rain' else np.ones_like(R[:,:,:,:,0])
                u=((R*mask[...,None]).sum(3)/mask.sum(3)[...,None]).mean(1)
                for j,m in enumerate(methods):
                    diff=interval(u[:,0,0]-u[:,j,0])
                    v=[b,key,t,m,*u[:,j,:2].mean(0)]
                    w.writerow([*v[:-1],u[:,j,2].mean(),v[-1] if key=='side' else '',*diff])
                    if key=='side':print(t,m,round(v[-2],4),round(v[-1],4),diff)
                if key=='side':print('oracle',u[:,0,2].mean())
