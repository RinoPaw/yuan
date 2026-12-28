"""Simulation analysis only. Fits consume pairs (raw cues, observed outcome)."""
import numpy as np, math
class Lean:
    graph=(0,1,2)
    weights=(0.,0.,0.)
    def __init__(self,mode):
        self.mode=mode; self.model=self;self.bank=[];self.past=[];self.new=[]
        self.terms=[(0,),(1,)]
        if mode!='raw':self.terms+=[(i,j) for i in range(2) for j in range(i,2)]
        self.split=-1;self.cut=0.;self.left=(-1,0.,0.);self.right=self.left
        self.changes=0
    def predict(self,F):
        X=F[:,1:3]
        def leaf(q):
            j,b,w=q
            if j<0:return np.full(len(F),b)
            f=self.terms[j]
            return b+w*(X[:,f[0]] if len(f)==1 else X[:,f[0]]*X[:,f[1]])
        a=leaf(self.left)
        return a if self.split<0 else np.where(X[:,self.split]<=self.cut,a,leaf(self.right))
    def observe(self,xz,target):
        self.past.append((*xz,float(target)))
        self.fit()
    def fit(self):
        A=np.asarray(self.past)
        n=len(A);self.split=-1;self.cut=0.
        if n<3:
            self.left=(-1,float(A[:,2].mean()),0.)
            self.right=self.left
            return
        x,z,y=A.T
        F=A[:,:2] if self.mode=='raw' else np.column_stack((x,z,x*x,x*z,z*z))
        d=F.shape[1];ln=math.log(n)
        cost=ln+2*math.log(d)
        order=[np.arange(n)]
        if self.mode!='time' and n>=6:order.extend([x.argsort(),z.argsort()])
        order=np.asarray(order)
        suff=np.column_stack((y,y*y,F,F*F,F*y[:,None]))
        cum=np.cumsum(suff[order],axis=1)
        total=cum[0,-1:]
        L=cum[:,2:n-3,:].reshape(-1,suff.shape[1]) if n>=6 else cum[0,:0]
        m=len(L); ns=np.tile(np.arange(3,n-2),len(order))
        N=np.concatenate(([n],ns,n-ns)).astype(float)
        C=np.concatenate((total,L,total-L))
        sy,syy=C[:,0],C[:,1]
        sx=C[:,2:2+d]
        yy=np.maximum(syy-sy*sy/N,0.)
        xx=C[:,2+d:2+2*d]-sx*sx/N[:,None]
        xy=C[:,2+2*d:]-sx*(sy/N)[:,None]
        slope=np.divide(xy,xx,out=np.zeros_like(xx),where=xx>np.finfo(float).eps*N[:,None])
        gain=xy*slope
        j=gain.argmax(axis=1)
        I=np.arange(len(N))
        err=np.column_stack((yy,np.maximum(0.,yy-gain[I,j])))
        def score(sse):return n*np.log(np.maximum(sse/n,np.finfo(float).eps))
        base=score(err[0])+[ln,ln+cost]
        k=int(base.argmin())
        def leaf(i,k):
            v=int(j[i]) if k else -1
            w=float(slope[i,v]) if k else 0.
            return (v,float((sy[i]-w*sx[i,v])/N[i]),w)
        self.left=leaf(0,k);self.right=self.left
        if not m:return
        loss=err[1:m+1,:,None]+err[m+1:,None,:]
        P=score(loss.reshape(m,4))+2*ln+2*math.log(m)+np.array([0,cost,cost,2*cost])
        a,b=divmod(int(P.argmin()),4)
        if P[a,b]>=base[k]:return
        axis=a//(n-5);pos=int(ns[a])
        if axis==0:
            self.changes+=1;self.past=self.past[pos:]
            return self.fit()
        self.split=axis-1
        l,r=order[axis,pos-1:pos+1]
        self.cut=float((A[l,self.split]+A[r,self.split])/2)
        self.left=leaf(a+1,b//2);self.right=leaf(a+1+m,b%2)
