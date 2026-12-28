"""Each row is one independent, non-interacting learner. No phase, world or time arguments."""
import numpy as np
CAP=36
METHODS=['base','last','joint','shared','shuffle','learn','raw','quad']
def design(x,quad):
 f=np.concatenate((np.ones(x.shape[:-1]+(1,)),x),axis=-1)
 if not quad:return f
 i,j=np.triu_indices(x.shape[-1])
 return np.concatenate((f,x[...,i]*x[...,j]),axis=-1)
def solve(z,y):
 # zeros in unused rows contribute nothing
 xt=z.transpose(0,2,1)
 return np.linalg.solve(xt@z+np.eye(z.shape[-1]),xt@y[:,:,None])
class Readout:
 def __init__(self,method,n,d):
  assert method in METHODS
  self.method=method
  self.x=np.zeros((n,CAP,d));self.y=np.zeros((n,CAP));self.seen=np.zeros(n,dtype=int)
  self.n=n;self.ix=np.arange(n)
  self.use=method not in ('base','raw','quad')
  width=d+1 if method in ('shuffle','learn') else 1
  self.z=np.zeros((n,CAP,width));self.r=np.zeros((n,CAP))
 def cut(self,examples,rules):
  if examples:
   self.x.fill(0);self.y.fill(0);self.seen.fill(0)
  if rules:self.z.fill(0);self.r.fill(0)
 def predict(self,q,random_keys=None):
  """q has shape (independent streams, candidate count, input dimension)."""
  mask=np.arange(CAP)[None,:]<self.seen[:,None]
  if self.method=='raw':
   b=np.zeros(q.shape[:2])
  else:
   poly=self.method=='quad'
   D=design(self.x,poly)*mask[:,:,None]
   b=(design(q,poly)@solve(D,self.y))[:,:,0].clip(-1,1)
  z=None;w=None
  if self.method in ('base','quad'):
   p=b
  else:
   if self.method=='last':
    raw=np.broadcast_to(self.y[:,0,None,None],(*b.shape,1))
   else:
    dif=(q[:,:,None,:]-self.x[:,None,:,:])**2
    dif=np.where(mask[:,None,:,None],dif,np.inf)
    joint=np.argmin(dif.sum(axis=3),axis=2)[:,:,None]
    idx=joint if self.method in ('joint','raw') else np.concatenate((joint,np.argmin(dif,axis=2)),axis=2)
    if self.method=='shuffle':
     # Same shuffled key-to-feedback mapping across all candidates and channels.
     perm=np.argsort(np.where(mask,random_keys,np.inf),axis=1)
     idx=perm[self.ix[:,None,None],idx]
    raw=self.y[self.ix[:,None,None],idx]
    if self.method=='shared':raw=raw.mean(axis=-1,keepdims=True)
   z=np.where((self.seen>0)[:,None,None],raw-b[:,:,None],0.)
   if self.method=='raw':p=b+z[:,:,0]
   else:
    w=solve(self.z,self.r)
    p=(b+(z@w)[:,:,0]).clip(-1,1)
  self.pending=(q,b,z)
  return p,w
 def observe(self,action,obs):
  """Only one observation per active row. NaN denotes absent feedback."""
  q,b,z=self.pending
  use=np.flatnonzero(np.isfinite(obs))
  if not len(use):return
  c=action[use];v=obs[use]
  self.x[use,1:]=self.x[use,:-1];self.y[use,1:]=self.y[use,:-1]
  self.x[use,0]=q[use,c];self.y[use,0]=v
  self.seen[use]=np.minimum(CAP,self.seen[use]+1)
  if self.use:
   self.z[use,1:]=self.z[use,:-1];self.r[use,1:]=self.r[use,:-1]
   self.z[use,0]=z[use,c];self.r[use,0]=v-b[use,c]
def keys(method,rng,n,repeat):
 return np.repeat(rng.random((n//repeat,CAP)),repeat,axis=0) if method=='shuffle' else None
