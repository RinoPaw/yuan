"""Finite local polymer graph, frozen 1431 specification. No RNG or seeds here."""
from dataclasses import dataclass, field, replace, asdict
from copy import deepcopy
from math import exp, log, isfinite
from collections import Counter

INTERNAL = ("contact+", "contact-", "bond+", "bond-", "fuel+", "fuel-", "rotB", "rotC")
ATOM_POOLS = ("atoms", "feed", "out", "fab")
FUEL_POOLS = ("fuels", "fuel_feed", "fuel_out", "fuel_fab")
BONDS = ("B", "out_B", "fab_B")
CONTACTS = ("C", "out_C", "fab_C")

@dataclass(frozen=True)
class Event:
    kind: str
    x: str = ""
    y: str = ""
    angle: int = 0
    fuel: str = ""
    slot: int = -1
    t: float = 0
    hold: int = 0
    ids: tuple = ()

@dataclass
class State:
    atoms: dict
    feed: dict = field(default_factory=dict)
    fuels: dict = field(default_factory=dict)
    fuel_feed: dict = field(default_factory=dict)
    capacity: int = 8
    fuel_capacity: int = 2
    volume: float = 1
    fuel_volume: float = 1
    actuator: int = 100
    B: dict = field(default_factory=dict)
    C: dict = field(default_factory=dict)
    out: dict = field(default_factory=dict)
    fab: dict = field(default_factory=dict)
    fuel_out: dict = field(default_factory=dict)
    fuel_fab: dict = field(default_factory=dict)
    out_B: dict = field(default_factory=dict)
    out_C: dict = field(default_factory=dict)
    fab_B: dict = field(default_factory=dict)
    fab_C: dict = field(default_factory=dict)
    slots: list = field(default_factory=list)
    fuel_slots: list = field(default_factory=list)
    clamps: dict = field(default_factory=dict)
    heat: int = 0
    time: float = 0
    seq: int = 0
    baseline_atoms: dict = field(default_factory=dict)
    baseline_fuels: tuple = ()
    baseline_energy: int | None = None
    # Observational provenance; never consulted by enum or rate.
    entered: dict = field(default_factory=dict)
    finished_input: tuple = ()
    def __post_init__(self):
        if not self.slots:
            self.slots = list(self.atoms) + [None] * (self.capacity-len(self.atoms))
        if not self.fuel_slots:
            self.fuel_slots = list(self.fuels) + [None] * (self.fuel_capacity-len(self.fuels))
        if not self.baseline_atoms:
            self.baseline_atoms = dict((k,v) for p in ATOM_POOLS for k,v in getattr(self,p).items())
        if not self.baseline_fuels:
            self.baseline_fuels = tuple(sorted(k for p in FUEL_POOLS for k in getattr(self,p)))
        if self.baseline_energy is None:
            self.baseline_energy = energy_total(self)
        if not self.entered:
            self.entered = {k:(0,"initial") for k in self.atoms}
        validate(self)

def snapshot(s):
    return deepcopy(vars(s))

def energy(s, place="sys"):
    b,c,f = {"sys":("B","C","fuels"),"feed":(None,None,"fuel_feed"),
             "out":("out_B","out_C","fuel_out"),"fab":("fab_B","fab_C","fuel_fab")}[place]
    return -(len(getattr(s,b)) if b else 0) -(len(getattr(s,c)) if c else 0)+2*sum(v=="F" for v in getattr(s,f).values())

def energy_total(s):
    return sum(energy(s,p) for p in ("sys","feed","out","fab"))+s.heat+s.actuator

def validate_graph(atoms,b,c):
    l,r,seen,pairs = set(),set(),set(),set()
    for (x,y),a in b.items():
        assert x!=y and x in atoms and y in atoms and a in range(4)
        assert x not in r and y not in l and frozenset((x,y)) not in pairs
        r.add(x); l.add(y); pairs.add(frozenset((x,y)))
    for (x,y),a in c.items():
        assert x<y and x in atoms and y in atoms and a in range(4)
        assert atoms[x]^1 == atoms[y] and x not in seen and y not in seen
        seen.update((x,y))

