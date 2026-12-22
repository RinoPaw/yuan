from hashlib import sha256
import json, math, random, statistics, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCOPE = "LEO-20261222-0941/B/dev/"
ARMS = ("exploit", "fixed10", "fixed20", "fixed30", "risk_only", "combined", "placebo")
H, CAP, HAZARD, COST = 120, 18, .025, .25
LOCK = "0527b7d8ec579aad8ee35b126b1a04a1f2485e4b3ef57abca5241d7f10c1b3bb"

def dev_seed(i):
    assert 1 <= i <= 32
    return int(sha256((SCOPE + f"{i:02d}").encode()).hexdigest()[:16], 16)

def tape(seed):
    r = random.Random(seed)
    coins = random.Random(seed ^ 0x91e10da5f7d6c83c)
    good = r.randrange(2)
    result = []
    for t in range(1, H + 1):
        if r.random() < HAZARD:
            good ^= 1
        u = [r.random(), r.random()]
        p = [.7 if i == good else .4 for i in range(2)]
        result.append((t, good, tuple(x < y for x, y in zip(u, p)), coins.random()))
    return result

def actions(p, reserve, risk, charge):
    candidates = [(0, .20)]
    for i, prob in enumerate((p, 1-p), 1):
        earn = .4 + .3 * prob
        ruin = earn * (reserve + 1.8 - charge <= 0) + (1-earn) * (reserve - 2. - charge <= 0)
        if not risk or ruin <= .095:
            candidates.append((i, 3.8 * earn - 2.))
    return candidates

def explore_rate(arm, reserve):
    if arm in ("combined", "placebo"):
        return 0. if reserve < 2.25 else .10 if reserve < 4 else .30
    return {"exploit": 0., "fixed10": .10, "fixed20": .20, "fixed30": .30, "risk_only": .20}[arm]

def select(p, e, arm, coin, used):
    risk = arm in ("combined", "placebo", "risk_only")
    exploit = max(actions(p, e, risk, 0.), key=lambda x: x[1])[0]
    ec = [i for i, _ in actions(p, e, risk, COST) if i != 0]
    # Both complementary arms have equal uncertainty, so fixed tie-break is first eligible.
    exploratory = used < CAP and coin < explore_rate(arm, e) and bool(ec)
    return (min(ec) if exploratory else exploit), exploratory, exploit

def think(p, arm, win):
    if arm == 0:
        return p
    pg, pb = ((.7,.4) if arm == 1 else (.4,.7))
    g, b = (pg,pb) if win else (1-pg,1-pb)
    return p*g / (p*g+(1-p)*b)

def oracle_regret(a, good):
    return (.66-.20) if a == 0 else 0. if a-1 == good else 1.14

def play(events, initial, arm, trace=None):
    e, p, shadow = initial, .5, .5
    used, opportunity, accepted, t_death = 0, 0, 0, None
    realized = []
    probe, probe_shadow = [], []
    for t, good, win, coin in events:
        p = p*(1-HAZARD) + (1-p)*HAZARD
        shadow = shadow*(1-HAZARD) + (1-shadow)*HAZARD
        if t % 12 == 0:
            # Fixed-time pre-action no-learn probe; evaluate a common unconstrained choice rule.
            probe.append(1.14 if t_death else oracle_regret(max(actions(p, e, False, 0.), key=lambda x:x[1])[0],good))
            probe_shadow.append(1.14 if t_death else oracle_regret(max(actions(shadow, e, False, 0.),key=lambda x:x[1])[0],good))
        if t_death:
            continue
        pick, learn_info, greedy = select(p, e, arm, coin, used)
        e_before, p_before = e, p
        # Economic accounting is kept separately from the learner.
        net = .20 if not pick else (1.8 if win[pick-1] else -2.)
        was_win = win[pick-1] if pick else False
        if learn_info:
            used += 1
            opportunity += oracle_regret(pick,good) - oracle_regret(greedy,good)
        pay = net - COST*learn_info
        accepted += 1
        e += pay
        realized.append(pay)
        if not (learn_info and arm == "placebo"):
            p = think(p, pick, was_win)
        if not learn_info:
            shadow = think(shadow, pick, was_win)
        if e <= 0:
            t_death = t
        if trace is not None:
            trace.append(dict(t=t,choice=pick,explore=learn_info,reward=pay,after=e,
                              before=e_before,posterior_before=p_before,posterior_after=p,ruined=e<=0))
    assert used <= CAP and len(probe)==10 and math.isclose(e,initial+sum(realized),abs_tol=1e-10)
    assert t_death is None or accepted==t_death
    if arm == "exploit":
        assert used == 0
    return dict(death=t_death is not None, death_t=t_death, net=e-initial, choices=accepted, n_explore=used,
                direct_cost=COST*used, opportunity_cost=float(opportunity), regret=statistics.mean(probe),
                shadow_regret=statistics.mean(probe_shadow), probe=probe, shadow_probe=probe_shadow)

