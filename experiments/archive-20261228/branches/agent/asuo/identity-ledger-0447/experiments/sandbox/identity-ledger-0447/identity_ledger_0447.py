"""0447: manufactured count rows + a prospective observer. No kernel, archive or RNG."""
import hashlib
import json
from dataclasses import dataclass

F = "XY"
UNKNOWN = "UNKNOWN"
NAMES = ("X:produce", "Y:produce", "X:out", "Y:out", "fuel:in")
D = ((1,0,-1,0,0,0),(0,1,-1,0,0,0),(-1,0,0,1,0,0),(0,-1,0,0,1,0),(0,0,1,0,0,-1))
START = (1,1,2,0,0,2)


def check(ok, why):
    if not ok:
        raise ValueError(why)


class CountedTape:
    """Five scripted draw results per mock row (first is already decoded). No entropy."""
    def __init__(self):
        self.calls = []
    def take(self, tick, name, literal):
        self.calls.append((tick,name,literal))
        return literal


@dataclass(frozen=True)
class Case:
    tick: int
    k: int
    a: int
    idx: int
    c: int
    sel: int
    sign: int
    verdict: str = "accepted"


@dataclass
class Carrier:
    material: str
    active: bool = False
    spell: str | None = None       # None on an active external return means unattributed
    origin: str | None = None


class Sidecar:
    """Immutable seat addresses; move carriers on exchange, never renumber material."""
    def __init__(self, flip=False):
        self.pools = {}
        self.issued = {}
        self.closed = set()
        self.rows = []
        for f in F:
            local = [Carrier(f+"00",True,f+"@0","initial"), Carrier(f+"01"),Carrier(f+"02")]
            if flip and f=="Y":
                local[0],local[1] = local[1],local[0]
            self.pools[f,"local"] = local
            self.pools[f,"bath"] = [Carrier(f+"b"+str(i)) for i in range(3)]
            self.issued[f+"@0"] = f+"00"
        self.universe = {m.material for pool in self.pools.values() for m in pool}
        self.audit(START)

    def rank(self,f,place,r):
        pool = self.pools[f,place]
        # Rank in pre-state: active seats first, then inactive; tie by fixed seat address.
        seats = sorted(range(len(pool)),key=lambda i:(not pool[i].active,i))
        check(0 <= r < len(seats),"rank outside fixture")
        i = seats[r]
        return pool,i,pool[i]

    def audit(self,state):
        all_m = [m for pool in self.pools.values() for m in pool]
        mids = [m.material for m in all_m]
        live = [m.spell for m in all_m if m.spell is not None]
        check(len(mids)==len(set(mids)) and set(mids)==self.universe, "duplicate/orphan material")
        check(len(live)==len(set(live)) and set(live)==set(self.issued)-self.closed, "duplicate/orphan live spell")
        for m in all_m:
            if m.spell is not None:
                check(m.active and self.issued[m.spell]==m.material, "spell owner/activity mismatch")
            if m.active and m.spell is None:
                check(m.origin in ("exported_unobserved","external_return"),"missing provenance not marked")
        for k,f in enumerate(F):
            for place,idx in (("local",k),("bath",k+3)):
                check(sum(m.active for m in self.pools[f,place])==state[idx],"count projection mismatch")

    def finish_spell(self,m):
        if m.spell is not None:
            check(m.spell in self.issued and m.spell not in self.closed, "invalid terminal spell")
            self.closed.add(m.spell)
        m.spell=None

    def observe(self,w):
        i,arm,tick,k,a,b,c,_sel,_label,sign,verdict,s,t,ledger,_fuel,end=w
        self.audit(s)
        row=dict(ticket_key=[i,arm,tick],action=verdict,material=None,active_spell=None,
                 origin=None,reader_material=None,reader_spell=None,product=None,exit=None,
                 exchange_peer=None,cut=end,before_first_crossing=end!="capacity-censor")
        if verdict=="accepted" and k in range(4):
            f=F[k%2]
            lp,li,l=self.rank(f,"local",a)
            if k<2:
                _,_,r=self.rank(F[1-k],"local",c)
                check(r.active and l.active==(sign<0),"reader/target prestate")
                row.update(reader_material=r.material,reader_spell=r.spell or UNKNOWN,material=l.material)
                if sign>0:
                    sid=f+"@"+str(tick)
                    check(sid not in self.issued and l.spell is None,"duplicate issuance")
                    l.active,l.spell,l.origin=True,sid,"window_activation"
                    self.issued[sid]=l.material
                    row.update(action="activate",active_spell=sid,origin=l.origin,product=[l.material,sid])
                else:
                    row.update(action="reverse",active_spell=l.spell or UNKNOWN,origin=l.origin,
                               exit={"reason":"reverse","to":"inactive_local"})
                    self.finish_spell(l)
                    l.active,l.origin=False,None
            else:
                bp,bi,bm=self.rank(f,"bath",b)
                check(l.active==(sign>0) and bm.active==(sign<0),"exchange prestate")
                # Bath continuity is deliberately unobserved. Preserve carrier, not a local spell.
                if sign>0:
                    row.update(action="export",material=l.material,active_spell=l.spell or UNKNOWN,
                               origin=l.origin,exchange_peer=bm.material,
                               exit={"reason":"export","to":"bath","crossing":end=="capacity-censor"})
                    self.finish_spell(l)
                    l.origin="exported_unobserved"
                else:
                    check(bm.spell is None,"bath cannot own a confirmed local spell")
                    bm.origin="external_return"
                    row.update(action="return",material=bm.material,active_spell=UNKNOWN,origin=bm.origin,
                               exchange_peer=l.material)
                lp[li],bp[bi]=bm,l
        elif verdict=="accepted":
            row["action"]="fuel_exchange"
        self.audit(t)
        self.rows.append(row)


