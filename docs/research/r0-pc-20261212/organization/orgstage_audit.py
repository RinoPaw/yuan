from orgstage_stats import read
from pathlib import Path
import csv,collections
work=Path(__file__).resolve().parent
prior=collections.defaultdict(list)
for r in read('prior'):
    prior[r['seed'],r['arm']].append(list(r.values()))
tot=0
for (seed,bath),vals in prior.items():
    with (work/f'orgstage_pilot_{seed}_{bath}.csv.check').open() as f:assert vals==list(csv.reader(f)) and len(vals)==24
    tot+=len(vals)
assert len(prior)==48 and tot==1152
print('PASS pilot checkpoints',tot)
for a in ('1','3'):
    n=close=opened=0
    for (seed,bath) in prior:
        if bath!=a:continue
        for r in read('pilot_'+seed+'_'+bath):
            if int(r['n'])>0:
                n+=1;close+=int(r['close'])>0;opened+=int(r['open'])>0
    print('pilot',a,n,close,opened)
    if a=='1':assert (n,close,opened)==(107253,162,684)
seen=set()
for row in read('preflight_f'):
    seed,a=row['seed'],row['bath']
    assert (seed,a) not in seen
    seen.add((seed,a))
    v=[r for r in read('finale_'+seed+'_'+a) if r['lag']=='262144' and r['model']=='0']
    assert row['hash']==v[-1]['hash'] and int(row['reverse'])==sum(int(r['rev']) for r in v)
assert len(seen)==64
print('PASS E preflight',len(seen))
sums=collections.Counter();cases=[]
for seed,a in sorted(seen):
    for r in read('finale_'+seed+'_'+a):
        if r['lag']=='65536' and r['model'] in '012' and int(r['marked'])+int(r['pending'])>0:cases.append([seed,a,r['window'],r['model'],r['marked'],r['pending']])
        if r['lag']=='262144' and r['model']=='0' and a=='1':
            sums.update({k:int(r[k]) for k in 'fwd rev stock fresh self other resourceShift flexAdj'.split()})
assert cases==[['12632006','1','5','2','0','1']]
print('PASS E',dict(sums),'exception',cases)
n=branches=0
for prefix,ns in [('',64),('f',64),('g',64),('g2',128)]:
    rows=list(read(prefix+'all'))
    assert len(rows)==ns
    n+=ns
    branches+=sum(32*int(r['eligible']) if prefix else 64*(int(r['G'])+int(r['H'])) for r in rows)
    print(prefix or 'D',ns,branches,'cumulative branches')
branches+=4096*13
assert n+64==384 and branches==986848
print('Histories',n+64,'branches',branches)
for q in ['g','g2']:
    world=list(read(q+'worlds'))
    for layer in ['all','edge','inside']:
        for c in ('renew','net'):
            d=[{r['seed']:float(r[c]) for r in world if r['lag']=='32768' and r['bath']=='1' and r['layer']==layer and r['share']==arm} for arm in ('0','1')]
            assert d[0].keys()==d[1].keys()
            vals=[d[1][i]-d[0][i] for i in d[0]]
            r,=[r for r in read(q+'summary') if r['lag']=='32768' and r['bath']=='1' and r['layer']==layer and r['share']=='delta' and r['metric']==c]
            assert abs(sum(vals)/len(vals)-float(r['mean']))<1e-10
            print(q,layer,c,len(vals),round(float(r['mean']),6),round(float(r['lo']),6),round(float(r['hi']),6))

