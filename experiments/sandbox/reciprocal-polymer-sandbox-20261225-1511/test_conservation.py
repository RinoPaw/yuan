"""Fixed, hand-enumerated instrument fixtures. No random seeds or trajectories."""
from core import State, Event, enum, rate, bridge, apply, snapshot, audit, energy, energy_total, propose_next
from math import exp, isclose
from copy import deepcopy

def check(cond,desc):
    assert cond,desc

def eq(a,b):
    return isclose(a,b,rel_tol=1e-13,abs_tol=1e-13)

initial=State(
    atoms={"x":0,"u":1,"v":2,"y":3},
    feed={"raw0":0,"raw1":1,"raw2":2,"raw3":3,
          "f0":0,"f1":1,"f2":2,"f3":3},
    fuels={"F0":"F","W0":"W"},
    fuel_feed={"F1":"F","Ffab":"F"},capacity=6,fuel_capacity=3,
    volume=1,fuel_volume=1)
s=initial
r=[]
fixed=[]
def step(e,accept=True,dH=None,work=None):
    global s
    before=snapshot(s)
    result,rec=apply(s,e)
    check(snapshot(s)==before,"apply mutated input")
    shadow,none=apply(s,e,logging=False)
    check(none is None and snapshot(shadow)==snapshot(result),"recording changed state")
    check(rec["accepted"]==accept,e)
    if dH is not None: check(energy(result)-energy(s)==dH,(e,dH))
    if work is not None: check(rec["work_external_spent"]==work,(e,work))
    if not accept:
        check(energy(result)==energy(s),"rejected energy")
    check(energy_total(result)==energy_total(initial),"system and external energy")
    r.append(rec); fixed.append((e.kind,accept,energy(result)-energy(s),rec["E_in"],rec["E_out"],rec["bath_delta"]))
    s=result

def e(kind,x="",y="",angle=0,fuel="",slot=-1,hold=0,ids=(),t=None):
    return Event(kind,x,y,angle,fuel,slot,s.time if t is None else t,hold,ids)

