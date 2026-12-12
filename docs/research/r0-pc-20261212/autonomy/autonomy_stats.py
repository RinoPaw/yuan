"""Group repeated measurements at world level before computing uncertainty."""
import csv,statistics as st
from pathlib import Path
from collections import defaultdict
base=Path(__file__).resolve().parent
def load(s):
    with (base/('autonomy_'+s+'.csv')).open() as f:
        return [{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)]
def save(s,rows):
    with (base/('autonomy_'+s+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
worlds=[];raw=defaultdict(list);table=[];sizes=[]
def record(s,a,z,k,u,rows,cols):
    assert rows
    v={c:st.mean(r[c] for r in rows) for c in cols}
    for c,val in v.items():
        raw[s,a,k,u,c].append(val)
        worlds.append(dict(test=s,bath=a,seed=z,arm=k,lag=u,metric=c,mean=val))
def summarize(s,a,k,u,c,x):
    assert len(x)==24
    d=2.06865761042*st.stdev(x)/len(x)**.5;v=st.mean(x)
    table.append(dict(test=s,bath=a,arm=k,lag=u,metric=c,mean=v,lo=v-d,hi=v+d,positive=sum(t>0 for t in x)))
def diff(x,y):return [i-j for i,j in zip(x,y,strict=True)]
times=(0,512,2048,8192,32768,65536)
for a in (1,3):
    for z in range(12621001,12621025):
        rows=load(f'A_{z}_{a}')
        assert len(rows)==len({(r['t'],r['kind'],r['u']) for r in rows})==24*4*6
        for r in rows:
            assert r['seed']==z and r['arm']==a and r['E']==r['E0']+r['external']+r['bath']+r['heat']
            assert r['fuel_tag']<=r['tagged']<=r['A']<=r['M']
            assert r['new_tagged']<=r['newA']<=r['newM']
            if r['kind']>=2:assert not r['tagged']
            if r['kind']==3:assert r['bath']==0 and r['M']==r['M0'] and not r['newA']
            r['surv']=int(r['tagged']>0)
            r['surv_fuel']=int(r['fuel_tag']>0)
            r['surv_new']=int(r['new_tagged']>0)
            r['orig']=int(r['original_spells_gone']==-1)
            r['net']=r['fwd']-r['rev']
            r['net_flux_2']=r['net'] if r['u']!=65536 else r['net']-prev
            prev=r['net']
        cols='A M F W central AA opps tag_opps tagged fuel_tag central_tag newM newA new_tagged surv surv_fuel surv_new orig net net_flux_2 fwd rev external bath'.split()
        for u in times:
            for k in range(4):
                q=[r for r in rows if r['kind']==k and r['u']==u]
                assert len(q)==24
                record('A',a,z,k,u,q,cols)
    for z in range(12622001,12622025):
        rows=load(f'B_{z}_{a}')
        m,=load(f'counts_{z}_{a}')
        assert m['eligible']>0 and len(rows)==32*m['eligible'] and len({(r['t'],r['rep'],r['side']) for r in rows})==len(rows)
        sizes.append(m)
        for i,r in enumerate(rows):
            assert r['seed']==z and r['arm']==a and r['E']==r['work']+r['heat']
            assert r['side']==i%2 and r['rng']==rows[i-i%2]['rng']
            assert r['fuel_tag']<=r['tagged']<=r['op'] and r['done']<=r['op'] and r['exact']<=r['op']
            assert not r['after_exit'] or r['exit']>r['off']>0
            r['net']=r['fwd']-r['rev']
            for k in ('direct','off','exit','extinct'):r[k]=int(r[k]>0)
        for k in range(2):
            record('B',a,z,k,32768,rows[k::2],'direct off exit op exact done fresh after_exit tagged fuel_tag late op_count extinct net fwd rev'.split())
for (s,a,k,u,c),x in raw.items():
    summarize(s,a,str(k),u,c,x)
    if k:
        delta=diff(x,raw[s,a,0,u,c])
        summarize(s,a,str(k)+'-0',u,c,delta)
        if a==1:summarize(s,13,str(k)+'-0',u,c,diff(delta,diff(raw[s,3,k,u,c],raw[s,3,0,u,c])))
        if k==3:summarize(s,a,'3-2',u,c,diff(x,raw[s,a,2,u,c]))
save('byworld',worlds);save('summary',table)
for a in (1,3):
    counts={k:sum(m[k] for m in sizes if m['arm']==a) for k in ['forward','supported','eligible']}
    print('B',a,counts)
    for u in times:
        print('A',a,u,' '.join('%s=' % c+ '/'.join('%.4f'%st.mean(raw['A',a,k,u,c]) for k in ([0] if c in ['surv','surv_fuel','surv_new','orig'] else [0,1,2,3])) for c in ['A','central','surv','surv_fuel','surv_new','orig','newM','net']))
for r in table:
    if r['test']=='B' and r['arm']=='1-0' and r['bath']!=13:
        a=r['bath'];c=r['metric']
        print(a,c,*(round(x,6) for x in (st.mean(raw['B',a,0,32768,c]),st.mean(raw['B',a,1,32768,c]),r['mean'],r['lo'],r['hi'])))

