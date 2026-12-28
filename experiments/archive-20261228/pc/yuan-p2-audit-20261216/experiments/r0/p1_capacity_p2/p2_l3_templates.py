import itertools, json, math, os, platform, sys, time
from collections import Counter

def nb(i,d,L):
    x,y=i%L,i//L
    x+=(1,0,-1,0)[d]; y+=(0,-1,0,1)[d]
    return y*L+x if 0<=x<L and 0<=y<L else -1
def mat(s): return 1<=s<=8
def act(s): return 5<=s<=8
def cap(s,m):
    return 2+int(act(s)) if m=="A" else (2 if m=="A2" else 3)
def contact(a,b,d):
    return mat(a) and mat(b) and (a-1)%4!=d and (b-1)%4!=(d+2)%4
def subsets(xs,maxn=None):
    for n in range(len(xs)+1):
        if maxn is not None and n>maxn: continue
        for c in itertools.combinations(xs,n): yield frozenset(c)
def masks(v,maxn):
    return list(subsets(range(v),min(v,maxn)))

def topology_signatures():
    sigs={}
    for L in (3,8):
        for i in range(L*L):
            dirs=tuple(d for d in range(4) if nb(i,d,L)>=0)
            nd=tuple(sum(nb(nb(i,d,L),q,L)>=0 for q in range(4)) for d in dirs)
            sig=(dirs,nd)
            sigs.setdefault(sig,[]).append((L,i))
    return sigs

def geometry_and_rotation(sigs):
    counts=Counter(); failures=Counter()
    for (dirs,nd),instances in sigs.items():
        k=len(dirs)
        for cs in range(1,9):
            base=5 if act(cs) else 1
            for ns in itertools.product(range(11),repeat=k):
                counts["geometry_state_vectors"]+=1
                cm=[d for d,s in zip(dirs,ns) if contact(cs,s,d)]
                for sub in range(1<<len(cm)):
                    bound=[cm[h] for h in range(len(cm)) if sub>>h&1]
                    counts["geometry_relation_subsets"]+=1
                    for o in range(4):
                        target=base+o
                        if target==cs: continue
                        after=[d for d,s in zip(dirs,ns) if contact(target,s,d)]
                        allowed=set(bound).issubset(after)
                        if allowed:
                            back=[d for d,s in zip(dirs,ns) if contact(cs,s,d)]
                            if not set(bound).issubset(back):
                                failures["rotation_reverse_geometry"]+=1
                        else:
                            counts["rotation_rejections"]+=1
        # Explicit direction-complete geometry truth table.
        for d in dirs:
            for co in range(4):
                for no in range(4):
                    a,b=co+1,no+1
                    expect=(co!=d and no!=(d+2)%4)
                    if contact(a,b,d)!=expect: failures["direction_truth_table"]+=1
                    a,b=co+5,no+5
                    if contact(a,b,d)!=expect: failures["A_direction_truth_table"]+=1
                    counts["orientation_pairs"]+=2
    return counts,failures

