"""Post hoc. Conditional replay of a recorded instruction, never the dynamics.
This diagnostic holds the input, partner and historical product constraint fixed.
A different output may change availability; we do not assume it can occur.
"""
import json, csv,sys
from pathlib import Path
from collections import Counter
from check_inputs import validate, frozen
from trace import Book

def perm(r):
    return tuple((r >> (3*i)) & 7 for i in range(8))
def packed(P):
    return sum(t << (3*i) for i,t in enumerate(P))
def fcode(r):
    P=perm(r);q=[(4*(P[i]%4)+P[i+1]%4) for i in (1,3)]
    return 256*(P[0]%4)+16*min(q)+max(q)
def result(a,p,ch):
    A,P=perm(a),perm(p)
    val=1 if ch else 3
    g=(A[val]%4)*4+A[val+1]%4
    y=tuple(A[P[i]] if ch else P[A[i]] for i in range(8))
    return g,packed(y)
def inspect(h,x):
    a,b,c,d=[int(x[k]) for k in ['A0','B0','A1','B1']]
    assert h.F[a]==h.F[c]!=h.F[b]==h.F[d] and h.R[a]!=h.R[c]
    assert h.g[d]==h.g[b] and h.dt[a]<h.mt[d]<h.bt[d]<h.dt[c]
    assert h.bt[b]<h.bt[c]<h.dt[a] and h.ac[b]==a and h.ac[c]==b and h.ac[d]==c
    assert not any(a in (h.ac[z],h.pa[z],h.mat[z]) for z in [c,d])
    for j,z in enumerate([b,c,d],1):
        assert h.pa[z] and h.R[z] not in (h.R[h.ac[z]],h.R[h.pa[z]])
        assert h.fr[z]==int(x[f'e{j}_fluxrow']) and h.ar[h.mt[z]]==int(x[f'e{j}_actrow'])
        assert h.row[z]==int(x[['B0','A1','B1'][j-1]+'_line'])
        assert h.T<=h.mt[z]<h.bt[z]
        assert any(result(h.R[h.ac[z]],h.R[h.pa[z]],ch)==(h.g[z],h.R[z]) for ch in [0,1])
    w=h.bt[d];pa=h.pa[d]
    choices=[k for k in [0,1] if result(h.R[c],h.R[pa],k)==(h.g[d],h.R[d])]
    swaps=[]
    for q in choices:
        v,r=result(h.R[a],h.R[pa],q)
        swaps.append(dict(choice=q,same_product=v==h.g[d],same_F=fcode(r)==h.F[d],
                          same_complete=r==h.R[d]))
    # Living alternatives are a diagnostic of type redundancy, not of reachability.
    alive=[i for i in h.F if h.bt[i]<w<h.dt[i] and i!=c and h.F[i]==h.F[c]]
    def match(i):
        for k in choices:
            v,r=result(h.R[i],h.R[pa],k)
            if v==h.g[d] and fcode(r)==h.F[d]:return True
        return False
    Bchildren=h.children['G'].get(d,[])
    gathered=[z for z in Bchildren if h.F[z]==h.F[c]]
    before=[y for y in h.children['G'].get(c,[]) if h.bt[y]<h.dt[a]]
    return dict(ids=[a,b,c,d],A0_A1_same_full=h.R[a]==h.R[c],B0_B1_same_full=h.R[b]==h.R[d],
       B0_gone_before_B1=h.dt[b]<w,old_B_site_reused=h.loc[b]==h.loc[d],
       old_A_site_reused=h.loc[a]==h.loc[c],before_n=len(before),
       before_matching=sum(h.F[y]==h.F[d] and h.g[y]==h.g[d] for y in before),
       A1_first_assembly_after_A0=not before,
       B1_seen_ticks=h.dt[d]-w-1,B1_right_censored=h.dt[d]==h.H,B1_assemblies=len(Bchildren),
       B1_assemblies_A=len(gathered),B1_assemblies_A_before_A1_exit=sum(h.bt[y]<h.dt[c] for y in gathered),
       B1_material_activations=len(h.acts.get((d,h.R[d]&3),[])),
       B1_used_supply=len(h.children['M'].get(d,[])),
       A1_exit_before_B1=h.dt[c]<h.dt[d],swap=swaps,
       alive_same_F=len(alive),alive_match=sum(match(i) for i in alive),
       e3_supply_after_A0=h.mt[d]-h.dt[a],B1_lag=w-h.dt[a],
       B1_material_from_A1=h.mat[d]==c, B1_other_roles=[h.pa[d],h.mat[d]],
       B1_rule_equal_to_some_prior=any(h.R[y]==h.R[d] and h.bt[y]<w for y in h.R))
def run(root,res):
    frozen(root)
    rows=list(csv.DictReader((res/'paths.csv').open()))
    eligible=[x for x in rows if x['branch']=='overlap' and x['path']=='GGG' and int(x['level'])>=3]
    assert len(eligible)==3 and all(x['world']=='64_S' for x in eligible)
    D,s=validate(root,64,'S',{})
    h=Book(D,*s['ticks'])
    rc=[inspect(h,x) for x in eligible]
    table=list(csv.DictReader((res/'counts.csv').open()))
    tot={p:Counter() for p in ['GGG','GMG','MGM','MMM']}
    for row in table:
        tot[row['path']].update({k:int(v) for k,v in row.items() if k not in ['world','path']})
    for p in tot:
        arr=[r for r in rows if r['path']==p and r['branch']=='overlap']
        for j,key in enumerate(['complete','fresh','detached','noncopy','same_rule','same_type']):
            assert tot[p][key]==sum(int(r['level'])>=j for r in arr)
    print('Main totals',dict(tot['GGG']))
    print('By route (raw, noncopy, both full rules exact)',[(r,t['complete'],t['noncopy'],t['same_rule']) for r,t in tot.items()])
    print('Main strict candidates:')
    for i,j in enumerate(rc,1):
        print(i,{k:v for k,v in j.items() if k not in ('ids','B1_other_roles')})
    out={'status':'post hoc conditional replay, not intervention','candidates':rc,'counts':tot}
    with (res/'candidate_check.json').open('x') as f:json.dump(out,f,indent=2)
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
