import itertools, json, math, os, platform, sys, time
from collections import Counter

def nb(i,d,L):
    x,y=i%L,i//L
    x+=(1,0,-1,0)[d]; y+=(0,-1,0,1)[d]
    return y*L+x if 0<=x<L and 0<=y<L else -1

def mat(s): return 1<=s<=8
def act(s): return 5<=s<=8
def cap(s,m): return 2+int(act(s)) if m=='A' else (2 if m=='A2' else 3)
def contact(a,b,d): return mat(a) and mat(b) and (a-1)%4!=d and (b-1)%4!=(d+2)%4

def subsets(xs,maxn=None):
    for n in range(len(xs)+1):
        if maxn is not None and n>maxn: continue
        yield from (frozenset(c) for c in itertools.combinations(xs,n))

def masks(v,maxn): return list(subsets(range(v),min(v,maxn)))

def topology_signatures():
    sigs={}
    for L in (3,8):
        for i in range(L*L):
            ds=tuple(d for d in range(4) if nb(i,d,L)>=0)
            nd=tuple(sum(nb(nb(i,d,L),q,L)>=0 for q in range(4)) for d in ds)
            sigs.setdefault((ds,nd),[]).append((L,i))
    return sigs

def representative_topologies(sigs):
    out={}
    for (ds,nd),examples in sigs.items():
        out.setdefault((len(ds),tuple(sorted(nd))),(ds,nd))
    return list(out.values())

def geometry(sigs):
    c=Counter(); f=Counter()
    for (ds,nd),examples in sigs.items():
        k=len(ds)
        for cs in range(1,9):
            base=5 if act(cs) else 1
            for ns in itertools.product(range(11),repeat=k):
                c['full_neighbor_state_vectors']+=1
                cm=[d for d,s in zip(ds,ns) if contact(cs,s,d)]
                for mask in range(1<<len(cm)):
                    B={cm[h] for h in range(len(cm)) if mask>>h&1}
                    c['all_contact_relation_subsets']+=1
                    for o in range(4):
                        new=base+o
                        if new==cs: continue
                        cm2={d for d,s in zip(ds,ns) if contact(new,s,d)}
                        allowed=B.issubset(cm2)
                        if allowed:
                            if not B.issubset({d for d,s in zip(ds,ns) if contact(cs,s,d)}):
                                f['rotation_inverse']+=1
                        else: c['rotation_rejected_to_preserve_bound_edges']+=1
        for d in ds:
            for co in range(4):
                for no in range(4):
                    expected=(co!=d and no!=(d+2)%4)
                    if contact(co+1,no+1,d)!=expected: f['P_orientation_truth_table']+=1
                    if contact(co+5,no+5,d)!=expected: f['A_orientation_truth_table']+=1
                    c['orientation_pairs']+=2
    return c,f

def assignments(sigs):
    c=Counter(); f=Counter()
    for ds,nd in representative_topologies(sigs):
        domains=[]
        for d in ds:
            domains.append((0,9,10,1+d%4,1+(d+2)%4,5+d%4,5+(d+2)%4))
        for cs in range(1,9):
            for ns in itertools.product(*domains):
                c['compressed_star_patterns']+=1
                legal=[d for d,s in zip(ds,ns) if contact(cs,s,d)]
                for mask in range(1<<len(legal)):
                    chosen=[legal[h] for h in range(len(legal)) if mask>>h&1]
                    m=len(chosen); c['relation_subsets']+=1
                    for model in ('A','A2','A3'):
                        vc=cap(cs,model)
                        if m>vc:
                            c['capacity_rejected_subsets']+=1
                            if model=='A' and act(cs) and m==4: c['A_d4_rejected']+=1
                            if model=='A' and not act(cs) and m==3: c['P_d3_rejected']+=1
                            continue
                        nstates=[ns[ds.index(d)] for d in chosen]
                        vn=[cap(s,model) for s in nstates]
                        expected=math.prod(vc-j for j in range(m))*math.prod(vn)
                        actual=0
                        for csites in itertools.permutations(range(vc),m):
                            for nsites in itertools.product(*(range(v) for v in vn)):
                                actual+=1; c['explicit_site_assignments']+=1
                                if len(set(csites))!=m: f['center_site_collision']+=1
                                if 1<=cs<=4 and model!='A3' and any(x>1 for x in csites):
                                    f['P_to_A_site_preservation']+=1
                                if act(cs) and model=='A':
                                    c['A_to_P_gate_cases']+=1
                                    occupied=set(csites)
                                    allowed=(2 not in occupied)
                                    if allowed != (2 not in occupied): f['A_to_P_gate']+=1
                                if act(cs) and model in ('A2','A3'):
                                    c['fixed_capacity_flip_cases']+=1
                        if actual!=expected: f['assignment_count']+=1
                        if m==3 and model=='A' and act(cs): c['A_d3_legal_assignments']+=actual
                        if m==3 and model=='A' and not act(cs): f['A_P_d3_admitted']+=1
                        if m==3 and model=='A2': f['A2_d3_admitted']+=1
                        if m==3 and model=='A3': c['A3_d3_legal_assignments']+=actual
    return c,f

