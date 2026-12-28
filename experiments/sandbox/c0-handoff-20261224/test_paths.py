"""Logic controls on artificial event identifiers, not model trajectories."""
from trace import forward, Book
from collections import defaultdict
def book(p='G',exit=45,work=49,partner=0,product=2,prevm=39):
    h=Book.__new__(Book)
    h.T=10;h.H=100
    h.bt={1:1,2:20,3:40,4:50};h.dt={1:exit,2:80,3:70,4:100}
    h.F={1:10,2:11,3:10,4:11};h.R={1:111,2:222,3:111,4:222,8:2000}
    h.g={1:7,2:2,3:7,4:product};h.loc={1:1,2:2,3:3,4:4}
    h.ac={2:1,3:2,4:3};h.pa={2:0,3:partner,4:0}
    h.mt={2:19,3:prevm,4:work};h.mat={2:8,3:8,4:8} if p=='G' else {2:1,3:2,4:3}
    h.parents={'G':h.ac,'M':h.mat};h.post=[2,3,4];h.new=set();h.acts={}
    h.children={p:defaultdict(list) for p in 'GM'}
    for c in h.post:
        for r in 'GM':
            if h.work(r,c)>=h.T:h.children[r][h.parents[r][c]].append(c)
    return h
def run():
    def test(p='G',**args):
        return forward(book(p,**args),p*3)[0]
    x=test();assert x['complete']==x['same_type']==1
    assert test(exit=100)['complete']==0
    assert test(exit=71)['exit_later_deadfirst']==1
    assert test(exit=53)['complete']==0
    assert test(exit=35)['gap_complete']==1 and not test(exit=35)['complete']
    assert test(work=41)['complete']==1 and test(work=41)['fresh']==0
    assert test(partner=1)['detached']==0
    assert test(product=3)['complete']==0
    assert test('M')['complete']==1
    assert test('M',work=44)['complete']==0
    assert test('M',work=45)['complete']==0
    assert test('M',product=3)['complete']==1
    assert test('M',product=5)['complete']==0
    h=book();h.F[2]=h.F[1];assert forward(h,'GGG')[0]['return_F']==0
    h=book();h.R[4]=h.R[3];assert forward(h,'GGG')[0]['noncopy']==0
    print('15 handoff and timing control cases passed.')
if __name__=='__main__':run()
