"""LEO 1541 C: finite observable quotient; deterministic, zero native inputs."""
from itertools import product
from collections import defaultdict

U = "UNKNOWN"
F = "NOT_CONTINUOUSLY_ACTIVE"
T = "CONTINUOUSLY_ACTIVE"

def project(h):
    # Stronger observation than the native endpoint stream: even grant both bits.
    # Constant identical material, residence and clocks; no interior oracle here.
    return ("X07", "epoch:2/stay:5", 10, h[0], "X07", "epoch:2/stay:5", 12, h[-1])

def endpoints(obs):
    m, r, a, x, m2, r2, b, y = obs
    if not m or not r or m != m2 or r != r2 or not a < b or x not in (0, 1) or y not in (0, 1):
        return U
    return F if 0 in (x,y) else U

def truth(h):
    return T if all(h) else F

def flips(h):
    return sum(a!=b for a,b in zip(h,h[1:]))

def run():
    worlds = defaultdict(list)
    for n in range(4):
        for h in product((0,1), repeat=n+2):
            obs = project(h)
            worlds[obs].append(h)
            assert endpoints(obs) in (U,truth(h))
    assert len(worlds)==4 and sum(map(len,worlds.values()))==60
    for obs,hist in sorted(worlds.items()):
        truths = {truth(h) for h in hist}
        expect = {T,F} if obs[3]==obs[7]==1 else {F}
        assert truths==expect and (endpoints(obs)==U)==(len(truths)>1)
        print("PAIR",str(obs[3])+str(obs[7]),"truth_classes",len(truths),"histories",len(hist),"endpoint_verdict",endpoints(obs))
    h1,h2=(1,1,1),(1,0,1)
    obs=project(h1)
    assert repr(obs).encode("ascii")==repr(project(h2)).encode("ascii")
    assert truth(h1)==T and truth(h2)==F and (flips(h1),flips(h2))==(0,2)
    assert min(flips(h) for h in worlds[obs] if truth(h)==F)==2
    print("WITNESS",h1,h2,"endpoint_bytes_equal=True truth=CONTINUOUSLY_ACTIVE/NOT_CONTINUOUSLY_ACTIVE flips=0/2")
    # Expect abstention even with an inactive endpoint if endpoints cannot be matched.
    templates=list(project((0,1)))
    for i,v in [(4,"X08"),(5,"epoch:2/stay:6"),(0,None),(3,None),(7,None),(6,10),(6,9)]:
        bad=templates.copy();bad[i]=v
        assert endpoints(bad)==U
    print("FAIL_CLOSED malformed_or_unmatched=7/7 historical=UNKNOWN seeds=0 native_runs=0")
if __name__=="__main__":
    run()
