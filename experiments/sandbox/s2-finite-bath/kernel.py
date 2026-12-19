"""S2 isolated well-mixed finite bath. Python 3.12+, standard library."""
import sys, json, math, random, hashlib, itertools
from collections import Counter
from fractions import Fraction as Q

CLOCK=128
ARMS={"mutual":(45,45),"weak":(80,10)}
PROD=(32,32,9,9,30) # units of 1/30 per local slot per time
# state: X,Y,local F, bath X,bath Y,bath F (the complementary species share each pool)
D=((1,0,-1,0,0,0),(0,1,-1,0,0,0),(-1,0,0,1,0,0),
   (0,-1,0,0,1,0),(0,0,1,0,0,-1))
NAMES=("X:produce","Y:produce","X:out","Y:out","fuel:in")
def dims(n,b,g): return (n,n,n,b,b,g)
def plus(s,k,sign): return tuple(x+sign*d for x,d in zip(s,D[k]))
def key(mark,n):
    for k,w in enumerate(PROD):
        if mark<n*w: return k
        mark-=n*w
    return -1
def sign_and_decision(s,k,a,b,c,selector,arm):
    if k<0: return 0,"clock-null"
    if k<2:
        # Random exchangeable carrier, local fuel and opposite spectator slot.
        active=a<s[k]; fuel=b<s[2]; spectator=c<s[1-k]
        sign=(int(fuel)-int(active)) if spectator else 0
        if not sign: return 0,"illegal"
        return sign,("accepted" if selector<arm[k] else "legal-rejected")
    if k<4:
        i=k-2; sign=int(a<s[i])-int(b<s[i+3])
    else:
        sign=int(b<s[5])-int(a<s[2])
    return sign,("accepted" if sign else "illegal")

def transition(s,k,a,b,c,selector,arm):
    sign,decision=sign_and_decision(s,k,a,b,c,selector,arm)
    return (plus(s,k,sign) if decision=="accepted" else s),sign,decision

def flux(s,k,sig,n,b,g,arm):
    # Analytic continuous-unit intensity per signed edge; probability per tick /=128.
    x,y,f,kx,ky,fb=s
    if k<2:
        t=s[k]; spectator=s[1-k]
        pairs=(n-t)*f if sig==1 else t*(n-f)
        return Q(16,15)*Q(arm[k],80)*Q(spectator*pairs,n*n)
    if k<4:
        t=s[k-2]; kb=s[k+1]
        return Q(3,10)*Q(t*(b-kb) if sig==1 else (n-t)*kb,b)
    return Q((n-f)*fb if sig==1 else f*(g-fb),g)

def claim(cond,msg):
    if not cond: raise ValueError(msg)

