import unittest
from blocks_open import make_next,open_library
from blocks import *
from experiment import stream
from mixed import target

class TestBlocks(unittest.TestCase):
    def test_slots(self):
        self.assertEqual(abstract(product((1,1,4))),abstract(product((2,7,7))))
        self.assertNotEqual(abstract(product((1,1,4))),abstract(product((1,2,4))))
        self.assertEqual(extract([BIAS,leaf(2),product((1,1))]),())
        self.assertEqual(len(bind((2,1),8)),56)
        offers=open_library(((2,1),),8)
        self.assertEqual(len(offers),64)
        self.assertIn(product((4,4,4)),offers)
        self.assertNotIn(product((4,5,6)),offers)

    def test_no_transfer_of_data_or_weights(self):
        src=Builder(8)
        X,y,z,t=stream(333000,0,True)
        for x,w in zip(X,z):src.observe(x,w)
        dst=make_next(src)
        self.assertEqual(dst.g,(BIAS,))
        self.assertEqual(len(dst.x),0)
        self.assertEqual(dst.predict(X[0]),0.)
        self.assertEqual(len(dst.offers),64)
        X,y,z,t=target(333000,4)
        for x,w in zip(X,z):dst.observe(x,w)
        self.assertEqual(set(dst.g[1:]),set(t))
        self.assertEqual(len(src.x),120)

    def test_search_agrees_with_direct_scoring(self):
        # Check the vectorized single-column Schur update by evaluating each model.
        for seed in range(8):
            rng=np.random.default_rng(seed)
            X=rng.normal(size=(24,4))
            y=X[:,1]*X[:,2]**2-X[:,0]+rng.normal(size=24)*.1
            m=Builder(4,open_library(((2,1),),4))
            m.g=(BIAS,leaf(0),product((1,2)))
            candidates=set(m.base+m.offers)
            for term in m.g[1:]:
                candidates.update(canon_mul(term,leaf(j)) for j in range(4))
            candidates-=set(m.g)
            gs=[]
            for j in range(len(m.g)):
                g=m.g if not j else m.g[:j]+m.g[j+1:]
                gs.append(g)
                gs.extend(g+(e,) for e in candidates)
            score=lambda g:nig_log_evidence(design(g,X),y)[0]-penalty(g,4)
            m.search(X,y)
            self.assertAlmostEqual(score(m.g),max(map(score,gs)),places=8)

    def test_no_cubic_base(self):
        m=Builder(8)
        self.assertTrue(all(len(factors(e))<=2 for e in m.base))

if __name__=='__main__':unittest.main()