def validate(s):
    assert s.capacity>0 and s.fuel_capacity>0
    assert isfinite(s.volume) and isfinite(s.fuel_volume) and s.volume>0 and s.fuel_volume>0
    assert s.actuator>=0 and isfinite(s.time) and s.seq>=0
    items=[(k,v) for p in ATOM_POOLS for k,v in getattr(s,p).items()]
    assert len(items)==len(dict(items)) and dict(items)==s.baseline_atoms
    assert all(v in range(4) for k,v in items)
    fs=[(k,v) for p in FUEL_POOLS for k,v in getattr(s,p).items()]
    assert len(fs)==len(dict(fs)) and tuple(sorted(k for k,v in fs))==s.baseline_fuels
    assert all(v in ("F","W") for k,v in fs)
    assert len(s.slots)==s.capacity and len(s.fuel_slots)==s.fuel_capacity
    assert Counter(x for x in s.slots if x is not None)==Counter(s.atoms.keys())
    assert Counter(x for x in s.fuel_slots if x is not None)==Counter(s.fuels.keys())
    for a,b,c in (("atoms","B","C"),("out","out_B","out_C"),("fab","fab_B","fab_C")):
        validate_graph(getattr(s,a),getattr(s,b),getattr(s,c))
    assert all(k in s.B for k in s.clamps)
    assert energy_total(s)==s.baseline_energy
    return True

def edge_angle(edges,x,y):
    if (x,y) in edges:
        return edges[x,y]
    if (y,x) in edges:
        return (-edges[y,x])%4
    return None

def contact_key(x,y,a):
    return ((x,y),a%4) if x<y else ((y,x),(-a)%4)

def bridge(s,x,y):
    if x==y or x not in s.atoms or y not in s.atoms:
        return None
    u=next((b if a==x else a for a,b in s.C if x in (a,b)),None)
    v=next((b if a==y else a for a,b in s.C if y in (a,b)),None)
    if u is None or v is None or len({x,y,u,v})!=4:
        return None
    t=edge_angle(s.B,u,v)
    if t is None:
        return None
    return u,v,int((edge_angle(s.C,x,u)+t+edge_angle(s.C,v,y))%4==0)

def enum(s):
    """Microchannel enumeration, fixed slot order, no addresses used for propensities."""
    es=[]
    atoms=[x for x in s.slots if x is not None]
    rs={x for x,y in s.B}; ls={y for x,y in s.B}
    cs={x for ab in s.C for x in ab}; pairs={frozenset(ab) for ab in s.B}
    for i,x in enumerate(atoms):
        for y in atoms[i+1:]:
            if x not in cs and y not in cs and s.atoms[x]^1==s.atoms[y]:
                es.extend(Event("contact+",x,y,a,t=s.time) for a in range(4))
            elif edge_angle(s.C,x,y) is not None:
                es.append(Event("contact-",x,y,edge_angle(s.C,x,y),t=s.time))
                es.extend(Event("rotC",x,y,d,t=s.time) for d in (-1,1))
    for x in atoms:
        for y in atoms:
            if x==y: continue
            if x not in rs and y not in ls and frozenset((x,y)) not in pairs:
                for a in range(4):
                    es.append(Event("bond+",x,y,a,t=s.time))
                    es.extend(Event("fuel+",x,y,a,f,t=s.time) for f in s.fuel_slots
                              if f is not None and s.fuels[f]=="F")
            if (x,y) in s.B:
                a=s.B[x,y]
                es.append(Event("bond-",x,y,a,t=s.time))
                es.extend(Event("fuel-",x,y,a,f,t=s.time) for f in s.fuel_slots
                          if f is not None and s.fuels[f]=="W")
                if (x,y) not in s.clamps or s.clamps[x,y]<=s.time:
                    es.extend(Event("rotB",x,y,d,t=s.time) for d in (-1,1))
    return tuple(es)

def equivalent(e,f):
    # Contacts are physically oriented by actual slots; normalize direction only.
    if e.kind in ("contact+","contact-","rotC") and f.kind==e.kind:
        if e.x==f.y and e.y==f.x: e=replace(e,x=e.y,y=e.x,angle=(-e.angle)%4 if e.kind!="rotC" else -e.angle)
    return (e.kind,e.x,e.y,e.angle,e.fuel)==(f.kind,f.x,f.y,f.angle,f.fuel)

