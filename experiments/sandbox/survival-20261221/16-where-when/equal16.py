from visual16 import *
names=['agree','near','ratio','margin','uniform']
def block(s,rep,w):
    d,eps,v,snap,ans=samples(s,rep)
    keep=np.sort(np.random.default_rng([s,777]).permutation(15)[5:])
    for h in (0,1):
        G=appearance([x[h:] for x in snap],15)[:,keep]
        for e in (.01,.03):
            p=(d+e*eps).cumsum(0)+v
            L=np.linalg.norm(p[15:,None]-p[None,keep],axis=-1)
            a=keep[L.argmin(1)]
            b=keep[G.argmin(1)]
            d1,d2=np.sort(L,axis=1)[:,:2].T
            same=(a==b);K=same.sum()
            select=[same]
            for score in (d1,d1/d2,d1-d2):
                mask=np.zeros(15,bool)
                mask[np.argsort(score,kind='stable')[:K]]=True
                select.append(mask)
            assert all(v.sum()==K for v in select)
            for i in range(15):
                w.writerow([s,rep,h,e,i,ans[i],a[i],b[i],d1[i],d2[i],K,*[int(mask[i]) for mask in select]])
if __name__=='__main__':
    with gzip.open('E.csv.gz','xt') as f:
        w=csv.writer(f)
        w.writerow('s rep hide noise i answer a b d1 d2 K agree near ratio margin'.split())
        for s in range(376000,376256):
            for rep in (0,1):block(s,rep,w)
        for s in range(377000,377256):
            for rep in (0,1):block(s,rep,w)
    print('CPU',time.process_time())
