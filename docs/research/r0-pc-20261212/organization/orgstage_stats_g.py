from orgstage_stats import read,save,T
import statistics as st,collections
D=collections.defaultdict(dict);W=[];S=[];L=[]
times=(2048,8192,32768)
cols='other own lost remaining back nforward nreverse net tagged_net rest_net coregone early late opp_any renew nopp nsuccess new_resource new_actor after_exit fromBuyer'.split()
for a in (1,3):
    for seed in range(12634001,12634033):
        label=f'{seed}_{a}'
        m,=read('g_fledger_'+label)
        L.append(m)
        ii=0;n=collections.Counter();total=collections.Counter()
        for row in read('g_share_'+label):
            r={k:int(v) for k,v in row.items()}
            assert r['bath']==a and r['seed']==seed and r['u']==times[ii%3] and r['share']==ii//3%2
            assert r['rep']==ii//6%16 and r['z']==(seed<<34|a<<30|r['t']<<6|r['rep'])
            assert r['E0']+r['bathwork']+r['heat']==r['E'] and 0<=r['nf']-r['nr']<=1
            own=(r['who']==r['id']);other=r['who'] and not own;lost=not r['first'] and bool(r['exit'])
            assert not r['back'] or (other and r['back']>r['first'])
            assert (r['nf']>0)==(r['first']>0)==bool(r['who'])
            net=r['fwd']-r['rev'];tag=r['nf']-r['nr']
            values=[other,own,lost,not r['first'] and not r['exit'],r['back']>0,r['fwd'],r['rev'],net,tag,net-tag,bool(r['coregone'])]
            if r['u']==2048:early=net
            assert 0<=r['success']<=r['opps'] and max(r['freshUse'],r['freshDonor'],r['afterGone'],r['fromBuyer'])<=r['success']
            values.extend([early,net-early,r['opps']>0,r['success']>0,r['opps'],r['success'],r['freshUse']>0,r['freshDonor']>0,r['afterGone']>0,r['fromBuyer']>0])
            assert sum(values[:4])==1
            for layer in ['all','inside' if r['layer'] else 'edge']:
                k=r['share'],r['u'],layer
                n[k]+=1
                for c,x in zip(cols,values):total[k,c]+=x
            ii+=1
        assert ii==int(m['eligible'])*96
        for k,num in n.items():
            side,t,layer=k
            scores={c:total[k,c]/num for c in cols}
            W.append(dict(seed=seed,bath=a,lag=t,layer=layer,share=side,origins=num//16,**scores))
            for c,s in scores.items():D[a,layer,t,str(side),c][seed]=s
def diff(x,y):return {i:x[i]-y[i] for i in x if i in y}
for layer in ('all','inside','edge'):
    for t in times:
        for c in cols:
            for a in [1,3]:D[a,layer,t,'delta',c]=diff(D[a,layer,t,'1',c],D[a,layer,t,'0',c])
            D[13,layer,t,'delta',c]=diff(D[1,layer,t,'delta',c],D[3,layer,t,'delta',c])
for (a,l,t,k,c),v in sorted(D.items()):
    n=len(v)
    if n<2:continue
    av=st.mean(v.values());h=T[n]*st.stdev(v.values())/n**.5
    S.append(dict(bath=a,layer=l,lag=t,share=k,metric=c,n=n,mean=av,lo=av-h,hi=av+h,positive=sum(x>0 for x in v.values())))
    if k=='delta' and t==32768 and l=='all' and (a==1 or c in ['early','late','renew','net','other','new_actor','new_resource']):
        print(a,l,t,c,n,*[round(st.mean(D[a,l,t,m,c].values()),6) for m in ('0','1') if a!=13],*[round(x,6) for x in (av,av-h,av+h)])
for a in (1,3):
    print(a,'origins',*[sum(int(m[c]) for m in L if m['bath']==str(a)) for c in ('reverse','eligible')], 'interior',sum(r['origins'] for r in W if r['bath']==a and r['layer']=='inside' and r['lag']==32768 and r['share']==0))
save('gall',L);save('gworlds',W);save('gsummary',S)