def _rate_legal(s,e):
    delta={"contact+":-1,"contact-":1,"bond+":-1,"bond-":1,"fuel+":-3,"fuel-":3,
           "rotB":0,"rotC":0}[e.kind]
    if e.kind.startswith("rot"): nu=1/2
    elif e.kind.startswith("fuel"): nu=1/(4*s.volume*s.fuel_volume)
    else: nu=1/(4*s.volume)
    b=bridge(s,e.x,e.y) if e.kind in ("bond+","bond-","fuel+","fuel-") else None
    return nu*exp((b[2] if b else 0)-max(0,delta))

def rate(s,e):
    return _rate_legal(s,e) if any(equivalent(e,f) for f in enum(s)) else 0.0

def _component(atoms,b,c,start):
    if start not in atoms: return set()
    comp={start}
    while True:
        nxt=comp|{j for u,v in (*b,*c) if {u,v}&comp for j in (u,v)}
        if nxt==comp: return comp
        comp=nxt

def _move_component(s,ids,src,dst,bs,cs,bd,cd):
    for x in sorted(ids): getattr(s,dst)[x]=getattr(s,src).pop(x)
    for p,q in ((bs,bd),(cs,cd)):
        for ab in list(getattr(s,p)):
            if set(ab)<=ids:
                getattr(s,q)[ab]=getattr(s,p).pop(ab)

def _pay(s,cost):
    if not isinstance(cost,int) or cost<0 or s.actuator<cost: return False
    s.actuator-=cost
    return True

def _internal(s,e):
    if not any(equivalent(e,f) for f in enum(s)): return False
    b=(e.x,e.y); c,a=contact_key(e.x,e.y,e.angle)
    if e.kind=="contact+": s.C[c]=a
    elif e.kind=="contact-": del s.C[c]
    elif e.kind=="rotC": s.C[c]=(s.C[c]+(e.angle if b==c else -e.angle))%4
    elif e.kind=="rotB": s.B[b]=(s.B[b]+e.angle)%4
    elif e.kind in ("bond+","fuel+"):
        s.B[b]=e.angle
        if e.kind=="fuel+": s.fuels[e.fuel]="W"
    elif e.kind in ("bond-","fuel-"):
        del s.B[b]; s.clamps.pop(b,None)
        if e.kind=="fuel-": s.fuels[e.fuel]="F"
    else: raise AssertionError
    return True

def _free(slots):
    return next((i for i,v in enumerate(slots) if v is None),None)

