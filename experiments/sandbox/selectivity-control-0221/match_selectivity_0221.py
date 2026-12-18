"""ORCH-20261219-0221: exact four-state feasibility; no RNG, tickets or imports of S2."""
from fractions import Fraction as F
from math import log, prod


NAMES = ("P", "P+F", "A+W", "A")
INV = ((0,0,0), (1,0,0), (0,1,1), (0,0,1))  # local (F,W,A)
EDGES = ((0,1,(1,0,0,0)), (1,2,(0,0,1,0)), (2,3,(0,-1,0,0)), (3,0,(0,0,0,1)))
BASE_J, CAP, MAX_CLOCK = F(3,34), F(1,9), F(34,27)
EPS = 1e-12


def require(cond, msg):
    if not cond:
        raise ValueError(msg)


def stationary(q):
    eq = [[q[i][j] for i in range(4)] + [F(0)] for j in range(3)] + [[F(1)]*5]
    for col in range(4):
        row = next((i for i in range(col,4) if eq[i][col]), None)
        require(row is not None, "singular stationary system")
        eq[col], eq[row] = eq[row], eq[col]
        div = eq[col][col]
        eq[col] = [x/div for x in eq[col]]
        for i in range(4):
            if i != col:
                x = eq[i][col]
                eq[i] = [u-x*v for u,v in zip(eq[i],eq[col])]
    return tuple(r[-1] for r in eq)


def ledger(e):
    bf,bw,k,h = e
    return (bf-k,bw+k,k-h)


def obs(z=4, a=1, whole=1, thermal=True):
    require(z>0 and a>0 and whole>0, "illegal rate")
    rates = [(F(u)*whole,F(v)*whole) for u,v in ((z,1),(a,a),(1,1),(1,1) if thermal else (0,0))]
    q = [[F(0)]*4 for _ in range(4)]
    for (i,j,_),(kf,kr) in zip(EDGES,rates):
        q[i][j],q[j][i] = kf,kr
    for i in range(4):
        q[i][i] = -sum(q[i])
    p = stationary(q)
    residual = max(abs(sum(p[i]*q[i][j] for i in range(4))) for j in range(4))
    require(residual==0 and sum(p)==1 and min(p)>0, "stationarity/normalization")
    jflow, ratios, feed, reverse_count = [], [], [F(0),F(0)], 0
    mu = (log(z),0.0)
    for (i,j,e),(kf,kr) in zip(EDGES,rates):
        require((kf>0)==(kr>0), "non-reciprocal edge")
        net=p[i]*kf-p[j]*kr
        jflow.append(net)
        if not kf:
            continue
        rev=tuple(-t for t in e)
        require(tuple(v-u for u,v in zip(INV[i],INV[j]))==ledger(e)
                and tuple(v-u for u,v in zip(INV[j],INV[i]))==ledger(rev)
                and all(u+v==0 for u,v in zip(e,rev)), "reverse material")
        reverse_count+=1
        rr=kf/kr
        require(abs(log(float(rr))-sum(x*y for x,y in zip(mu,e[:2])))<=EPS, "local affinity")
        ratios.append(rr)
        for b in range(2):
            feed[b]+=net*e[b]
    expect=F(whole*(z-1),1)/(4*(3+1/F(a))+(z-1)*(5+1/F(a))) if thermal else F(0)
    require(all(j==expect for j in jflow) and feed==[expect,-expect], "current or external balance")
    require(reverse_count==(4 if thermal else 3), "wrong inverse coverage")
    aff=work=None
    power=sum(x*float(y) for x,y in zip(mu,feed))
    if thermal:
        require(prod(ratios)==z, "cycle ratio")
        aff=sum(log(float(q)) for q in ratios)
        cycle=tuple(sum(row[2][i] for row in EDGES) for i in range(4))
        work=sum(x*y for x,y in zip(mu,cycle[:2]))
        require(cycle[:2]==(1,-1) and ledger(cycle)==(0,0,0) and abs(aff-work)<=EPS, "cycle work")
    else:
        require(power==0, "work without ring")
    return dict(p=p,J=expect,active=p[2]+p[3],residual=residual,norm=sum(p),inverse=reverse_count,
                affinity=aff,work=work,power=power,feed=rates[0])


def match(whole):
    target=BASE_J*whole
    # For fixed non-fuel edges, J(a)=3/(27+7/a), strictly below CAP for every finite a>0.
    denom=3/target-27
    if denom<=0:
        return None
    return 7/denom


def line(prefix,d):
    print(prefix, f"p={','.join(map(str,d['p']))} J={d['J']} active={d['active']} "
          f"residual={d['residual']} sum={d['norm']} inverse={d['inverse']}/{d['inverse']} "
          f"affinity={d['affinity']} bath_work={d['work']} bath_power={d['power']} "
          f"feed={d['feed'][0]}/{d['feed'][1]}")


def main():
    print(f"FIXED_GRAPH DRIVE z=4 Jsel=3/(27+7/a) finite_positive_a_upper_exclusive={CAP} "
          f"global_multiplier_upper_exclusive={MAX_CLOCK}")
    separated=0
    for c in (1,2,3):
        global_arm=obs(whole=c)
        line(f"GLOBAL c={c}",global_arm)
        fitted=match(c)
        if fitted is None:
            require(global_arm["J"]>=CAP, "bad nonmatch certificate")
            print(f"MATCH c={c} NO_FINITE_POSITIVE_a target={global_arm['J']} "
                  f"gap_above_sup={global_arm['J']-CAP} selective_active=NA match_residual=NA")
            continue
        selective=obs(a=fitted)
        line(f"SELECTIVE c={c} a={fitted}",selective)
        residual=abs(global_arm["J"]-selective["J"])
        difference=abs(global_arm["active"]-selective["active"])
        require(float(residual)<=EPS, "current mismatch")
        separated+=float(difference)>1e-6
        print(f"MATCH c={c} a={fitted} residual={residual} active_difference={difference}")
    line("UNMATCHED_SELECTIVE a=3",obs(a=3))
    for z,a,thermal in ((1,1,True),(1,3,True),(4,1,False),(4,3,False)):
        line(f"CONTROL z={z} a={a} thermal={int(thermal)}",obs(z=z,a=a,thermal=thermal))
    print(f"RESULT nontrivial_separating_matches={separated} precheck=STOP grid_fixed=1 new_tickets=0 seeds_used=0")


if __name__=="__main__":
    main()