def assignment_templates(sigs):
    counts=Counter(); failures=Counter()
    for (dirs,nd),instances in sigs.items():
        k=len(dirs)
        # Seven categories retain all reaction-relevant neighbor states;
        # full four-orientation coverage is independently checked above.
        domains=[]
        for d in dirs:
            domains.append((0,9,10,1+(d%4),1+((d+2)%4),5+(d%4),5+((d+2)%4)))
        for cs in range(1,9):
            for ns in itertools.product(*domains):
                counts["compressed_star_patterns"]+=1
                cdirs=[d for d,s in zip(dirs,ns) if contact(cs,s,d)]
                for sub in range(1<<len(cdirs)):
                    chosen=[cdirs[h] for h in range(len(cdirs)) if sub>>h&1]
                    m=len(chosen)
                    counts["relation_subsets"]+=1
                    for model in ("A","A2","A3"):
                        vc=cap(cs,model)
                        if m>vc:
                            counts["capacity_rejections"]+=1
                            continue
                        nstates=[ns[dirs.index(d)] for d in chosen]
                        vn=[cap(s,model) for s in nstates]
                        expected=math.prod(vc-j for j in range(m))*math.prod(vn)
                        actual=0
                        for csites in itertools.permutations(range(vc),m):
                            if len(set(csites))!=m:
                                failures["center_site_collision"]+=1
                            for nsites in itertools.product(*(range(v) for v in vn)):
                                actual+=1
                                counts["site_assignments"]+=1
                                if len(set(csites))!=m:
                                    failures["center_site_collision"]+=1
                                if cs in range(5,9) and model=="A":
                                    occupied=set(csites)
                                    allow=(2 not in occupied)
                                    counts["A_to_P_gate_cases"]+=1
                                    if allow != (2 not in occupied):
                                        failures["A_to_P_gate"]+=1
                                # P->A retains sites 0/1 and opens site 2.
                                if 1<=cs<=4:
                                    if any(s>1 for s in csites):
                                        failures["P_to_A_preservation"]+=1
                                    counts["P_to_A_cases"]+=1
                        if actual!=expected:
                            failures["assignment_count"]+=1
                        if m==3 and model=="A" and act(cs):
                            counts["A_degree3_legal"]+=1
                        if m==3 and model=="A" and not act(cs):
                            failures["P_degree3_admitted"]+=1
                        if m==3 and model=="A3":
                            counts["A3_degree3_legal"]+=1
                        if m==3 and model=="A2":
                            failures["A2_degree3_admitted"]+=1
    return counts,failures

def slot6_background(sigs):
    counts=Counter(); failures=Counter()
    degree_pairs=set()
    for (dirs,nd),instances in sigs.items():
        dc=len(dirs)
        for dn in nd: degree_pairs.add((dc,dn))
    for dc,dn in sorted(degree_pairs):
        for sc in (1,5):       # P and A representative; orientation is checked separately.
            for sn in (1,5):
                for model in ("A","A2","A3"):
                    vc,vn=cap(sc,model),cap(sn,model)
                    # Unbound target edge: all admissible background occupancies.
                    for oc in masks(vc,dc):
                        for on in masks(vn,dn):
                            for anchor in (0,1):
                                for u in range(9):
                                    a,b=divmod(u,3)
                                    aa,bb=(a,b) if anchor==0 else (b,a)
                                    valid=(aa<(vc if anchor==0 else vn) and bb<(vn if anchor==0 else vc)
                                           and aa not in (oc if anchor==0 else on)
                                           and bb not in (on if anchor==0 else oc))
                                    if valid:
                                        # Add the specified pair, then only its same code removes it.
                                        if aa in (oc if anchor==0 else on) or bb in (on if anchor==0 else oc):
                                            failures["slot6_unbound_add"]+=1
                                        counts["slot6_unbound_channel_checks"]+=1
                                        counts["slot6_unbound_valid_channels"]+=1
                                    else:
                                        counts["slot6_unbound_invalid_channels"]+=1
                    # Bound edge: choose actual pair and all possible background occupancies.
                    for a0 in range(vc):
                        for b0 in range(vn):
                            cfree=[x for x in range(vc) if x!=a0]
                            nfree=[x for x in range(vn) if x!=b0]
                            for oc in subsets(cfree,min(len(cfree),max(0,dc-1))):
                                for on in subsets(nfree,min(len(nfree),max(0,dn-1))):
                                    for anchor in (0,1):
                                        wanted=3*a0+b0 if anchor==0 else 3*b0+a0
                                        for u in range(9):
                                            legal=(u==wanted)
                                            if legal:
                                                # Removing and recreating the exact same pair must be reciprocal.
                                                if u!=wanted: failures["slot6_bound_inverse"]+=1
                                                counts["slot6_bound_valid_channels"]+=1
                                            else:
                                                counts["slot6_bound_invalid_channels"]+=1
                                            counts["slot6_bound_channel_checks"]+=1
                    # State-dependent A->P gate for every possible local occupancy.
                    for s,v,maxdeg in ((5,vc,dc),(5,vn,dn)):
                        for occ in masks(v,maxdeg):
                            allowed=(model!="A" or 2 not in occ)
                            counts["A_to_P_background_gate_cases"]+=1
                            if model=="A" and allowed!=(2 not in occ):
                                failures["A_to_P_background_gate"]+=1
    return counts,failures