def gates(rows):
    m=statistics.mean
    by=lambda e,a,k: [r["strata"][e][a][k] for r in rows]
    gap=lambda e,a,k: m(x-y for x,y in zip(by(e,"combined",k),by(e,a,k)))
    low_death=sum(by("low","fixed30","death"))-sum(by("low","combined","death"))
    nets={s:{a:gap(s,a,"net") for a in ("fixed10","fixed20","fixed30","risk_only")} for s in ("low","high")}
    high_label=-gap("high","placebo","regret")
    high_shadow=m(r["strata"]["high"]["combined"]["shadow_regret"]-r["strata"]["high"]["combined"]["regret"] for r in rows)
    rule=dict(low_ruin=low_death>=3, net_all=all(v>=0 for x in nets.values() for v in x.values()),
              net_high_risk=nets["high"]["risk_only"]>=1, placebo_probe=high_label>=.02, shadow_probe=high_shadow>=.02)
    summary={s:{a:{k:sum(by(s,a,k)) if k=="death" else m(by(s,a,k)) for k in
                   ("death","net","n_explore","direct_cost","opportunity_cost","regret","shadow_regret")} 
                  for a in ARMS} for s in ("low","high")}
    return dict(rule=rule, retain=all(rule.values()), low_death_difference=low_death,nets=nets,
                high_probe_placebo_improvement=high_label,high_probe_shadow_improvement=high_shadow, arms=summary)

def selfcheck():
    # Numeric/audit unit checks; no RNG or seed lookup.
    known=[(i,0,(False,False),0.) for i in range(1,H+1)]
    tr=[]
    a=play(known,1.2,"fixed30",tr)
    assert a["death"] and a["death_t"]==1 and a["net"]==-2.25 and a["n_explore"]==1 and len(tr)==1
    a=play(known,1.2,"combined")
    assert not a["death"] and a["n_explore"] > 0 and a["direct_cost"]==a["n_explore"]*.25
    assert select(.5,1.2,"risk_only",0.,0)==(0,False,0)
    assert select(.5,5.,"fixed30",0.,18)[1] is False
    assert think(.5,1,True) > .5 > think(.5,2,True)
    assert oracle_regret(2,0) == 1.14
    print("SELF_CHECK PASS terminal freeze, risk gate, cap, belief, probe penalty")

def main():
    selfcheck()
    if sys.argv[1:] == ["--selfcheck"]:
        return
    assert not sys.argv[1:]
    assert sha256((HERE/"PREREG.md").read_bytes()).hexdigest()==LOCK
    raw=[]
    for i in range(1,33):
        s=dev_seed(i)
        events=tape(s)
        raw.append(dict(pair=i,seed_hex=f"{s:016x}",tape_sha256=sha256(json.dumps(events).encode()).hexdigest(),
                        strata={tag:{a:play(events,reserve,a) for a in ARMS}
                                for tag,reserve in (("low",1.2),("high",5.))}))
    with (HERE/"pairs.jsonl").open("x",encoding="utf-8") as f:
        for row in raw:
            f.write(json.dumps(row,separators=(",",":"))+"\n")
    result = json.dumps(gates(raw),indent=2,sort_keys=True)+"\n"
    with (HERE/"summary.json").open("x",encoding="utf-8") as f:
        f.write(result)
    print(result,end="")
if __name__ == "__main__":
    main()

