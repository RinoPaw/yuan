"""Aggregate worlds, then average independent seed blocks. Standard library only."""
import csv,statistics as st
from pathlib import Path
from collections import defaultdict
base=Path(__file__).resolve().parent
def read(name):
    with (base/('yuan_direction_'+name+'.csv')).open(encoding='utf-8-sig') as f:
        return [{k:int(v) for k,v in row.items()} for row in csv.DictReader(f)]
def write(name,rows):
    with (base/('yuan_direction_'+name+'.csv')).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
meta=read('worlds')
assert len(set((z['seed'],z['arm']) for z in meta))==len(meta)==64
out=[];seedgroups=defaultdict(dict)
for m in meta:
    seed=m['seed'];arm=m['arm']
    rows=read(f'{seed}_{arm}')
    assert len(rows)==m['fwd'] and m['E_final']==m['work']+m['heat'] and m['samples']==150
    for r in rows:
        assert 400000<r['start']<=1600000 and r['start']<r['stop']<=m['last_tick']
        assert r['immediate_targets']<=min(3-r['n'],r['degree']-1-r['n'])
        assert (r['first_chance']==r['start'])==bool(r['immediate_targets'])
        if r['first_chance']:assert r['start']<=r['first_contact']<=r['first_chance']<r['stop']
        if r['first_next']:assert 0<r['first_chance']<r['first_next']<r['stop']
    for group in ['supported','n0','n1','n2','n3','interior','edge','corner']:
        if group.startswith('n'):q=[r for r in rows if r['n']==int(group[1:])]
        else:q=[r for r in rows if r['n']>0 and (group=='supported' or r['degree']=={'interior':4,'edge':3,'corner':2}[group])]
        n=len(q)
        if not n:continue
        def count(k):return sum(r[k]>0 for r in q)
        contact=count('first_contact');o=count('first_chance');y=count('first_next')
        assert n>=contact>=o>=y
        entry=dict(seed=seed,arm=arm,group=group,N=n,Ncontact=contact,NO=o,NY=y,
            no_contact=1-contact/n,contact_no_fuel=(contact-o)/n,no_chance=1-o/n,chance_missed=(o-y)/n,
            success=y/n,gap=1-2*o/n+y/n,chance=o/n,given_chance=y/o if o else None,
            immediate=count('immediate_targets')/n,back=count('first_return')/n,
            duration=st.mean(r['stop']-r['start'] for r in q),
            off_passive=sum(r['off_channel']==2 for r in q)/n,
            gross=(m['fwd']+m['rev'])/1200000,starts_per_M=n/1.2,yes_per_M=y/1.2,
            net_per_M=(m['fwd']-m['rev'])/1.2,meanAA=m['sum_AA']/150,material=m['sum_material']/150/64)
        out.append(entry);seedgroups[group,arm][seed]=entry
write('byseed',out)
summary=[]
def add(g,a,k,vals):
    if len(vals)!=16 or None in vals:return
    h=2.13144954556*st.stdev(vals)/4
    v=st.mean(vals)
    summary.append(dict(group=g,arm=a,key=k,mean=v,lo=v-h,hi=v+h,positive=sum(x>0 for x in vals)))
for g in sorted(set(k[0] for k in seedgroups)):
    for k in list(out[0])[3:]:
        d=[[r[k] for seed,r in sorted(seedgroups[g,a].items())] for a in range(4)]
        for a,v in enumerate(d):add(g,str(a),k,v)
        if any(len(v)!=16 or None in v for v in d):continue
        for a,weights in {'D_change':[-1,1,0,0],'EQ_change':[0,0,-1,1],'DminusEQ':[0,1,0,-1],'diff_changes':[-1,1,1,-1]}.items():
            add(g,a,k,[sum(v*w for v,w in zip(obs,weights)) for obs in zip(*d)])
write('summary',summary)
print('seed blocks 16, worlds',len(meta),'first activations',sum(m['fwd'] for m in meta),'ticks',sum(m['last_tick'] for m in meta))
for a in range(4):
    v=seedgroups['supported',a].values()
    print('arm',a, {k:sum(x[k] for x in v) for k in ['N','Ncontact','NO','NY']})
for a in [0,2]:
    print('gross ratio - 1',a,st.mean(x['gross'] for x in seedgroups['supported',a+1].values())/st.mean(x['gross'] for x in seedgroups['supported',a].values())-1)