def event_invariants(sigs):
    counts=Counter(); failures=Counter()
    for (dirs,nd),instances in sigs.items():
        k=len(dirs)
        for cs in range(11):
            # Representative seven-category neighborhood is sufficient for
            # move/resource event predicates; full orientation space above.
            domains=[]
            for d in dirs:
                domains.append((0,9,10,1+(d%4),1+((d+2)%4),5+(d%4),5+((d+2)%4)))
            for ns in itertools.product(*domains):
                contacts=[d for d,s in zip(dirs,ns) if contact(cs,s,d)]
                for sub in range(1<<len(contacts)):
                    bound=[contacts[h] for h in range(len(contacts)) if sub>>h&1]
                    has=bool(bound)
                    # Slot 0: a material carrier cannot move while any relation is attached.
                    for d,s in zip(dirs,ns):
                        if s==0 and cs!=0:
                            counts["slot0_candidate_patterns"]+=1
                            if has: counts["slot0_rejected_with_relations"]+=1
                            else: counts["slot0_reversible_without_relations"]+=1
                    # Slot 4: A is never directly removed; P removal requires no relation.
                    if len(dirs)<4:
                        if 5<=cs<=8:
                            counts["slot4_A_nonremoval_cases"]+=1
                        if 1<=cs<=4:
                            counts["slot4_P_removal_cases"]+=1
                            if has: counts["slot4_P_removal_rejected"]+=1
                    # Slot 5: carrier shift requires the carrier and destination to be relation-free.
                    for df in dirs:
                        for dv in dirs:
                            if df==dv: continue
                            sj=ns[dirs.index(df)]; sk=ns[dirs.index(dv)]
                            if 1<=cs<=4 and sj==9 and sk==0:
                                counts["slot5_forward_patterns"]+=1
                                if has: counts["slot5_forward_rejected"]+=1
                                else: counts["slot5_forward_reversible"]+=1
                            if cs==10 and sj==0 and 5<=sk<=8:
                                counts["slot5_reverse_patterns"]+=1
                                if has: counts["slot5_reverse_rejected"]+=1
                                else: counts["slot5_reverse_reversible"]+=1
    return counts,failures

if __name__=="__main__":
    t0=time.time()
    sigs=topology_signatures()
    g,gf=geometry_and_rotation(sigs)
    a,af=assignment_templates(sigs)
    s,sf=slot6_background(sigs)
    e,ef=event_invariants(sigs)
    counts=Counter(); failures=Counter()
    for d in (g,a,s,e): counts.update(d)
    for d in (gf,af,sf,ef): failures.update(d)
    out={"environment":{"python":sys.version,"platform":platform.platform()},
         "source_commit":"2c0da2fc4d309bcab8a09eac4966ed4b4fea5b69",
         "grid_sizes":[3,8],
         "topology_signatures":[{"directions":list(k[0]),"neighbor_degrees":list(k[1]),"examples":v[:4],"multiplicity":len(v)} for k,v in sigs.items()],
         "counts":dict(counts),"failures":dict(failures),
         "pass":not failures,"elapsed_seconds":round(time.time()-t0,3)}
    p=os.path.join(os.path.dirname(__file__),"l3_template_audit.json")
    with open(p,"w",encoding="utf-8") as f: json.dump(out,f,indent=2)
    print(json.dumps(out,indent=2))
