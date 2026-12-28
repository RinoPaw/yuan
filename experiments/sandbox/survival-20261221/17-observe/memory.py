from statsB import *
A=np.loadtxt("fruit.csv.gz",skiprows=1,delimiter=',').reshape(256,432,-1)
s,t,d,e,q,day,dt,weather,p,b,age,taken,tie,access,y,seen,no,yes,home,go=A.transpose(2,0,1)
assert np.array_equal(y,np.where(taken,yes,no))
def roll(z,absolute,common):
    n,k,m=z.shape
    P=np.tile(np.eye(m),(n,1,1));w=np.zeros((n,m))
    hist=[]
    for i in range(k):
        x=z[:,i]
        base=home[:,i] if absolute else 0.
        pred=(x*w).sum(1)-base
        a=np.where(pred==0,tie[:,i],pred>0)
        hist.append(a)
        mask=access[:,i] if common else a
        v=(P@x[...,None])[:,:,0]
        gain=v*(mask/(1+(x*v).sum(1)))[:,None]
        w+=gain*(go[:,i]-home[:,i]-pred)[:,None]
        P-=gain[:,:,None]*v[:,None,:]
    acts=np.stack(hist,axis=1)
    return np.where(acts,go,home),acts
code=[np.ones_like(q),d/12,e/12,q/6,dt/12]
bit=(p>=2).astype(float)
extra=[[],[bit],[taken],[bit,taken],[taken]+[p==i for i in range(4)]+[(p>0)&(np.minimum(2,(b*3).astype(int))==i) for i in range(3)]]
names=['base','bit','hand','both','full']
data={}
print('home fixed shelf prior',home.mean(),go.mean(),np.where(q==0,go,home).mean())
for mode in ['net','absolute']:
    for test in ['roll','common']:
        for name,plus in zip(names,extra):
            gain,a=roll(np.stack(code+plus,axis=2),mode=='absolute',test=='common')
            data[mode+'_'+test+'_'+name]=a.astype(np.uint8)
            print(mode,test,name,round(gain.mean(),6),round(a.mean(),4),sum(a.sum(1)<5))
        def v(name):
            return data[mode+'_'+test+'_'+name].astype(float)
        for j,k in [('both','bit'),('full','both'),('both','base'),('hand','base')]:
            print(j,k,ci(((v(j)-v(k))*(go-home)).mean(1),.0125))
np.savez_compressed('choices.npz',**data)
for lo,hi in [(2,12),(2,5),(6,9),(10,12)]:
    ind=(dt>=lo)&(dt<=hi)&(bit>0)
    print(lo,hi,ind.sum(),no[ind].mean(),yes[ind].mean(),(yes[ind]>no[ind]).sum(),(yes[ind]<no[ind]).sum())
