import unittest
from unittest.mock import patch
import numpy as np
import planner as pl
from blocks_open import fill
from blocks import design,nig_log_evidence,BIAS,leaf,penalty,canon_mul
from labdata import stream
from run import trial
from stop import allow,Stop
from validate import ARMS3,make

class Tests(unittest.TestCase):
    def test_sizes_and_partitions(self):
        for k in [(3,),(2,1),(1,1,1),(4,),(3,1),(2,2),(2,1,1),(1,1,1,1)]:
            menu=pl.groups((k,),6)
            a=[pl.materialize(p,6) for j,p in menu.items() if j!=-1]
            self.assertEqual(set.union(*a),set(fill(k,6)))
            self.assertEqual(sum(map(len,a)),len(fill(k,6)))
            for p in pl.shapes(k):
                self.assertEqual(pl.size(p,6),len(pl.bind(p,6)))
    def test_no_expansion_for_base(self):
        with patch('planner.materialize',side_effect=AssertionError('unpaid expansion')):
            trial(pl.Policy('basic',1),next(stream(40009))[0])
    def test_decision_first(self):
        data=next(stream(90123))[0]
        pol=pl.Policy('tier',3)
        saved=pol.choose
        queue=[]
        def choice(prices,state):
            k=saved(prices,state)
            if k:queue.append(pol.menu[k])
            return k
        original=pl.materialize
        def checked(parts,d):
            self.assertEqual(queue.pop(0),parts)
            return original(parts,d)
        pol.choose=choice
        with patch('planner.materialize',side_effect=checked):
            res=trial(pol,data)
        self.assertGreater(res[2][3],0)
        self.assertFalse(queue)
    def test_cost_and_timing(self):
        X,Y,_=next(stream(475102))[0]
        for k in ARMS3:
            for cap in [900,1800,3600]:
                model=pl.Player(make(k,472,pl.GIVEN),cap,6,60)
                for x,y in zip(X,Y):
                    model.step(x,y)
                    self.assertGreaterEqual(model.left,0)
                self.assertIsNone(model.pending)
                self.assertEqual(len(model.calls),9)
                self.assertEqual(model.cost['bind'],sum({9:0,0:0,1:12,2:75,3:80,4:15,-1:182}[i] for i in model.calls))
    def test_no_label_leak(self):
        X,Y,cap=next(stream(60080))[0]
        changed=Y.copy();changed[23:]+=5.
        for k in ARMS3:
            a=trial(make(k,18,pl.GIVEN),(X,Y,cap))
            b=trial(make(k,18,pl.GIVEN),(X,changed,cap))
            np.testing.assert_array_equal(a[0][:24],b[0][:24])
            self.assertEqual(a[3][:3],b[3][:3])
    def test_linear_posterior(self):
        x=np.random.default_rng(17).normal(size=(48,4))
        y=np.cos(x[:,1])
        h=pl.Head(4)
        for a,b in zip(x,y):h.update(a,b)
        _,mu,V,_=nig_log_evidence(x,y)
        np.testing.assert_allclose(h.mu,mu)
        np.testing.assert_allclose(h.V*h.b/h.a,V)
    def test_current_context(self):
        self.assertFalse(allow(48,.08,.002))
        self.assertTrue(allow(48,10.,.002))
        s=Stop('gateRandom',111,pl.GIVEN)
        data=next(stream(411))[0]
        trial(s,data)
        self.assertEqual(len(s.past),1)
        self.assertGreater(s.v,0.)
    def test_full_matches_one_pool(self):
        X,y,_=next(stream(7911))[0]
        p=pl.Player(pl.Policy('full',991),3600,6,60)
        for x,z in zip(X[:6],y[:6]):p.step(x,z)
        options=set(p.base)|set(fill((1,1,1),6))|set(fill((1,1,1,1),6))
        choices=[(BIAS,)]+[(BIAS,t) for t in options]
        ref=max(choices,key=lambda g:nig_log_evidence(design(g,X[:6]),y[:6])[0]-penalty(g,6))
        self.assertEqual(ref,p.g)
if __name__=='__main__':unittest.main()