def _external(s,e):
    k=e.kind; b=(e.x,e.y)
    if k=="advance": return True
    if k=="enter":
        p=_free(s.slots)
        if p is None or e.x not in s.feed: return False
        s.atoms[e.x]=s.feed.pop(e.x); s.slots[p]=e.x; s.entered[e.x]=(s.time,"raw")
    elif k=="enterF":
        p=_free(s.fuel_slots)
        if p is None or s.fuel_feed.get(e.fuel)!="F": return False
        s.fuels[e.fuel]=s.fuel_feed.pop(e.fuel); s.fuel_slots[p]=e.fuel
    elif k=="exit":
        if not 0<=e.slot<s.capacity or s.slots[e.slot] is None: return False
        ids=_component(s.atoms,s.B,s.C,s.slots[e.slot])
        for ab in list(s.clamps):
            if set(ab)<=ids: del s.clamps[ab]
        _move_component(s,ids,"atoms","out","B","C","out_B","out_C")
        s.slots=[None if x in ids else x for x in s.slots]
    elif k=="exitW":
        if s.fuels.get(e.fuel)!="W": return False
        s.fuel_out[e.fuel]=s.fuels.pop(e.fuel); s.fuel_slots[s.fuel_slots.index(e.fuel)]=None
    elif k=="clamp":
        if b not in s.B or b in s.clamps or e.angle not in (-1,1) or not isinstance(e.hold,int) or e.hold<=0: return False
        if not _pay(s,1+e.hold): return False
        s.B[b]=(s.B[b]+e.angle)%4; s.clamps[b]=e.t+e.hold
    elif k=="release":
        if b not in s.clamps or not _pay(s,1): return False
        del s.clamps[b]
    elif k=="fab_enter":
        if bool(e.x)==bool(e.fuel): return False
        if e.x:
            if e.x not in s.feed: return False
            s.fab[e.x]=s.feed.pop(e.x)
        else:
            if e.fuel not in s.fuel_feed: return False
            s.fuel_fab[e.fuel]=s.fuel_feed.pop(e.fuel)
    elif k in ("fab_bond","fab_contact","fab_fuel"):
        # Use precisely the same graph legality in an isolated external fabrication bath.
        tmp=State(atoms=deepcopy(s.fab),fuels=deepcopy(s.fuel_fab),B=deepcopy(s.fab_B),
                  C=deepcopy(s.fab_C),capacity=max(1,len(s.fab)),fuel_capacity=max(1,len(s.fuel_fab)))
        ik={"fab_bond":"bond+","fab_contact":"contact+","fab_fuel":"fuel+"}[k]
        if not _internal(tmp,replace(e,kind=ik,t=0)) or not _pay(s,1): return False
        s.fab_B=tmp.B; s.fab_C=tmp.C; s.fuel_fab=tmp.fuels
    elif k=="fab_in":
        ids=set(e.ids)
        if not ids or len(ids)!=len(e.ids) or not ids<=s.fab.keys(): return False
        if _component(s.fab,s.fab_B,s.fab_C,next(iter(ids)))!=ids or len(ids)>s.slots.count(None): return False
        if not _pay(s,1): return False
        _move_component(s,ids,"fab","atoms","fab_B","fab_C","B","C")
        # Pre-specified incoming list order defines slot mapping, not chemical identity.
        for x in e.ids:
            s.slots[_free(s.slots)]=x; s.entered[x]=(s.time,"finished")
        s.finished_input=s.finished_input+(tuple(e.ids),)
    else: return False
    return True

def apply(s,e,logging=True):
    validate(s)
    if not isfinite(e.t) or e.t<s.time: raise ValueError("nonmonotonic/nonfinite time")
    t=deepcopy(s); t.time=e.t; t.seq+=1
    # Automatic end of prepaid clamp window, no refund. Included in the event record.
    expired=tuple(k for k,deadline in t.clamps.items() if deadline<=e.t)
    for k in expired: del t.clamps[k]
    start=deepcopy(t)
    b=bridge(t,e.x,e.y) if e.kind in ("bond+","bond-","fuel+","fuel-") else None
    q=rate(t,e) if e.kind in INTERNAL else None
    ok=_internal(t,e) if e.kind in INTERNAL else _external(t,e)
    if not ok: t=start
    # Compute actual material-flow energies independently of bath heat. All integer units.
    old={p:energy(s,p) for p in ("sys","feed","out","fab")}
    new={p:energy(t,p) for p in old}
    work=s.actuator-t.actuator
    delta_total=sum(new.values())-sum(old.values())
    t.heat=s.heat+work-delta_total
    moved_in=(old["feed"]-new["feed"] if e.kind in ("enter","enterF") and ok else
              old["fab"]-new["fab"] if e.kind=="fab_in" and ok else 0)
    moved_out=(new["out"]-old["out"] if e.kind in ("exit","exitW") and ok else 0)
    # Fabrication/actuator spend is external; zero work is delivered mechanically to equal-energy clamp.
    system_q=new["sys"]-old["sys"]-moved_in+moved_out
    validate(t)
    rec={"seq":t.seq,"event":e,"accepted":ok,"bridge":b,"rate":q,"expired":expired,
         "before":snapshot(s),"after":snapshot(t),"energy_before":old,"energy_after":new,
         "E_in":moved_in,"E_out":moved_out,"work_external_spent":work,
         "Q_in_system":system_q,"bath_delta":t.heat-s.heat} if logging else None
    return t,rec

