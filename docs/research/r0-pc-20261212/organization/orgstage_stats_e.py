from orgstage_stats import read,save,T
import statistics as st,collections
R=collections.defaultdict(list); W=[];sums=collections.Counter(); summary=[]
for a in (1,3):
 for seed in range(12632001,12632033):
    data=collections.defaultdict(list)
    hist=[]
    for row in read(f'finale_{seed}_{a}'):
        x={k:int(v) for k,v in row.items()}
        m=min(4,3+(x['model']>=11)) if x['model']>=3 else x['model']
        data[x['lag'],m].append(x)
        assert x['fwd']==x['stock']+x['fresh']+x['self']+x['other']
        assert x['fwd']-x['rev']==x['F0']+x['inF']-x['outF']-x['F']
        assert x['marked']>=x['newactive'] and x['A']>=x['marked']
        if x['lag']==262144 and m==0:hist.append(x)
    assert len(data)==25 and len(hist)==16
    for (u,m),xs in data.items():
        n=len(xs)
        assert n==(16 if m<3 else 128)
        scores=dict(live=sum(x['marked']>0 for x in xs)/n,new=sum(x['newactive']>0 for x in xs)/n,
           pending=sum(x['pending']>0 and not x['marked'] for x in xs)/n,
           any=sum((x['pending']+x['marked'])>0 for x in xs)/n,
           count=st.mean(x['marked'] for x in xs),remaining=st.mean(x['oldM'] for x in xs))
        W.append(dict(seed=seed,bath=a,lag=u,model=m,**scores))
        for c,t in scores.items():R[a,u,str(m),c].append(t)
    for k in 'fwd rev stock fresh self other innerout outerin resourceShift flexAdj flexShell swapAdj swapShell changeAdj changeShell'.split():
        b=sum(x[k] for x in hist)
        sums[a,k]+=b
        if k not in ['fwd','rev']:
            R[a,262144,'account',k].append(b/sum(x['fwd'] for x in hist)/(8 if k.startswith(('swap','change')) else 1))
for a in [1,3]:
 for u in [2048,8192,32768,65536,262144]:
    for c in ['live','new','any','pending','count']:
        for m in '0234':
            R[a,u,'1-'+m,c]=[x-y for x,y in zip(R[a,u,'1',c],R[a,u,m,c])]
            if a==3:R[13,u,'1-'+m,c]=[x-y for x,y in zip(R[1,u,'1-'+m,c],R[3,u,'1-'+m,c])]
for (a,u,m,c),vals in sorted(R.items()):
    assert len(vals)==32
    h=T[32]*st.stdev(vals)/32**.5;avg=st.mean(vals)
    summary.append(dict(bath=a,lag=u,model=m,metric=c,mean=avg,lo=avg-h,hi=avg+h,positive=sum(x>0 for x in vals)))
save('eworlds',W);save('esummary',summary)
print(sums)
for a in [1,3]:
 for u in [2048,8192,32768,65536,262144]:
    print(a,u,*[round(st.mean(R[a,u,str(m),'live']),5) for m in range(5)],'new/latent/remaining',*[round(st.mean(R[a,u,'1',c]),5) for c in ['new','pending','remaining']])
for r in summary:
 if (r['lag']==65536 and r['model'].startswith('1-') and r['metric']=='live') or (r['model']=='account' and r['bath']==1):print(r['bath'],r['model'],r['metric'],*(round(r[k],6) for k in ['mean','lo','hi']))

