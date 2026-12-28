import bench_seconds as b
import numpy as np
from models import canon_mul
from yuan_minimal_v2 import DictOnlineBaseline
from collections import Counter
expr=('tanh',canon_mul(canon_mul(('in',3),('in',14)),('in',27)))
class Oracle(DictOnlineBaseline):
    def __init__(self,*args,**kw):
        super().__init__(*args,**kw)
        assert expr not in self.lib
        self.lib.append(expr)
    def _eval_lib(self,X):
        return np.column_stack([super()._eval_lib(X),b.eval_rule('R_d3',X)])
class Trace(b.YuanMinimalV2):
    def __init__(self,*args,**kw):
        super().__init__(*args,**kw);self.t=0;self.uses=Counter()
    def predict(self,X):
        idx=self._map_idx()
        g=self.brain.exprs if idx==0 else self.bank[idx-1][0]
        if (self.t//interval)%3!=1:
            self.uses[g]+=1
        self.t+=1
        if self.t==T:print(self.uses.most_common(3))
        return super().predict(X)
b.DictOnlineBaseline=Oracle
b.YuanMinimalV2=Trace
for T,interval,s in [(4800,300,4003),(12000,400,4004)]:
    b.run_scale_bench(32,T,interval,True,s)

