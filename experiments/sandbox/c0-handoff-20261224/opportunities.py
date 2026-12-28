"""Post hoc geometric upper bounds from observed occupancy. No imputation of attempted draws.
Only C0 context 64_S, where mode 2 applies. Strict GGG chains were previously flagged.
"""
import json,sys
from collections import defaultdict,Counter
from pathlib import Path
from check_inputs import validate,frozen
from trace import Book
from inspect_candidates import result,fcode

def run(root,res):
    frozen(root)
    D,s=validate(root,64,'S',{})
    h=Book(D,*s['ticks'])
    cand=json.loads((res/'candidate_check.json').read_text())['candidates']
    occupancy=defaultdict(list)
    for i in sorted(h.bt):occupancy[h.loc[i]].append(i)
    for v in occupancy.values():
        for i,j in zip(v,v[1:]): assert h.dt[i]<=h.bt[j]
    def pairs(i):
        x,y=divmod(h.loc[i],64)
        k=lambda dx,dy:64*((x+dx)%64)+(y+dy)%64
        return [(k(a,b),k(-a,-b)) for a,b in [(1,0),(-1,0),(0,1),(0,-1)]]
    def who(site,t):
        # State immediately before tick t. Actors occupy a fixed site for their lifetime.
        return next((i for i in occupancy[site] if h.bt[i]<t<=h.dt[i]),0)
    def check_action(i,j):
        k=h.bt[j];target=h.loc[j];opp=dict(pairs(i))[target]
        assert who(opp,k)==h.pa[j] and who(target,k)==0 and h.bt[i]<k<h.dt[i]
        assert h.ac[j]==i
        assert any((result(h.R[i],h.R[h.pa[j]],bit) if h.pa[j] else
                (result(h.R[i],h.R[i],bit)[0],h.R[i]))==(h.g[j],h.R[j]) for bit in [0,1])
    # Positive consistency check across the full post-onset assembly history.
    for z in h.post:check_action(h.ac[z],z)
    def opportunity(i,old,stop):
        start=h.bt[i]+1;end=min(h.dt[i],stop)
        ret=Counter({k:0 for k in ['lifetime','empty','with_partner','match_F','match_F_not_senior_partner','match_rule','match_rule_and_kind']})
        sites=pairs(i)
        switch={start,end}
        if start>=end:return dict(ret)
        for target,_ in sites:
            for z in occupancy[target]:
                for t in (h.bt[z]+1,h.dt[z]+1):
                    if start<t<end:switch.add(t)
        buckets=sorted(switch)
        for l,r in zip(buckets,buckets[1:]):
            flags={'lifetime'}
            for site,opp in sites:
                if who(site,l):continue
                flags.add('empty')
                p=who(opp,l)
                if not p:continue  # copies retain actor F, different by construction
                flags.add('with_partner')
                for choice in [0,1]:
                    g,rule=result(h.R[i],h.R[p],choice)
                    if fcode(rule)!=h.F[old]:continue
                    flags.add('match_F')
                    if p!=old:flags.add('match_F_not_senior_partner')
                    if rule==h.R[old]:
                        flags.add('match_rule')
                        if g==h.g[old]:flags.add('match_rule_and_kind')
            for k in flags:ret[k]+=r-l
        return dict(ret)
    block=[]
    for j,example in enumerate(cand,1):
        a,b,c,d=example['ids']
        assert h.F[d]!=h.F[c] and h.F[c]==h.F[a]
        earlier=opportunity(b,a,h.dt[a])
        assert earlier['match_F_not_senior_partner']>0
        info=dict(index=j,reference=earlier,
            during=opportunity(d,c,h.dt[c]),whole=opportunity(d,c,h.H))
        print(info)
        block.append(info)
    print('Checked realized events',len(h.post))
    with (res/'geometry.json').open('x') as f:json.dump(block,f,indent=2)
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
