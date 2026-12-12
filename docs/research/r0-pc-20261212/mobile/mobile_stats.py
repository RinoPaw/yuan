from pathlib import Path
import csv,statistics as st,math,sys
from collections import Counter,defaultdict
base=Path(__file__).resolve().parent
def read(name):
    with (base/f'mobile_{name}.csv').open(encoding="utf-8-sig") as f:yield from csv.DictReader(f)
def save(name,rows):
    with (base/f'mobile_{name}.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
T=[0,0,12.7062,4.30265,3.18245,2.77645,2.57058,2.44691,2.36462,2.306,2.26216,2.22814,2.20099,2.17881,2.16037,2.14479,2.13145,2.11991,2.10982,2.10092,2.09302,2.08596,2.07961,2.07387,2.06866,2.0639,2.05954,2.05553,2.05183,2.04841,2.04523,2.04227,2.03951,2.03693,2.03452,2.03224,2.03011,2.02809,2.02619,2.02439,2.02269,2.02108,2.01954,2.01808,2.01669,2.01537,2.01410,2.01290,2.01174,2.01063,2.00958,2.00856,2.00758,2.00665,2.00575,2.00488,2.00405,2.00324,2.00247,2.00172,2.00100,2.00030,1.99962,1.99897,1.99834054]
def ci(d):
    n=len(d)
    m=st.mean(d.values());h=st.stdev(d.values())*T[n]/n**.5
    if not any(d.values()):return dict(n=n,mean=0,lo="",hi="",positive=0,zero=n)
    return dict(n=n,mean=m,lo=m-h,hi=m+h,positive=sum(x>0 for x in d.values()),zero=sum(x==0 for x in d.values()))
def sub(x,y):
    return {i:x[i]-y[i] for i in x if i in y}
def old(name):
    with (base/f'contact_{name}.csv').open(encoding='utf-8-sig') as f:yield from csv.DictReader(f)
def summarize(world,measures,scope):
    D=defaultdict(dict);summ=[]
    for r in world:
        for k in measures:
            if r.get(k)!=None:D[r['study'],r['bath'],str(r['mode']),k][r['seed']]=r[k]
    for study in ('l','m'):
        for k in measures:
            for a in [1,3]:D[study,a,'delta',k]=sub(D[study,a,'3',k],D[study,a,'0',k])
            D[study,13,'delta',k]=sub(D[study,1,'delta',k],D[study,3,'delta',k])
    for (study,a,m,k),d in sorted(D.items()):
        if len(d)<2:continue
        info=ci(d);summ.append(dict(study=study,bath=a,mode=m,metric=k,**info))
        if a==1 and m=='delta' and k in ('fixG','fixR','any','anyG','anyU','anyR','anyNeed','awayR','nAny','nAnyR','postNet','incR','incG','incU'):
            print(study,k,*[round(st.mean(D[study,a,x,k].values()),7) for x in ('0','3')],*[round(info[z],7) if info[z]!='' else 'NA' for z in ('mean','lo','hi')])
    save(scope+'_summary',summ)
def run():
    worlds=[];cond=[];counts=[];ex=[];discord=[];alts=[];pooled=defaultdict(Counter);pairs=defaultdict(Counter);obs=0;changes=[];nbranch=0
    names=[k+x for k in ['fix','any','away'] for x in ('','G','U','R','Need','RF','RW')]
    for study,first in [('l',12642001),('m',12643001)]:
        for a in [1,3]:
            for seed in range(first,first+64):
                lab=f'{seed}_{a}';prior=defaultdict(Counter)
                for row in old(study+'_long_'+lab):
                    z,m=int(row['z']),int(row['mode'])
                    q=prior[z,m]
                    for k in ('linked','success','wide'):q[k]+=int(row[k])
                    for k in ('recover','igone','tgone','h','rng'):q[k]=int(row[k])
                nbranch+=len(prior)
                rows={(int(r['z']),int(r['mode'])):{k:int(x) for k,x in r.items()} for r in read('n_'+lab)}
                assert set(rows)=={key for key,r in prior.items() if r['igone'] and r['tgone']}
                obs+=len(rows)
                sums=defaultdict(Counter);c=defaultdict(Counter);record={}
                for (z,m),p in prior.items():
                    w=Counter(rows.get((z,m),{}));total=pooled[study,a,m]
                    total['n']+=1
                    exit2=bool(p['igone'] and p['tgone'])
                    assert p['linked']<=w['fixG']<=w['fix']==p['success']<=w['any']
                    assert w['eligible']==w['any']<=w['allFwd'] and w['postNet']==w['allFwd']-w['allRev']
                    if exit2:
                        assert all(w[k]==p[k] for k in ('recover','igone','tgone','rng')) and w['hash']==p['h']
                        assert w['anyR']<=w['anyU']<=w['anyG']<=w['any']
                        assert w['anyPR']<=w['anyPU']<=w['anyPG']<=w['any']
                        assert w['fixR']<=w['anyR'] and w['awayR']<=w['anyR']
                        assert w['anyJR']<=min(w['anyPR'],w['anyR']) and w['anyJG']<=min(w['anyPG'],w['anyG'])
                        if w['recover']:
                            assert 2<=w['startG']<=64
                            assert (w['endR']==0)==bool(w['lostR'])
                            assert w['endR']<=w['endU']<=w['endG']
                        else:assert w['anyG']==0
                    v={k:int(w[k]>0) for k in names}
                    v.update(nAny=w['any'],nAnyR=w['anyR'],nAnyU=w['anyU'],nAnyG=w['anyG'],nFix=w['fix'],postNet=w['postNet'],nStrict=w['strict'],nOuter=w['away'],
                        local=int(p['linked']>0),oldWide=int(p['wide']>0),exit2=int(exit2),start=int(bool(w['recover'])),newG=int(w['fixG']>0 and not p['linked']),
                        Gonly=int(w['anyG']>0 and not w['anyU']),lostR=int(w['lostR']>0),lateR=int(w['endR']>0),endG=int(w['endG']>0))
                    sums[m].update(v);sums[m]['n']+=1;total.update(v)
                    for k in ['fix','fixG','fixU','fixR','anyRF','anyRW','anyNeed','anyPR','anyPG','anyPU','awayR','anyJG','anyJU','anyJR']:total['events_'+k]+=w[k]
                    if exit2 and w['match']>=0:
                        assert w['recover']
                        ctrl=dict(same0=w['same0'],exact=int(w['match']==0),joinG=int(w['joinG']>0),joinU=int(w['joinU']>0),joinR=int(w['joinR']>0),size=w['startG'],gap=w['match'])
                        for k in 'GUR':
                            u=int(w['any'+k]>0);f=int(w['anyP'+k]>0)
                            ctrl.update({'real'+k:u,'other'+k:f,'inc'+k:u-f,'joint'+k:int(w['anyJ'+k]>0),'both'+k:u*f,
                              'fix'+k:int(w['fix'+k]>0),'pfix'+k:int(w['fixP'+k]>0),'sharedfix'+k:int(w['fixJ'+k]>0)})
                        c[m].update(ctrl);c[m]['n']+=1
                        for k,x in ctrl.items():total['ctrl_'+k]+=x
                        total['matches']+=1
                    if v['anyR'] or v['fixU'] or v['local']:ex.append(dict(study=study,localCount=p['linked'],**rows[z,m]))
                    record[z,m]=v
                for (z,m),r in record.items():
                    if m:continue
                    r1=record[z,3]
                    for k in names+['exit2','local']:
                        pairs[study,a,k][r[k],r1[k]]+=1
                    if r['anyR']!=r1['anyR']:changes.append(dict(study=study,bath=a,seed=seed,z=z,offR=r['anyR'],onR=r1['anyR'],offG=r['anyG'],onG=r1['anyG'],offEligible=r['nAny'],onEligible=r1['nAny']))
                for m in [0,3]:
                    n=sums[m]['n']
                    assert n==len(prior)//2
                    worlds.append(dict(study=study,bath=a,seed=seed,mode=m,n=n,**{k:sums[m][k]/n for k in v}))
                    nc=c[m]['n']
                    if nc:cond.append(dict(study=study,bath=a,seed=seed,mode=m,n=nc,**{k:c[m][k]/nc for k in ctrl}))
    print('matched',obs,'of',nbranch,'branches',obs*4,'times')
    assert nbranch==63328
    for (study,a,m),b in sorted(pooled.items()):
        counts.append(dict(study=study,bath=a,mode=m,**b))
        if a==1:print(study,a,m,[(k,b[k]) for k in ('n','exit2','local','fix','fixG','fixU','fixR','any','anyG','anyU','anyR','awayR','matches','ctrl_joinG','ctrl_realR','ctrl_otherR')])
    for (study,a,k),b in pairs.items():
        discord.append(dict(study=study,bath=a,metric=k,neither=b[0,0],gain=b[0,1],loss=b[1,0],both=b[1,1]))
    for key,rs in [('n_worlds',worlds),('n_control',cond),('n_counts',counts),('n_cases',ex),('n_pairs',discord),('n_changed',changes)]:
        if rs:save(key,rs)
    summarize(worlds,list(v),'n')
    summarize(cond,list(ctrl),'n_control')
if __name__=='__main__':run()

