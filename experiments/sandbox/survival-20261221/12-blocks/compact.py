"""Isolated coefficient-update candidate for the non-learning L5 gateRandom policy."""
import numpy as np
from planner import Player,design,nig_log_evidence
class Fast(Player):
    inv=None
    def refit(self,z,y):
        n=self.n
        if self.inv is None or not self.online:
            F=design(self.g,self.X[:n])
            A=F.T@F+nig_log_evidence.__defaults__[0]*np.eye(F.shape[1])
            self.w=np.linalg.solve(A,F.T@self.Y[:n])
            if self.online:self.inv=np.linalg.inv(A)
        else:
            v=self.inv@z
            u=v/(1.+z@v)
            self.w+=u*(y-z@self.w)
            self.inv-=np.outer(u,v)
    def step(self,x,y):
        if (self.n+1)%6==0 and self.n+1<self.h:
            self.inv=None
            return super().step(x,y)
        z=design(self.g,x[None,:])[0]
        pred=float(z@self.w)
        self.X[self.n]=x;self.Y[self.n]=y;self.n+=1
        self.refit(z,y)
        return pred
class IncrementalPlayer(Fast):
    online=True
    def __init__(self,policy,cap,d,horizon):
        if policy.learn:
            raise ValueError("This variant is tested without learned action heads")
        super().__init__(policy,cap,d,horizon)
