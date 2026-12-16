import json, hashlib, math, sys
from pathlib import Path
import numpy as np
from scipy.stats import t

raw=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()=="4a85ec812f5f180f34ba1d6255187870bcbe3f8404f708e5332ddf8c52d74491"
D=[json.loads(x) for x in raw.splitlines()]
assert len(D)==288
groups=[[] for _ in range(6)]
ids=set(); seeds=set(); checks=0
for r in D:
 c=r["config"]; a=c["arm"]; i=c["replica"]; T=c["steps"]
 assert (a,i) not in ids and c["seed"] not in seeds
 ids.add((a,i));seeds.add(c["seed"])
 assert c["seed"]==881000001+1000*a+i and T==100_000_000 and r["ok"] is True
 assert c["model"]==["A","A2","A3"][a//2] and c["bath"]==["EQ","DRIVE"][a%2]
 assert r["births"]-r["deaths"]==r["final_B"]
 m,f,w,act=r["final_counts_M_F_W_A"]; C=r["C_chemical"]; S=r["S_spontaneous"]
 assert act==C+S
 xf,xw=f+C,w-C
 drive=c["bath"]=="DRIVE"
 assert r["W_boundary_work_x20"]==-20*m+(24 if drive else 6)*xf+(-12 if drive else 6)*xw
 assert r["final_E"]==r["W_boundary_work_x20"]+r["Q_heat_x20"]
 assert r["final_K"]==r["K_sum"]
 assert r["births"]+r["deaths"]==r["slot_accepted"][6] and r["accepted"]==sum(r["slot_accepted"])
 assert r["accepted"]<=r["valid_proposals"]<=T
 assert math.isclose(r["phi_match_births_per_port"],r["births"]/r["port_integral"],rel_tol=1e-14)
 assert math.isclose(r["phi_legal_births_per_legal"],r["births"]/r["legal_integral"],rel_tol=1e-14)
 last=[0,0,0,0,0]
 for k,v in enumerate(r["checkpoints"],1):
  assert v["tick"]==k*10_000_000 and v["births"]-v["deaths"]==v["B"]
  cur=[v[o] for o in ("births","deaths","accepted","port_integral","legal_integral")]
  assert all(x>=y for x,y in zip(cur,last)) and v["legal_integral"]<=v["port_integral"]
  if a//2==1: assert v["trivalent"]==0
  last=cur;checks+=1
 assert len(r["checkpoints"])==10
 assert last==[r[o] for o in ("births","deaths","accepted","port_integral","legal_integral")]
 assert r["checkpoints"][-1]["B"]==r["final_B"]
 assert r["checkpoints"][-1]["counts_M_F_W_A"]==r["final_counts_M_F_W_A"]
 assert r["checkpoints"][-1]["E"]==r["final_E"] and r["checkpoints"][-1]["K"]==r["final_K"]
 if a//2==1: assert r["mean_trivalent"]==r["final_trivalent"]==r["trivalent_peak"]==0
 groups[a].append(r)
assert all(len(g)==48 for g in groups) and all((a,i) in ids for a in range(6) for i in range(48))
def arr(g,f): return np.array([f(r) for r in g],dtype=float)
def stats(li):
 m=float(np.mean(li));s=float(np.std(li,ddof=1)); h=float(t.ppf(.975,len(li)-1))*s/len(li)**.5
 return {"mean":m,"sd":s,"ci95":[m-h,m+h]}
def contrast(aa,coeff):
 E=sum(c*float(np.mean(x)) for c,x in zip(coeff,aa))
 v=[c*c*float(np.var(x,ddof=1))/len(x) for c,x in zip(coeff,aa)]
 V=sum(v); df=V*V/sum(z*z/(len(x)-1) for z,x in zip(v,aa)) if V else math.inf
 h=float(t.ppf(.975,df))*math.sqrt(V)
 return {"diff":E,"ci95":[E-h,E+h]}
T=100_000_000
fs={"mean_B":lambda r:r["mean_B"],"mean_W":lambda r:r["mean_counts_M_F_W_A"][2],"mean_F":lambda r:r["mean_counts_M_F_W_A"][1],
    "mean_M":lambda r:r["mean_counts_M_F_W_A"][0],"mean_A":lambda r:r["mean_counts_M_F_W_A"][3],"mean_trivalent":lambda r:r["mean_trivalent"],
    "net_C_per_1M":lambda r:r["C_chemical"]/100,"boundary_work_per_1M":lambda r:r["W_boundary_work_x20"]/2000,
    "port_per_tick":lambda r:r["port_integral"]/T,"legal_per_tick":lambda r:r["legal_integral"]/T,
    "legal_over_port":lambda r:r["legal_integral"]/r["port_integral"],
    "phi_legal_times_9216":lambda r:r["phi_legal_births_per_legal"]*9216,
    "birth_relative_error":lambda r:9216*r["births"]/r["legal_integral"]-1,
    "death_relative_error_prepost_B_ambiguous":lambda r:9216*r["deaths"]/(r["mean_B"]*T)-1,
    "legal_per_tick_0to10M":lambda r:r["checkpoints"][0]["legal_integral"]/1e7,
    "legal_per_tick_10to50M":lambda r:(r["checkpoints"][4]["legal_integral"]-r["checkpoints"][0]["legal_integral"])/4e7,
    "legal_per_tick_50to100M":lambda r:(r["legal_integral"]-r["checkpoints"][4]["legal_integral"])/5e7,
    "late_minus_middle_legal":lambda r:((r["legal_integral"]-r["checkpoints"][4]["legal_integral"])/5e7-(r["checkpoints"][4]["legal_integral"]-r["checkpoints"][0]["legal_integral"])/4e7)}
names=[["A","A2","A3"][a//2]+"/"+["EQ","DRIVE"][a%2] for a in range(6)]
per={n:{k:stats(arr(g,f)) for k,f in fs.items()} for n,g in zip(names,groups)}
cont={n:{k:contrast([arr(groups[2*i],f),arr(groups[2*i+1],f)],[-1,1]) for k,f in fs.items()} for i,n in enumerate(("A","A2","A3"))}
inter={x:{k:contrast([arr(groups[2*i],f),arr(groups[2*i+1],f),arr(groups[2*j],f),arr(groups[2*j+1],f)],[-1,1,1,-1]) for k,f in fs.items()} for x,i,j in (("A_minus_A2",0,1),("A_minus_A3",0,2),("A2_minus_A3",1,2))}
decomp={}
for i,n in enumerate(("A","A2","A3")):
 ps=[per[n+"/"+b]["port_per_tick"]["mean"] for b in ("EQ","DRIVE")]
 ls=[per[n+"/"+b]["legal_per_tick"]["mean"] for b in ("EQ","DRIVE")]
 q0,q1=[l/p for p,l in zip(ps,ls)];p0,p1=ps
 decomp[n]={"EQ_pooled_legal_over_port":q0,"DRIVE_pooled_legal_over_port":q1,
            "delta_legal_per_tick":ls[1]-ls[0],"exposure_component":(p1-p0)*(q0+q1)/2,
            "legal_fraction_component":(q1-q0)*(p0+p1)/2}
print(json.dumps(dict(chains=len(D),checkpoints=checks,all_points_B_birth_minus_death=True,terminal_activation_heat_and_boundary_work_ledger=True,
    total_proposals=sum(r["config"]["steps"] for r in D),arm_summary=per,bath_contrasts=cont,interactions=inter,
    opportunity_decomposition=decomp),indent=2,allow_nan=False))
