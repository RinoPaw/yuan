import unittest
from run import run_seed,task,Online,Shelf,Entry,stream,score_columns,design,penalty,BIAS,nig_log_evidence,fill
from blocks import degree,product
import numpy as np

class Audit(unittest.TestCase):
    def model(self):
        s=Shelf('credit',7)
        s.book={(2,1):Entry()}
        return Online(6,s,12000)
    def test_open(self):
        self.assertEqual(len(fill((2,1),6)),36)
        self.assertTrue(set(fill((3,),6)) < set(fill((2,1),6)) < set(fill((1,1,1),6)))
        self.assertEqual(set(fill((1,1,1),6)),set(degree(6,3)))
    def test_evidence(self):
        rng=np.random.default_rng(500)
        X=rng.normal(size=(24,6));y=X[:,1]**2*X[:,3]+rng.normal(size=24)*.04
        opts=degree(6,3)
        sub=(BIAS,product((0,)),product((1,3)))
        _,s=score_columns(sub,X,y,design(opts,X),np.array([penalty((o,),6) for o in opts]),6)
        ref=[nig_log_evidence(design(sub+(o,),X),y)[0]-penalty(sub+(o,),6) for o in opts]
        np.testing.assert_allclose(s,ref,atol=1e-7,rtol=1e-9)
    def test_deleted_runner_up_and_gain(self):
        m=self.model()
        X=np.random.default_rng(17).uniform(-1,1,(30,6))
        y=X[:,2]**2*X[:,1]
        m.x=list(X[:23]);m.y=list(y[:23])
        m.feedback(X[23],y[23])
        self.assertEqual(m.g,(BIAS,product((1,2,2))))
        base=Online(6,Shelf('empty',1))
        base.check(X[:24],y[:24])
        k,alt,wa,log,g,w=m.pending
        self.assertEqual(alt,base.g)
        self.assertEqual(m.shelf.book[k].gain,0.)
        diff=((design(alt,X[24:])@wa-y[24:])**2-(design(g,X[24:])@w-y[24:])**2).sum()
        for i in range(24,30):m.feedback(X[i],y[i])
        self.assertAlmostEqual(m.shelf.book[k].gain,diff)
        self.assertGreater(diff,0)
    def test_overlap_and_no_double_credit(self):
        s=self.model().shelf
        s.book[(1,1,1)]=Entry()
        m=Online(6,s)
        X=np.random.default_rng(17).uniform(-1,1,(24,6))
        y=X[:,2]**2*X[:,1]
        m.check(X,y)
        self.assertEqual(m.g,(BIAS,product((1,2,2))))
        self.assertFalse(m.calls)
    def test_causality(self):
        (X,y),_=next(stream(998877))
        changed=y.copy(); changed[29:]+=3.
        p,_=task(self.model().shelf,(X,y),3600)
        q,_=task(self.model().shelf,(X,changed),3600)
        np.testing.assert_array_equal(p[:30],q[:30])
        self.assertTrue(np.any(p[30:]!=q[30:]))
    def test_order_and_budget(self):
        from replicate import Probe,ARMS
        def sample(arms):
            r=run_seed(998878,900,arms,Probe)
            for t in r['tasks']:
                for k,v in t['arms'].items():
                    del v['ms']
                    self.assertLessEqual(v['work'],900)
            return r
        self.assertEqual(sample(ARMS),sample(ARMS[::-1]))
if __name__=='__main__':unittest.main()