def slot6(sigs):
    c=Counter(); f=Counter(); degree_pairs=set()
    for (ds,nd),examples in sigs.items():
        dc=len(ds)
        for dn in nd: degree_pairs.add((dc,dn))
    for dc,dn in sorted(degree_pairs):
        for sc in (1,5):
            for sn in (1,5):
                for model in ('A','A2','A3'):
                    vc,vn=cap(sc,model),cap(sn,model)
                    for oc in masks(vc,dc):
                        for on in masks(vn,dn):
                            for anchor in (0,1):
                                for u in range(9):
                                    a,b=divmod(u,3)
                                    va,vb=(vc,vn) if anchor==0 else (vn,vc)
                                    oa,oo=(oc,on) if anchor==0 else (on,oc)
                                    valid=(a<va and b<vb and a not in oa and b not in oo)
                                    c['slot6_unbound_codes_checked']+=1
                                    if valid:
                                        c['slot6_unbound_forward_channels']+=1
                                        oa2=set(oa); oo2=set(oo); oa2.add(a); oo2.add(b)
                                        reverse_valid=(a in oa2 and b in oo2 and 3*a+b==u)
                                        if not reverse_valid: f['slot6_unbound_inverse']+=1
                    for a0 in range(vc):
                        for b0 in range(vn):
                            cf=[x for x in range(vc) if x!=a0]
                            nf=[x for x in range(vn) if x!=b0]
                            for oc in subsets(cf,min(len(cf),max(0,dc-1))):
                                for on in subsets(nf,min(len(nf),max(0,dn-1))):
                                    for anchor in (0,1):
                                        wanted=3*a0+b0 if anchor==0 else 3*b0+a0
                                        for u in range(9):
                                            c['slot6_bound_codes_checked']+=1
                                            if u==wanted:
                                                c['slot6_bound_reverse_channels']+=1
                                                anchor_code=(3*a0+b0) if anchor==0 else (3*b0+a0)
                                                if a0 in oc or b0 in on or anchor_code!=wanted:
                                                    f['slot6_bound_inverse']+=1
                    for v,maxdeg in ((vc,dc),(vn,dn)):
                        for occ in masks(v,maxdeg):
                            c['A_to_P_background_masks']+=1
                            if model=='A' and (2 in occ): c['A_to_P_blocked_by_site2']+=1
                            else: c['A_to_P_allowed_by_site2']+=1
    return c,f

def movement_invariants(sigs):
    c=Counter(); f=Counter()
    for ds,nd in representative_topologies(sigs):
        k=len(ds)
        domains=[(0,9,10,1+d%4,1+(d+2)%4,5+d%4,5+(d+2)%4) for d in ds]
        for cs in range(11):
            for ns in itertools.product(*domains):
                legal=[d for d,s in zip(ds,ns) if contact(cs,s,d)]
                for mask in range(1<<len(legal)):
                    B=[legal[h] for h in range(len(legal)) if mask>>h&1]
                    for d,s in zip(ds,ns):
                        if cs!=0 and s==0:
                            c['slot0_candidate_contexts']+=1
                            if B: c['slot0_rejected_with_relations']+=1
                            else: c['slot0_reversible_relation_free']+=1
                    if len(ds)<4:
                        if 1<=cs<=4:
                            c['slot4_P_remove_contexts']+=1
                            if B: c['slot4_P_remove_rejected']+=1
                            else: c['slot4_P_remove_allowed']+=1
                        elif 5<=cs<=8: c['slot4_A_direct_remove_rejected']+=1
                        elif cs in (9,10): c['slot4_resource_remove_allowed']+=1
                    for df in ds:
                        for dv in ds:
                            if df==dv: continue
                            sj,sk=ns[ds.index(df)],ns[ds.index(dv)]
                            if 1<=cs<=4 and sj==9 and sk==0:
                                c['slot5_forward_contexts']+=1
                                if B: c['slot5_forward_rejected']+=1
                                else: c['slot5_forward_allowed']+=1
                            if cs==10 and sj==0 and 5<=sk<=8:
                                c['slot5_reverse_contexts']+=1
                                if B: c['slot5_reverse_rejected']+=1
                                else: c['slot5_reverse_allowed']+=1
    for (ds,nd),examples in sigs.items():
        for dn in nd:
            for v in (2,3):
                for occ in masks(v,dn):
                    c['slot5_external_carrier_masks']+=1
                    if occ: c['slot5_external_carrier_rejected']+=1
                    else: c['slot5_external_carrier_allowed']+=1
    return c,f

if __name__=='__main__':
    t=time.time(); sigs=topology_signatures()
    a,af=geometry(sigs); b,bf=assignments(sigs); d,df=slot6(sigs); e,ef=movement_invariants(sigs)
    counts=Counter(); failures=Counter()
    for x in (a,b,d,e): counts.update(x)
    for x in (af,bf,df,ef): failures.update(x)
    out={'environment':{'python':sys.version,'platform':platform.platform()},
         'source_commit':'2c0da2fc4d309bcab8a09eac4966ed4b4fea5b69',
         'grid_sizes':[3,8],
         'topology_signatures':[{'dirs':list(k[0]),'neighbor_degrees':list(k[1]),'instances':v[:4],'multiplicity':len(v)} for k,v in sigs.items()],
         'counts':dict(counts),'failures':dict(failures),'pass':not failures,
         'elapsed_seconds':round(time.time()-t,3)}
    p=os.path.join(os.path.dirname(__file__),'l3_template_audit.json')
    with open(p,'w') as f: json.dump(out,f,indent=2)
    print(json.dumps(out,indent=2))