def propose_next(s,horizon,wait_u,choice_u):
    """Pure CTMC clock transform of caller-supplied uniforms; no RNG or seed handling.
    Returns next internal event, or advance to external/clamp boundary (caller runs exogenous first).
    """
    if not s.time<=horizon or not 0<wait_u<=1 or not 0<=choice_u<1: raise ValueError
    horizon=min([horizon]+[d for d in s.clamps.values() if d>s.time])
    es=enum(s); qs=[_rate_legal(s,e) for e in es]; total=sum(qs)
    if total==0: return Event("advance",t=horizon)
    t=s.time-log(wait_u)/total
    if t>=horizon: return Event("advance",t=horizon)
    goal=choice_u*total; acc=0
    for e,q in zip(es,qs):
        acc+=q
        if goal<acc: return replace(e,t=t)
    return replace(es[-1],t=t)

def audit(initial,records,final):
    """Independent log reader: adjacent full snapshots, independent material/delta identities.
    Does not regenerate or resample events. Event-specific expected deltas tested separately.
    """
    prev=snapshot(initial); n=0
    def H(d,p):
        bp,cp,fp={"sys":("B","C","fuels"),"feed":(None,None,"fuel_feed"),
                  "out":("out_B","out_C","fuel_out"),"fab":("fab_B","fab_C","fuel_fab")}[p]
        return -sum(len(d[k]) for k in (bp,cp) if k)+2*list(d[fp].values()).count("F")
    def mass(d):
        ats=[(k,v) for p in ATOM_POOLS for k,v in d[p].items()]
        fs=[k for p in FUEL_POOLS for k in d[p]]
        assert len(ats)==len(dict(ats)) and len(fs)==len(set(fs))
        return sorted(ats),sorted(fs)
    m=mass(prev); h0=sum(H(prev,p) for p in ("sys","feed","out","fab"))+prev["heat"]+prev["actuator"]
    for rec in records:
        a,b=rec["before"],rec["after"]
        assert a==prev and b["seq"]==a["seq"]+1==rec["seq"] and b["time"]>=a["time"]
        assert mass(b)==m
        old={p:H(a,p) for p in ("sys","feed","out","fab")}
        new={p:H(b,p) for p in old}
        assert old==rec["energy_before"] and new==rec["energy_after"]
        assert sum(new.values())+b["heat"]+b["actuator"]==h0
        assert rec["bath_delta"]==b["heat"]-a["heat"]
        assert rec["work_external_spent"]==a["actuator"]-b["actuator"]
        assert new["sys"]-old["sys"]==rec["Q_in_system"]+rec["E_in"]-rec["E_out"]
        if not rec["accepted"]:
            for k in a:
                if k not in ("time","seq","clamps"): assert a[k]==b[k],k
        # Independently reconstruct both positive and absent bridge attribution.
        e=rec["event"]
        expected=None
        if e.kind in ("bond+","bond-","fuel+","fuel-") and e.x in a["atoms"] and e.y in a["atoms"]:
            def aa(d,x,y):
                if (x,y) in d: return d[x,y]
                if (y,x) in d: return (-d[y,x])%4
                return None
            for u in a["atoms"]:
                for v in a["atoms"]:
                    if len({e.x,e.y,u,v})!=4: continue
                    angles=[aa(a["C"],e.x,u),aa(a["B"],u,v),aa(a["C"],v,e.y)]
                    if None not in angles:
                        assert expected is None
                        expected=(u,v,int(sum(angles)%4==0))
        assert rec["bridge"]==expected
        if rec["accepted"]:
            change=new["sys"]-old["sys"]
            wanted={"contact+":-1,"contact-":1,"bond+":-1,"bond-":1,"fuel+":-3,"fuel-":3,
                    "rotB":0,"rotC":0,"clamp":0,"release":0,"advance":0,
                    "enter":0,"enterF":2,"fab_enter":0,"fab_bond":0,"fab_contact":0,"fab_fuel":0}
            if e.kind in wanted: assert change==wanted[e.kind]
            if e.kind in ("exit","exitW","fab_in"):
                assert change==rec["E_in"]-rec["E_out"] and rec["Q_in_system"]==0
        prev=b; n+=1
    assert prev==snapshot(final)
    assert n==final.seq-initial.seq
    return {"events":n,"material":True,"energy":True,"coverage":True}
