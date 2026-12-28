from statsB import *
from settled import *
def load(name):
    return np.loadtxt(name+'.csv.gz',skiprows=1,delimiter=',').reshape(256,432,-1).transpose(2,0,1)
s,t,d,e,q,y,m,coin,old,base,go,slow,oldgain,act,raw,g,rawgain,rand=load('B2')
first=act.argmax(1);u=np.arange(256)
z=(go-base)[u,first]
print('one',sum(act.sum(1)==1),'first neg/zero/pos',sum(z<0),sum(z==0),sum(z>0),'once after negative',sum((z<0)&(act.sum(1)==1)))
assert np.allclose(g,np.where(act,go,base))
assert np.allclose(base,np.maximum(e-(F-d)/20-(20-(F-d)/2)/240,np.minimum(12,e-(F-d)/20-(18-(F-d)/2)/240-1/60-.2+q))-e)
print('home A B2 checked',base.size)
s,t,d,e,q,day,dt,storm,p,b,age,h,tie,access,y,seen,no,yes,home,go=load('fruit')
assert np.all((p>=2)|(h==0))
assert np.array_equal(y,np.where(h,yes,no))
assert (yes[(p>=2)&(dt<=5)]==0).all()
mask=p>=2
L=np.load('choices.npz')
Z=np.stack([np.ones_like(q),d/12,e/12,q/6,dt/12,mask,h],2)
W=np.zeros((256,7));A=np.tile(np.eye(7),(256,1,1));Y=W.copy()
a=[];skip=[];picked=[];coef=[]
for i in range(432):
    x=Z[:,i];w=np.linalg.solve(A,Y[:,:,None])[:,:,0]
    z=np.einsum('ij,ij->i',x,w)-home[:,i]
    a.append(np.where(z==0,tie[:,i],z>0))
    skip.append(z-h[:,i]*w[:,6]);picked.append(z+(1-h[:,i])*w[:,6]);coef.append(w[:,6])
    A+=access[:,i,None,None]*x[:,:,None]*x[:,None,:]
    Y+=x*(go[:,i]*access[:,i])[:,None]
assert np.array_equal(np.array(a).T,L['absolute_common_both'])
print('C verified independent linear solves',np.size(a))
off=np.array(skip).T>0;on=np.array(picked).T>0
for lo,hi in [(2,5),(6,9),(10,12)]:
    k=mask&(dt>=lo)&(dt<=hi)
    print(lo,hi,'more/less',sum((on&~off)[k]),sum((off&~on)[k]),'mean coef',np.array(coef).T[k].mean(),'fruit diff 95%',ci(((yes-no)*k).sum(1)/k.sum(1),.025))
