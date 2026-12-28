from switch import *
from math import comb
def facts(n):
    k=np.arange(n+1)
    c=np.array([float(comb(n,int(i))) for i in k])
    strong=c*.68**k*.32**(n-k)
    weak=c*.52**k*.48**(n-k)
    return np.minimum(strong,weak).sum()/2,np.maximum(.12*strong-.20*weak,0).sum()/2
def diagnose(pre,mode):
    z=[]
    for post in ('1','3'):
        f=np.load('D3'+pre+post+'.npz')
        a=f[mode]
        paid=a[:,:,1]==3 if mode=='C' else a[:,:,0]==1
        s=f['seedX'][windows(f['cut'])]
        u=Z[s]*S[s]*V[s]*T[s]
        sampled=paid[windows(f['cut'])]
        N=sampled.cumsum(1)
        Y=((u==1)*sampled).cumsum(1)
        likelihood=Y*np.log(.68/.52)+(N-Y)*np.log(.32/.48)
        p=1/(1+np.exp(-likelihood))
        z.append(np.stack([N,np.minimum(p,1-p),np.maximum(.32*p-.20,0),likelihood],axis=-1))
    print(pre,mode,'N(weak),N(strong),err,pay(48/192),accuracy via truth(192)')
    w,x=z
    print(np.round(np.r_[w.mean(0)[[47,191],0],x.mean(0)[[47,191],0],
        ((w+x)/2).mean(0)[[47,191],1:3].flatten(),
        ((w[:,191,3]<0).mean()+(x[:,191,3]>0).mean()+.5*((w[:,191,3]==0).mean()+(x[:,191,3]==0).mean()))/2],5))
    return np.stack(z)
for n in (0,1,4,12,24,48,96,192):print(n,facts(n))
for level in (.1,.05):
    n=next(i for i in range(1,401) if facts(i)[0]<=level)
    print('threshold',level,n,facts(n-1),facts(n))
out={}
for p in ('3','1'):
    for k in ('dp','base','mix','window','C','oracle'):
        out[p+k]=diagnose(p,k)
with open('information.npz','xb') as f:np.savez_compressed(f,**out)
