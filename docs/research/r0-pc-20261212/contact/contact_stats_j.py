from contact_stats import read,save,ci,sub
from collections import Counter,defaultdict
import statistics as st
def evaluate():
    D=defaultdict(dict);ledger=[];world=[];summary=[];paired=[]
    labels=['00','01','10','11']
    tests={'total':('11','00'),'after':('11','10'),'before':('10','00'),'after0':('01','00'),'before1':('11','01')}
    for bath in (1,3):
        for seed in range(12642001,12642065):
            id=f'{seed}_{bath}'
            meta,=read('j_audit_'+id);ledger.append(meta)
            snaps=list(read('j_starts_'+id))
            assert len(snaps)==int(meta['selected']) and sum(int(x['n']) for x in snaps)==int(meta['candidates'])
            totals=defaultdict(Counter);size=Counter();vote=defaultdict(Counter)
            step=0
            for row in read('j_phase_'+id):
                r={k:int(v) for k,v in row.items()}
                snap=snaps[step//128]
                m=r['mode'];q=r['rep']
                assert q==step//4%32 and m==step%4 and r['bath']==bath and r['seed']==seed and r['frame']==int(snap['frame'])
                assert r['z']==(seed<<32|bath<<28|r['frame']<<8|q)
                far=q<12 and m in [0,3]
                assert r['end']==(32768 if far else 2048)
                if not m:
                    flag=(r['recover']>0)
                    rng={};saved={}
                if not m%2:hit=(r['recover'],r['onset'])
                assert hit==(r['recover'],r['onset'])
                assert r['rng']==rng.setdefault(r['end'],r['rng'])
                assert r['E0']==int(snap['E']) and r['E0']+r['dx']+r['bathwork']+r['heat']==r['E']
                assert int(snap['F'])+r['inF']-r['outF']-r['F1']==r['fwd']-r['rev']
                assert r['use']==r['old']+r['other']+r['fresh'] and r['fresh']>=max(r['both'],r['freshF'],r['afterExit']) and r['allgone']<=min(r['afterExit'],r['both'])
                assert 0<=r['firstspan']<=r['early']<=2048 and bool(r['recover'])==bool(r['firstspan'])
                assert (m&1 or not r['postF']+r['postR']) and (m&2 or not r['preF']+r['preR'])
                assert r['refused']<=r['eligible'] and (m!=3 or not r['eligible'])
                step+=1
                groups=['all','single' if snap['support']=='1' else 'multi']
                link=r['recover']>0
                early=dict(recover=link,opening=r['opening'],early=r['early']/2048,firstspan=r['firstspan']/2048,
                    reacquire=(r['early']-r['firstspan'])/2048,at2048=r['at2048'],preF=r['preF'],postF=r['postF'],preR=r['preR'],postR=r['postR'],
                    anyPre=r['preF']>0,anyPost=r['postF']>0,refused=r['refused']>0,net0=r['nfwd']-r['nrev'],wait=min(r['recover'] or 2049,2049)-1)
                late={k:int(r[k]>0) for k in 'use old other fresh freshF both afterExit allgone igone tgone'.split()}
                late.update(net=r['fwd']-r['rev'],ntake=r['fresh'],inF=r['inF'],outF=r['outF'])
                for g in groups:
                    key=g,'early',labels[m]
                    size[key]+=1;totals[key].update(early)
                    if far:
                        key=g,'late',labels[m]
                        size[key]+=1;totals[key].update(late)
                    if m==3:
                        vote[g].update(dict(n=1,help=link and not flag,harm=flag and not link,yes=link and flag,no=not link and not flag))
                if not m and far:saved=late
                if m==3 and far:
                    for x in ('fresh','both','allgone'):
                        vote['all'][x+'Help']+=late[x]>saved[x]
                        vote['all'][x+'Harm']+=late[x]<saved[x]
            assert step==128*len(snaps)
            for g,z in vote.items():
                assert z['help']+z['harm']+z['yes']+z['no']==z['n']
                paired.append(dict(seed=seed,bath=bath,layer=g,**{k:z[k] for k in 'n help harm yes no freshHelp freshHarm bothHelp bothHarm allgoneHelp allgoneHarm'.split()}))
                for k in ['help','harm']:D[bath,g,'early','pairs',k][seed]=z[k]/z['n']
            for (g,period,code),c in totals.items():
                n=size[g,period,code];vals={k:v/n for k,v in c.items()}
                world.append(dict(seed=seed,bath=bath,layer=g,period=period,code=code,n=n,**vals))
                for k,v in vals.items():D[bath,g,period,code,k][seed]=v
    for a in (1,3):
        for g in ['all','single','multi']:
            for period,metrics in [('early',early),('late',late)]:
                for c in metrics:
                    for lab,(x,y) in tests.items():
                        if period=='late' and lab!='total':continue
                        d=sub(D[a,g,period,x,c],D[a,g,period,y,c]);D[a,g,period,lab,c]=d
                        if a==3:D[13,g,period,lab,c]=sub(D[1,g,period,lab,c],d)
                    if period=='early':
                        for k,v in D[a,g,period,'total',c].items():
                            assert abs(v-D[a,g,period,'after',c][k]-D[a,g,period,'before',c][k])<1e-9
                            assert abs(v-D[a,g,period,'after0',c][k]-D[a,g,period,'before1',c][k])<1e-9
                            if c=='recover':
                                assert abs(v-D[a,g,period,'pairs','help'][k]+D[a,g,period,'pairs','harm'][k])<1e-9
    for (a,g,t,k,c),vals in sorted(D.items()):
        if len(vals)<2:continue
        u=ci(vals);summary.append(dict(bath=a,layer=g,period=t,code=k,metric=c,**u))
        if g=='all' and ((k=='total' and c in 'recover early fresh both allgone freshF afterExit'.split()) or (k=='after' and c in ('early','firstspan','reacquire')) or (a==1 and k in ('before','before1','after0') and c in ('early','firstspan'))):
            print(a,k,c,*([round(st.mean(D[a,g,t,x,c].values()),7) for x in tests[k]] if a!=13 else []),*[round(u[l],7) for l in ('mean','lo','hi')])
    for a in (1,3):
        rows=[r for r in paired if r['bath']==a and r['layer']=='all']
        print(a,'pairs',*[sum(r[k] for r in rows) for k in ['n','help','harm','freshHelp','freshHarm','bothHelp','bothHarm','allgoneHelp','allgoneHarm']])
    save('j_ledger',ledger);save('j_pairs',paired);save('j_summary',summary)
    for t in ('early','late'):save('j_'+t,[r for r in world if r['period']==t])
if __name__=='__main__':evaluate()