def scripted_flow(cases, enabled, flip=False, cap=1):
    """Count-only wire producer independent of observer. Decisions are supplied, never sampled."""
    tape=CountedTape()
    side=Sidecar(flip) if enabled else None
    s=START; counts=[[0]*4 for _ in F]; fuel=[0,0]; wire=[]
    for e in cases:
        values=tuple(tape.take(e.tick,n,getattr(e,n)) for n in ("k","a","idx","c","sel"))
        k,a,idx,c,sel=values
        t=s
        if e.verdict=="accepted":
            check(k in range(5) and e.sign in (-1,1),"invalid scripted action")
            t=tuple(x+e.sign*y for x,y in zip(s,D[k]))
            if k<2: counts[k][int(e.sign<0)]+=1
            elif k<4: counts[k-2][3 if e.sign==1 else 2]+=1
            else: fuel[int(e.sign<0)]+=1
        end="capacity-censor" if max(t[3:5])>cap else None  # synthetic cap, no change to native cutoff
        w=[0,"synthetic",e.tick,k,a,idx,c,sel,NAMES[k] if k>=0 else "null",e.sign,e.verdict,s,t,counts,fuel,end]
        # Serialize before observer; deliver detached immutable bytes (its decoded copy cannot mutate wire).
        raw=json.dumps(w,separators=(",",":")).encode()+b"\n"
        wire.append(raw)
        if side: side.observe(json.loads(raw))
        s=t
        if end: break
    return b"".join(wire),tuple(tape.calls),side


def lifecycle():
    return (
        Case(1,1,1,0,0,0,1), Case(2,1,1,2,0,0,-1), Case(3,1,1,0,0,0,1),
        Case(4,-1,0,0,0,0,0,"clock-null"), Case(5,1,0,0,0,0,0,"illegal"),
        Case(6,0,1,0,1,79,1,"legal-rejected"), Case(7,3,1,0,0,0,1),
        Case(8,3,1,0,0,0,-1), Case(9,1,1,2,0,0,-1), Case(10,1,1,0,0,0,1),
        Case(11,3,1,0,0,0,1), Case(12,3,0,1,0,0,1), Case(13,-1,0,0,0,0,0,"clock-null"))


def ambiguity():
    # Three manufactured rows, not rows from the archive. IDs echo the published counterexample.
    return (Case(244,1,1,0,0,0,1),Case(513,3,0,0,0,0,1),Case(634,0,1,0,0,0,1))


def main():
    w0,r0,_=scripted_flow(lifecycle(),False)
    w1,r1,side=scripted_flow(lifecycle(),True)
    check(w0==w1 and r0==r1,"wire or draw stream changed")
    h0,h1=[hashlib.sha256(w).hexdigest() for w in (w0,w1)]
    check(h0==h1 and len(side.rows)==len(w1.splitlines()),"wire/hash/cardinality")
    print(f"SYNTHETIC_ONLY kernel_runs=0 seeds=0 new_model_tickets=0 mock_rows={len(side.rows)}")
    print(f"WIRE bytes_equal={w0==w1} sha_off={h0} sha_on={h1}")
    print(f"DRAWS calls_off={len(r0)} calls_on={len(r1)} ordered_trace_equal={r0==r1}")
    print(f"CHAIN PASS issued={len(side.issued)} terminal={len(side.closed)} return_spell={side.rows[7]['active_spell']} cut={side.rows[-1]['ticket_key'][-1]}")
    wa,_,sa=scripted_flow(ambiguity(),True,False)
    wb,_,sb=scripted_flow(ambiguity(),True,True)
    def trace(side): return [(x["material"],x["active_spell"]) if x["action"]=="export" else (x["reader_material"],x["reader_spell"]) for x in side.rows[1:]]
    check(wa==wb and trace(sa)==[("Y00","Y@0"),("Y01","Y@244")] and
          trace(sb)==[("Y01","Y@244"),("Y00","Y@0")],"synthetic ambiguity")
    print(f"AMBIGUITY export/reader A={trace(sa)} B={trace(sb)} stripped_bytes_equal={wa==wb}")
    print("PASS SYNTHETIC RULES ONLY; native hookup requires Rino")


if __name__=="__main__":
    main()
