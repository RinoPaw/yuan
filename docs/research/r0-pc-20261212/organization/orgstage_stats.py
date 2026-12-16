import csv,statistics as st,collections
from pathlib import Path
base=Path(__file__).resolve().parent
def read(label):
    with (base/('orgstage_'+label+'.csv')).open(encoding='utf8') as f:
        yield from csv.DictReader(f)
def save(label,rows):
    with (base/('orgstage_'+label+'.csv')).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
T=[0,0,12.7062,4.30265,3.18245,2.77645,2.57058,2.44691,2.36462,2.306,2.26216,2.22814,2.20099,2.17881,2.16037,2.14479,2.13145,2.11991,2.10982,2.10092,2.09302,2.08596,2.07961,2.07387,2.06866,2.0639,2.05954,2.05553,2.05183,2.04841,2.04523,2.04227,2.03951]
fields='size accept port512 port2048 port16384 at_i moved exit inject arrival at_j used_at used same_use other_use repeat_at replace_at num_repeat forward reverse net'.split()
def collect():
    raw=collections.defaultdict(dict)
    stats=[];world=[];ledger=[];miss=[]
    cases=collections.Counter()
    for a in (1,3):
        for seed in range(12631001,12631033):
            label=f'{seed}_{a}'
            meta,=read('ledger_'+label)
            ledger.append(meta)
            events=list(read('prefix_'+label))
            records=collections.defaultdict(lambda: [0.0]*len(fields))
            n=0
            for row in read('case_'+label):
                g=row['type'];k=int(row['arm']);snap=events[n//64]
                assert row['seed']==str(seed) and row['bath']==str(a) and k==n%4 and int(row['rep'])==n%64//4 and row['t']==snap['t']
                assert int(row['z'])==((seed<<34)|(a<<30)|(int(row['t'])<<6)|(n%64//4))
                assert int(row['E0'])+int(row['dx'])+int(row['work_bath'])+int(row['heat'])==int(row['E'])
                assert int(row['inject'])>=int(row['leave'])+int(row['react'])
                assert int(row['react'])>=int(row['used'])>=int(row['num_repeat'])
                assert not int(row['used']) or 0<int(row['arrival'])<int(row['used_at'])
                assert not int(row['at_j']) or 0<int(row['arrival'])<=int(row['at_j'])
                assert int(row['R']).bit_count()==int(row['size']) and int(row['R'])&(1<<int(row['j']))
                if k==0:
                    assert int(row['dx'])==0
                    if n%64==0:cases[a,g]+=1
                if k==1:hold=float(row['accept'])
                if k==2:assert hold==float(row['accept'])
                row['net']=int(row['forward'])-int(row['reverse'])
                for p in ('moved','exit','arrival','at_j','used_at','same_use','other_use','repeat_at','replace_at'):
                    row[p]=int(int(row[p])>0)
                for p in [512,2048,16384]:
                    row['port'+str(p)]=int(row['port'+str(p)])/p
                row['at_i']=int(row['at_i'])/2048
                v=records[g,k]
                for ii,c in enumerate(fields):v[ii]+=float(row[c])
                n+=1
            assert n==64*len(events)==64*(int(meta['H'])+int(meta['G']))
            for g in 'HG':
                count=int(meta[g])
                if not count:miss.append([seed,a,g]);continue
                for k in range(4):
                    vals=[x/(16*count) for x in records[g,k]]
                    world.append(dict(seed=seed,bath=a,kind=g,arm=k,episodes=count,**dict(zip(fields,vals))))
                    for c,x in zip(fields,vals):raw[a,g,str(k),c][seed]=x
    def minus(x,y):return {z:x[z]-y[z] for z in x if z in y}
    for g in 'HG':
        for c in fields:
            for k,p,q in [('activation',0,1),('reaction',0,2),('open',0 if g=='H' else 3,3 if g=='H' else 0)]:
                for a in [1,3]:
                    raw[a,g,k,c]=minus(raw[a,g,str(p),c],raw[a,g,str(q),c])
                raw[13,g,k,c]=minus(raw[1,g,k,c],raw[3,g,k,c])
    for (a,g,k,c),d in sorted(raw.items()):
        v=list(d.values());n=len(v)
        if n<2:continue
        m=st.mean(v);h=T[n]*st.stdev(v)/(n**.5)
        stats.append(dict(bath=a,kind=g,arm=k,metric=c,n=n,mean=m,lo=m-h,hi=m+h,positive=sum(z>0 for z in v)))
    for a in (1,3):
        print('bath',a,'counts',[(k,sum(int(x[k]) for x in ledger if x['bath']==str(a))) for k in ('all_forward','supported','H','G')])
    print('no episodes',miss,'branches',sum(cases.values())*64)
    save('byworld',world);save('summary',stats);save('all',ledger)
    for r in stats:
        if r['arm'] in ['open','activation'] and r['metric'] in (['port2048','arrival','used_at','accept','at_j','replace_at','moved','net'] if r['bath']==1 else ['port2048','arrival','used_at']):
            print(r['bath'],r['kind'],r['arm'],r['metric'],*(round(r[v],6) for v in ['mean','lo','hi','positive']))
if __name__=='__main__':collect()