def exact():
    n,b,g=2,3,3
    sizes=dims(n,b,g); edges=states=0; maxerr=0
    word=Counter(key(m,n) for m in range(30*CLOCK))
    claim(sum(word.values())==30*CLOCK and all(word[k]==n*w for k,w in enumerate(PROD)),"clock weights")
    for s in itertools.product(*(range(m+1) for m in sizes)):
        weights=math.prod(math.comb(m,v) for m,v in zip(sizes,s))
        for arm in ARMS.values():
            row=Q(0)
            for k,w in enumerate(PROD):
                bs=n if k<2 else (b if k<4 else g)
                cs=n if k<2 else 1
                # Two mass-equivalent selector representatives for the 80-way gate.
                selection=((0,arm[k]),(79,80-arm[k])) if k<2 else ((0,80),)
                counts=Counter()
                for a,bb,c in itertools.product(range(n),range(bs),range(cs)):
                    for sel,m in selection:
                        if not m: continue
                        t,sign,verdict=transition(s,k,a,bb,c,sel,arm)
                        if verdict=="accepted":
                            claim(t==plus(s,k,sign) and sum(s)==sum(t) and
                                  all(0<=v<=cap for v,cap in zip(t,sizes)),("mass/legal",s,k,t))
                            counts[sign]+=m
                        else: claim(s==t,"rejection changes state")
                for sign in (1,-1):
                    rate=flux(s,k,sign,n,b,g,arm)
                    rate_enum=Q(word[k],30)*Q(counts[sign],n*bs*cs*80)
                    claim(rate_enum==rate,("microscopic rate",s,k,rate_enum,rate)); row+=rate/CLOCK
                    if rate==0: continue
                    t=plus(s,k,sign); back=flux(t,k,-sign,n,b,g,arm)
                    other=math.prod(math.comb(m,v) for m,v in zip(sizes,t))
                    claim(back>0 and plus(t,k,-sign)==s and weights*rate==other*back,"exact LDB")
                    err=abs(math.log(float(rate/back))-math.log(other/weights))
                    maxerr=max(maxerr,err);edges+=1
            claim(0<=row<=1 and maxerr<=1e-10,"row or precision");states+=1
    refs={}
    for n,g in [(2,4),(32,6800)]:
        # Equal local and bath fuel fractions=.5; both actual swaps have rate n/4.
        s=(1,1,n//2,1,1,g//2); rr=[]
        for sign in (1,-1):
            ca=0
            for a in range(n):
                for bb in range(g):
                    t,d,v=transition(s,4,a,bb,0,0,(45,45))
                    ca+=v=="accepted" and d==sign
            actual=Q(ca,g) # total key4 intensity n times conditional chance
            claim(actual==Q(n,4)==flux(s,4,sign,n,86016,g,(45,45)), "reference conversion")
            rr.append(float(actual))
        refs[str(n)]=rr
    return {"distinct_small_states":states//2,"state_arm_rows":states,"directed_edges_including_both_arms":edges,
            "max_log_ratio_residual":maxerr,"reference_fuel_in_out_per_time_local_half_full":refs,
            "clock_tickets_per_unit":128,"integer_balance_and_rational_LDB":"PASS"}

def classify(s,start,led,breach=False):
    if breach: return "censored"
    return "achieved" if all(led[i][3]>=20 and led[i][2]<=2 and led[i][0]-led[i][1]>=18
                             and s[i]==start[i] for i in (0,1)) else "unmet"
def cut(s): return s[3]>21 or s[4]>21 or abs(s[5]-5100)>136
def record_ticket(k, sign, decision, crossing, proposals, before_proposals,
                  eligible, before_eligible, ledger, fuel):
    """Keep the boundary-crossing transition in the material ledger, never in the risk set."""
    label=NAMES[k] if k>=0 else "null"
    proposals[label]+=1
    signed=label+("+" if sign==1 else "-") if sign else None
    if signed:
        eligible[signed]+=1
    if not crossing:
        before_proposals[label]+=1
        if signed:
            before_eligible[signed]+=1
    if decision=="accepted":
        if k<2: ledger[k][int(sign<0)]+=1
        elif k<4: ledger[k-2][3 if sign==1 else 2]+=1
        else: fuel[int(sign<0)]+=1
    return {"key":label,"signed_key":signed,"decision":decision} if crossing else None

def opportunity_eligible(row):
    q=row["eligible_before_exit_by_signed_key"]
    # Actual fuel supply is deterministic on a legal signed fuel-in ticket in this kernel.
    return min(q.get("X:out+",0),q.get("Y:out+",0))>=20 and q.get("fuel:in+",0)>0

def guard_test():
    base=(1,1,24,1,1,5100)
    for seq,expected in [([1]*20+[-1,1],False),([1]*21+[-1],True)]:
        s=list(base); crossed=False
        for d in seq:
            s[3]+=d
            if cut(s): crossed=True;break
        claim(crossed==expected,"first crossing")
    claim(classify(base,base,[[19,0,1,20]]*2)=="achieved","legal nonzero return")
    claim(classify(base,base,[[18,0,3,21]]*2)=="unmet","return cap")
    claim(classify(base,base,[[19,0,1,20]]*2,True)=="censored","censor precedence")
def pilot(i,name,trace,*,seed_text=None,make_rng=random.Random,gate=None,wire=None,side=None):
    # Default protocol, original seed and draw order unchanged. Observer sees bytes only.
    seed="S2-dev-1445:"+str(i) if seed_text is None else seed_text
    rng=make_rng(int.from_bytes(hashlib.sha256(seed.encode()).digest(),"big"))
    n,b,g=32,86016,6800; arm=ARMS[name]; s=start=(1,1,24,1,1,5100)
    ledger=[[0]*4 for _ in (0,1)]; fuel=[0,0]; proposals=Counter(); opp=Counter(); verdicts=Counter()
    before_proposals=Counter(); before_opp=Counter(); crossing_ticket=None
    digest=hashlib.sha256(); end=None
    for tick in range(1,1025):
        k=key(rng.randrange(30*CLOCK),n); a=rng.randrange(n)
        idx=rng.randrange(n if k<2 else b if k<4 else g)
        c=rng.randrange(n); sel=rng.randrange(80)
        t,d,v=transition(s,k,a,idx,c,sel,arm) if gate is None or gate() else (s,0,"clock-hold")
        label=NAMES[k] if k>=0 else "null"
        verdicts[v]+=1
        hit=cut(t)
        crossing_ticket=record_ticket(k,d,v,hit,proposals,before_proposals,opp,before_opp,ledger,fuel)
        if crossing_ticket is not None: crossing_ticket["tick"]=tick
        for j,z in enumerate(ledger):
            J=z[0]-z[1]
            claim(t[j]-start[j]==J+z[2]-z[3] and t[j+3]-start[j+3]==z[3]-z[2],"four ledgers")
        J=sum(z[0]-z[1] for z in ledger); vfuel=fuel[0]-fuel[1]
        claim(t[2]-start[2]==vfuel-J and t[5]-start[5]==-vfuel and sum(t)==sum(start),"fuel/total")
        if hit: end="capacity-censor"
        elif tick==1024:end="full-window"
        ticket=[i,name,tick,k,a,idx,c,sel,label,d,v,s,t,ledger,fuel,end]
        raw=json.dumps(ticket,separators=(",",":")).encode()
        digest.update(raw+b"\n")
        if trace: print(raw.decode())
        if wire is not None: wire(raw)
        if side is not None: side(raw)  # independently fail-closed recorder; no model references
        s=t
        if end: break
    return {"pair":i,"arm":name,"ticks":tick,"exit":end,"end":s,"disposition":classify(s,start,ledger,end!="full-window"),
            "four_counts_order_Iplus_Iminus_R_L":ledger,"fuel_in_out":fuel,
            "key_proposals":dict(proposals),"eligible_by_signed_key":dict(opp),"decisions":dict(verdicts),
            "key_proposals_before_exit":dict(before_proposals),
            "eligible_before_exit_by_signed_key":dict(before_opp),
            "tickets_before_exit":sum(before_proposals.values()),"crossing_ticket":crossing_ticket,
            "trace_sha256":digest.hexdigest()}

def main():
    guard_test(); tests=exact()
    trace="--trace" in sys.argv
    rows=[pilot(i,a,trace) for i in range(8) for a in ARMS]
    pairs=[i for i in range(8) if all(opportunity_eligible(z) for z in rows if z["pair"]==i)]
    if not trace:
        print(json.dumps({"mode":"engineering-only","exact":tests,"calibration_pairs_meeting_exposure_gate":pairs,
                          "efficacy_decision":"eligible-for-separate-preregistration" if pairs else "NO-GO",
                          "pilot_rows":rows},indent=2))
if __name__=="__main__":
    main()
