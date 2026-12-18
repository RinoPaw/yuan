"""Deterministic exact same-current curve for the fixed 0111 four-state graph."""
from fractions import Fraction as F
from math import log, prod


STATES = ("P", "P+F", "A+W", "A")
INV = ((0, 0, 0), (1, 0, 0), (0, 1, 1), (0, 0, 1))
# Each directed record is (bath F input, bath W input, fuel activation, thermal loss).
KEY = ((0, 1, (1, 0, 0, 0)), (1, 2, (0, 0, 1, 0)),
       (2, 3, (0, -1, 0, 0)), (3, 0, (0, 0, 0, 1)))
BASE, SUP = F(3, 34), F(1, 9)
CMAX = SUP / BASE
PTS = (("near1", 1 + F(1, 10**6)), ("midpoint", (1 + CMAX)/2),
       ("1pct_inside", F(99, 100)*CMAX), ("0.5pct_inside", F(199, 200)*CMAX))


def require(ok, why):
    if not ok:
        raise ValueError(why)


def det3(m):
    a,b,c = m
    return a[0]*(b[1]*c[2]-b[2]*c[1]) - a[1]*(b[0]*c[2]-b[2]*c[0]) + a[2]*(b[0]*c[1]-b[1]*c[0])


def cofactors(q):
    # Rational matrix-tree cofactors of -Q; original 0111 uses rational Gaussian elimination.
    v = [det3([[-q[i][j] for j in range(4) if j != n] for i in range(4) if i != n])
         for n in range(4)]
    require(all(x>0 for x in v), "irreducible finite generator expected")
    return tuple(x/sum(v) for x in v)


def balance_event(e):
    f,w,k,h = e
    return f-k,w+k,k-h


def check_event(i,j,e):
    delta = tuple(y-x for x,y in zip(INV[i],INV[j]))
    backward = tuple(-v for v in e)
    require(balance_event(e)==delta and balance_event(backward)==tuple(-x for x in delta)
            and all(a+b==0 for a,b in zip(e,backward)), "irreversible material record")


def measure(a=F(1),c=F(1),z=4,heat=True):
    a,c=F(a),F(c)
    require(a>0 and c>0 and z>0, "nonpositive rate")
    rates=[(c*x,c*y) for x,y in ((z,1),(a,a),(1,1),(1,1) if heat else (0,0))]
    Q=[[F(0)]*4 for _ in range(4)]
    for (i,j,_),(u,v) in zip(KEY,rates):
        Q[i][j],Q[j][i]=u,v
    for i,r in enumerate(Q):
        r[i]=-sum(r)
    p=cofactors(Q)
    residual=max(abs(sum(p[i]*Q[i][j] for i in range(4))) for j in range(4))
    want=c*(z-1)/(4*(3+1/a)+(z-1)*(5+1/a)) if heat else F(0)
    flux=[]
    ratio=F(1)
    work=entropy=0.0
    bath=[F(0),F(0)]
    material=0
    for (i,j,e),(u,v) in zip(KEY,rates):
        flow=p[i]*u-p[j]*v
        if u==v==0:
            require(flow==0, "removed edge carries current")
            continue
        require(u>0 and v>0, "missing reverse")
        flux.append(flow)
        check_event(i,j,e)
        material+=1
        rr=u/v
        require(abs(log(float(rr))-e[0]*log(z))<=1e-12,"local work")
        ratio*=rr
        entropy+=float(flow)*log(float(rr))
        for k in range(2): bath[k]+=e[k]*flow
        work+=e[0]*log(z)
    power=float(bath[0])*log(z)
    require(residual==0 and sum(p)==1 and all(j==want for j in flux), "stationarity/current")
    require(bath==[want,-want] and abs(power-entropy)<=1e-12,"bath and entropy")
    if heat:
        require(material==4 and ratio==z and abs(log(float(ratio))-work)<=1e-12, "ring work")
    else:
        require(material==3 and power==0, "open graph dissipates")
    return dict(p=p,active=p[2]+p[3],J=want,stationary_residual=residual,norm=sum(p),
                reverse=f"{material}/{material}",affinity=log(float(ratio)) if heat else None,
                bath_work=work if heat else None,bath_power=power)


def solve_multiplier(c):
    c=F(c)
    require(c>=1, "outside prespecified overall domain")
    if c>=CMAX:
        return None
    return 7*c/(34-27*c)


def selective_p(J):
    return ((1-2*J)/7,(4-15*J)/7,(1+12*J)/7,(1+5*J)/7)


def finite_point(c):
    a=solve_multiplier(c)
    require(a is not None, "no finite matching multiplier")
    s,g=measure(a=a),measure(c=c)
    error=abs(s["J"]-g["J"])
    d=s["active"]-g["active"]
    require(error==0 and s["p"]==selective_p(s["J"]) and g["active"]==F(1,2)
            and d==3*(c-1)/14,"closed form disagreement")
    require(g["bath_power"]==s["bath_power"],"equal current but unequal bath power")
    return a,s,g,error,d


def endpoint():
    p=selective_p(SUP)
    # Finite a: p1-p2=(3-27J)/7=J/a. Take lim a(p1-p2)=SUP, never infinity times zero.
    flow=(4*p[0]-p[1],SUP,p[2]-p[3],p[3]-p[0])
    balance=max(abs(flow[k-1]-flow[k]) for k in range(4))
    g=measure(c=CMAX)
    for i,j,e in KEY:
        check_event(i,j,e)
    require(sum(p)==1 and p[1]==p[2] and balance==0 and all(x==SUP for x in flow)
            and g["J"]==SUP and abs(g["bath_power"]-float(SUP)*log(4))<1e-12,"limit balance")
    return p,flow,balance,p[2]+p[3]-g["active"]


def main():
    print(f"DOMAIN finite_nontrivial=(1,{CMAX}); endpoint=limit_only J_sel_sup={SUP}")
    for label,c in PTS:
        a,s,g,err,d=finite_point(c)
        print(f"POINT {label} c={c} a={a} J={s['J']} matched_residual={err} "
              f"stationary_residuals={g['stationary_residual']}/{s['stationary_residual']} "
              f"p_global={','.join(map(str,g['p']))} p_selective={','.join(map(str,s['p']))} "
              f"active_global={g['active']} active_selective={s['active']} delta={d} "
              f"norm={g['norm']}/{s['norm']} inverse={s['reverse']} "
              f"affinity={s['affinity']:.15g} bath_work={s['bath_work']:.15g}")
    p,j,b,d=endpoint()
    print(f"LIMIT c={CMAX} a=+inf J={j[0]} matched_residual_limit=0 "
          f"stationary_flow_residual={b} finite_generator_residual=NA "
          f"p_selective={','.join(map(str,p))} active_global=1/2 active_selective={sum(p[2:])} "
          f"delta_sup={d} finite_max=none slope=3/14")
    for z,heat in ((1,True),(4,False)):
        for a in (1,3):
            d=measure(a=F(a),z=z,heat=heat)
            print(f"CONTROL z={z} a={a} heat={heat} J={d['J']} bath_power={d['bath_power']} "
                  f"norm={d['norm']} residual={d['stationary_residual']} inverse={d['reverse']}")
    print("CLOSEOUT scope=fixed_math_graph request_restored=0 seeds=0 tickets=0")


if __name__=="__main__":
    main()
