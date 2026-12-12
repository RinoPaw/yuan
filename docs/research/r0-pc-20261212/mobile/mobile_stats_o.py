from mobile_stats import *
labels='AU AR CU CR HU HR IU IR'.split()
def run():
    totals=defaultdict(Counter);allrows=[];controls=[];pairs=defaultdict(Counter);cases=[];matches=0;matched=[]
    nominal={(q['study'],int(q['seed']),int(q['bath']),int(q['mode'])):int(q['n']) for q in read('n_worlds')}
    for step,seed0 in [('l',12642001),('m',12643001)]:
        for a in (1,3):
            for sd in range(seed0,seed0+64):
                lab=f'{sd}_{a}'
                n={(q['z'],q['mode']):q for q in read('n_'+lab) if int(q['recover'])}
                observed=set();score=defaultdict(Counter);sums=defaultdict(Counter)
                indicators=defaultdict(dict)
                for row in read('o_'+lab):
                    key=row['z'],row['mode'];prior=n[key];observed.add(key)
                    for k in 'seed bath frame rep z mode match recover any hash rng'.split():assert row[k]==prior[k],k
                    m=int(row['mode']);r={k:int(v) for k,v in row.items()};matches+=1
                    for b in "UR":
                        for suffix in ['','P','J']:
                            assert r['C'+b+suffix]==int(prior['any'+suffix+b])
                        if b=='R':assert r['C'+b+'W']==int(prior['any'+b+'W']) and r['C'+b+'F']==int(prior['any'+b+'F'])
                        assert r['C'+b+'Dead']==int(prior['lost'+b])
                        assert max(r['A'+b],r['C'+b])<=r['H'+b]<=r['I'+b]<=r['any']
                    assert all(r[l+'R']<=r[l+'U'] for l in 'ACHI')
                    total=totals[step,a,m];total['starts']+=1;total['work']+=int(r['any']>0);total['eligibleEvents']+=r['any']
                    x={l:int(r[l]>0) for l in labels};indicators[int(key[0])][m]=x
                    for l in labels:
                        x['n'+l]=r[l]
                        x['twice'+l]=int(r[l]>=2)
                        x['fresh'+l]=int(r[l+'F']>0)
                        x['last'+l]=r[l+'Fin']
                        total['eventsFresh'+l]+=r[l+'F'];total['eventsRev'+l]+=r[l+'W']
                    score[m].update(x);total.update(x)
                    if r['HR'] or r['CR']:cases.append(row)
                    if r['match']>=0:
                        for group in ['matched']+(['exact'] if r['match']==0 else []):
                            vv={}
                            for l in labels:
                                v0=int(r[l]>0);vp=int(r[l+'P']>0)
                                vv.update({l:v0,'p'+l:vp,'diff'+l:v0-vp,'share'+l:int(r[l+'J']>0),'diffCount'+l:r[l]-r[l+'P'],'n'+l:r[l],'nP'+l:r[l+'P'],'nJ'+l:r[l+'J'],'final'+l:r[l+'Fin'],'pFinal'+l:r[l+'PFin']})
                            sums[m,group].update(vv);sums[m,group]['n']+=1
                assert observed==set(n)
                for m in [0,3]:
                    nn=nominal[step,sd,a,m]
                    totals[step,a,m]['n']+=nn
                    allrows.append(dict(study=step,bath=a,seed=sd,mode=m,n=nn,**{c:score[m][c]/nn for c in x}))
                    for g in ['matched','exact']:
                        c=sums[m,g]
                        if not c['n']:continue
                        controls.append(dict(study=step,bath=a,seed=sd,mode=m,n=c['n'],group=g,**{k:c[k]/c['n'] for k in vv}))
                        matched.append(dict(study=step,bath=a,seed=sd,mode=m,group=g,**c))
                for z,b in indicators.items():
                    for l in labels:pairs[step,a,l][b.get(0,{}).get(l,0),b.get(3,{}).get(l,0)]+=1
    print('O-DATA',matches)
    save('o_worlds',allrows);save('o_control',controls);save('o_matched',matched)
    if cases:save('o_cases',cases)
    save('o_counts',[dict(study=s,bath=a,mode=m,**v) for (s,a,m),v in totals.items()])
    save('o_pairs',[dict(study=s,bath=a,metric=l,both=v[1,1],gain=v[0,1],loss=v[1,0]) for (s,a,l),v in pairs.items()])
    summarize(allrows,list(x),'o')
    for g in ('matched','exact'):summarize([r for r in controls if r['group']==g],list(vv),'o_'+g)
    for r in read('o_counts'):
        print(r['study'],r['bath'],r['mode'],*[r[k] for k in 'n starts work AU AR CU CR HU HR IU IR twiceIR lastIR'.split()])
    for tab in ('o_summary','o_matched_summary','o_exact_summary'):
        for r in read(tab):
            if r['bath']=='1' and ((r['mode']=='delta' and r['metric'] in ('HR','IR','IU','nIR') and tab=='o_summary') or (r['mode']=='3' and r['metric'] in ('diffIR','diffIU','shareIR','diffHR'))):print(tab,r['study'],r['metric'],*[round(float(r[k]),6) if r[k] else '-' for k in ('mean','lo','hi')])
if __name__=='__main__':run()

