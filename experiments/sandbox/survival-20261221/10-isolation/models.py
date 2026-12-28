"""Closed-form two-input specialization; only visible cues used."""
import math,numpy as np
from lean import Lean
from baselines import RLSLinearHead
import yuan as y
class Online(Lean):
    def __init__(self):
        super().__init__('rls')
        self.h=RLSLinearHead(10,False)
    def observe(self,xz,target):
        self.h.observe(y.features(np.array(xz)[None,:])[0,1:],np.zeros(10),np.zeros(10),target)
    def predict(self,F):
        return self.h.predict(F[:,1:],None,None)
class Plane(Lean):
    def predict(self,F):
        def val(p):
            return p[1]+F[:,1:3]@p[2:4]+(F[:,p[0]]*F[:,p[4]]*p[5] if p[0]>0 else 0.)
        if not self.past:return np.zeros(len(F))
        a=val(self.left)
        return a if self.split<0 else np.where(F[:,1+self.split]<=self.cut,a,val(self.right))
    def fit(self):
        A=np.array(self.past)
        n=len(A);self.split=-1;self.cut=0.
        self.left=self.right=(-1,float(A[:,2].mean()),0.,0.,-1,0.)
        if n<3:return
        X=A[:,:2];x,z,t=A.T
        ln=math.log(n);hy=self.mode=='hybrid'
        order=np.array([np.arange(n),x.argsort(),z.argsort()])
        i,j=np.triu_indices(2)
        F=np.column_stack((X,X[:,i]*X[:,j])) if hy else X
        d=F.shape[1]
        data=np.column_stack((t,t*t,F,F*F,F*t[:,None],x*z))
        C=np.cumsum(data[order],axis=1)
        total=C[0,-1:]
        lo=C[:,2:n-3].reshape(-1,data.shape[1]) if n>=6 else C[0,:0]
        m=len(lo);N0=np.tile(np.arange(3,n-2),3)
        N=np.r_[n,N0,n-N0].astype(float)
        S=np.concatenate((total,lo,total-lo))
        avg=S[:,0]/N
        xf=S[:,2:2+d]
        xx=S[:,2+d:2+2*d]-xf*xf/N[:,None]
        xt=S[:,2+2*d:2+3*d]-xf*avg[:,None]
        yy=np.maximum(0.,S[:,1]-S[:,0]*avg)
        xz=S[:,-1]-xf[:,0]*xf[:,1]/N
        det=xx[:,0]*xx[:,1]-xz*xz
        good=(det>np.finfo(float).eps*N*N)&(N>3)
        div=np.where(good,det,1.)
        u=(xx[:,1]*xt[:,0]-xz*xt[:,1])/div
        v=(xx[:,0]*xt[:,1]-xz*xt[:,0])/div
        E=[yy,np.where(good,np.maximum(0.,yy-u*xt[:,0]-v*xt[:,1]),np.inf)]
        pc=[ln,3*ln]
        if hy:
            w=np.divide(xt,xx,out=np.zeros_like(xt),where=xx>np.finfo(float).eps*N[:,None])
            gains=w*xt
            q=gains.argmax(axis=1)
            E.append(np.maximum(0.,yy-gains.max(axis=1)))
            pc.append(2*ln+2*math.log(d))
        err=np.column_stack(E);pen=np.array(pc)
        def leaf(a,k):
            if k==0:return (-1,float(avg[a]),0.,0.,-1,0.)
            if k==1:
                b=avg[a]-(u[a]*xf[a,0]+v[a]*xf[a,1])/N[a]
                return (0,float(b),float(u[a]),float(v[a]),0,0.)
            l=int(q[a]);h=float(w[a,l]);b=float(avg[a]-h*xf[a,l]/N[a])
            if l<2:return (0,b,h if l==0 else 0.,h if l==1 else 0.,0,0.)
            return (int(i[l-2])+1,b,0.,0.,int(j[l-2])+1,h)
        def score(z):return n*np.log(np.maximum(z/n,np.finfo(float).eps))
        base=score(err[0])+pen
        l=int(base.argmin())
        self.left=self.right=leaf(0,l)
        if not m:return
        val=score(err[1:m+1,:,None]+err[m+1:,None,:])+pen[:,None]+pen[None,:]+2*math.log(m)
        a,b,c=np.unravel_index(val.argmin(),val.shape)
        if val[a,b,c]>=base[l]:return
        axis=int(a)//(n-5);pos=int(N0[a])
        if axis==0:
            self.changes+=1;self.past=self.past[pos:]
            return self.fit()
        self.split=axis-1
        left,right=order[axis,pos-1:pos+1]
        self.cut=float((A[left,self.split]+A[right,self.split])/2)
        self.left=leaf(a+1,b);self.right=leaf(a+1+m,c)