# Internal reversible contact and structural channels, actual angle witness.
check(len(enum(s))>0,"initial opportunities")
step(e("contact+","x","u",1),dH=-1)
step(e("contact+","v","y",2),dH=-1)
step(e("contact+","u","v",0),False,dH=0)
step(e("bond+","u","v",1),dH=-1)
check(bridge(s,"x","y")==("u","v",1),"paper alignment")
check(eq(rate(s,e("bond+","x","y",3)),exp(1)/4),"positive heat aligned")
check(eq(rate(s,e("fuel+","x","y",3,"F0")),exp(1)/4),"positive fuel aligned")
step(e("bond+","x","y",3),dH=-1)
check(bridge(s,"u","v")==("x","y",1),"mirror alignment")
check(eq(rate(s,e("bond-","x","y",3)),1/4),"negative heat aligned")
check(eq(rate(s,e("fuel-","x","y",3,"W0")),exp(-2)/4),"negative fuel aligned")
step(e("bond-","x","y",3),dH=1)
step(e("rotC","v","y",1),dH=0)
check(bridge(s,"x","y")==("u","v",0),"misalignment")
check(eq(rate(s,e("bond+","x","y",3)),1/4),"positive heat misaligned")
step(e("rotC","v","y",-1),dH=0)
step(e("rotB","u","v",-1),dH=0)
check(bridge(s,"x","y")==("u","v",0),"hinge misalignment")
step(e("rotB","u","v",1),dH=0)
step(e("fuel+","x","y",3,"F0"),dH=-3)
check(s.fuels["F0"]=="W","carrier not consumed as ID")
step(e("fuel-","x","y",3,"F0"),dH=3)
check(s.fuels["F0"]=="F","carrier reverse same ID")
step(e("bond+","v","u",0),False,dH=0) # reverse duplicate not legal
step(e("contact-","x","u",1),dH=1)
step(e("contact+","u","x",3),dH=-1) # reverse orientation
# Clap/rotation and fixed-clock control; identical prepaid cost across matching fixtures.
step(e("clamp","u","v",1,hold=2,t=1),dH=0,work=3)
check(bridge(s,"x","y")==("u","v",0),"clamp used actual geometry")
step(e("rotB","u","v",-1),False,dH=0)
step(e("release","u","v"),dH=0,work=1)
step(e("rotB","u","v",-1),dH=0)
step(e("clamp","u","v",1,hold=1),dH=0,work=2)
step(e("advance",t=2),dH=0,work=0)
check(not s.clamps,"expiration no refund")
step(e("rotB","u","v",-1),dH=0)
step(e("clamp","u","v",1,hold=10),dH=0,work=11)
step(e("bond-","u","v",2),dH=1)
check(not s.clamps,"clamped bond itself can break")
step(e("bond+","u","v",1),dH=-1)
# Boundary materials. All external opportunities explicit incl. full capacity reject.
step(e("enter","raw0"),dH=0)
step(e("enter","raw1"),dH=0)
step(e("enter","raw2"),False,dH=0)
step(e("enterF",fuel="F1"),dH=2)
check(s.entered["raw0"]==(2,"raw"),"raw provenance")
step(e("exitW",fuel="F0"),False,dH=0)
step(e("exitW",fuel="W0"),dH=0)
# Explicit fixed-slot outflow removes graph (x,u,v,y) component, not selected by role.
step(e("exit",slot=0),dH=3)
check(set(s.out)=={"x","u","v","y"},"whole component removed")
check(dict(s.out_B)=={("u","v"):1} and len(s.out_C)==2,"boundary transported complete edges")
step(e("exit",slot=0),False,dH=0)
step(e("enter","raw2"),dH=0)
step(e("enter","raw3"),dH=0)
# External fabrication from same remaining raw stock + explicit work; rejected overfill.
step(e("fab_enter","f0"),dH=0,work=0)
step(e("fab_enter","f1"),dH=0,work=0)
step(e("fab_enter",fuel="Ffab"),dH=0,work=0)
step(e("fab_fuel","f0","f1",2,"Ffab"),dH=0,work=1)
check(s.fuel_fab["Ffab"]=="W","fab fuel debit")
step(e("fab_contact","f0","f1",0),dH=0,work=1)
step(e("fab_enter","f2"),dH=0,work=0)
step(e("fab_enter","f3"),dH=0,work=0)
step(e("fab_bond","f2","f3",1),dH=0,work=1)
step(e("fab_in",ids=("f0",)),False,dH=0,work=0)
step(e("fab_in",ids=("f0","f1")),dH=-2,work=1)
check(s.entered["f1"]==(2,"finished") and s.finished_input==(("f0","f1"),),"external finished provenance")
step(e("fab_in",ids=("f2","f3")),False,dH=0,work=0)
step(e("exit",slot=s.slots.index("f0")),dH=2)
step(e("fab_in",ids=("f2","f3")),dH=-1,work=1)
# Transform explicit uniforms deterministically, no RNG/steps beyond boundary.
b=snapshot(s); p=propose_next(s,s.time+1,0.5,0.5)
check(snapshot(s)==b,"clock observer mutation")
check(p.t>=s.time and p.t<=s.time+1,"clock bound")
check(propose_next(s,s.time,0.5,0.5).kind=="advance","exogenous priority")
# Full log continuity, mass + H independent reader; falsify missing and altered records.
result=audit(initial,r,s)
check(result["events"]==len(fixed),"coverage count")
for bad in (r[:3]+r[4:],r[:-1],list(reversed(r))):
    try: audit(initial,bad,s)
    except AssertionError: pass
    else: raise AssertionError("bad log accepted")
bad=deepcopy(r)
for rec in bad:
    if rec["bridge"] and rec["bridge"][2]==1:
        rec["bridge"]=None
        break
else: raise AssertionError("test needs positive bridge")
try: audit(initial,bad,s)
except AssertionError: pass
else: raise AssertionError("missing real bridge accepted")
print("fixed_fixtures",len(fixed),"accepted",sum(x[1] for x in fixed),"rejected",sum(not x[1] for x in fixed))
for n,row in enumerate(fixed,1): print(n,*row)
print("columns: seq kind accepted dHsys E_in E_out dHbath")
print("audit",result,"total_energy",energy_total(initial),energy_total(s))
print("PASS deterministic event ledger, replay continuity/coverage negative controls, logging on/off state equality")
