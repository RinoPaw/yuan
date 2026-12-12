from contact_stats import read,save,ci,sub
import statistics as st
from collections import Counter,defaultdict
def evaluate():
    D=defaultdict(dict);summ=[];world=[];raw=Counter();verified=0;examples=[]
    events="adopt both afterT success linked wide newF adoptLinked bothLinked".split()
    tim=[32768,65536,131072,262144]
    for bath in [1,3]:
        for seed in range(12642001,12642065):
            lab=f"{seed}_{bath}"
            before={(r['frame'],r['rep'],r['mode']):r for r in read('j_phase_'+lab) if r['rep'] in ('0','1') and r['mode'] in ('0','3')}
            total=defaultdict(Counter);nn=Counter();used=set()
            for index,row in enumerate(read("l_long_"+lab)):
                r={k:int(v) for k,v in row.items()}
                u=r['u'];m=r['mode'];key=u,m
                assert u==tim[index%4] and m==(0,3)[index//4%2] and r['rep']==index//8%2 and r['seed']==seed and r['bath']==bath
                snap=row['frame'],row['rep'],row['mode']
                if u==tim[0]:
                    p=before[snap];used.add(snap)
                    for a,b in [('h','hash'),('adopt','fresh'),('both','both'),('success','allgone'),('afterT','afterExit'),('recover','recover'),('rng','rng'),('igone','igone'),('tgone','tgone'),('inF','inF'),('outF','outF'),('E','E'),('F1','F1'),('fwd','fwd'),('rev','rev'),('z','z')]:
                        assert row[a]==p[b],(seed,bath,snap,a,row[a],p[b])
                    cum=Counter();verified+=1
                assert row['z']==p['z'] and row['recover']==p['recover']
                assert r['E0']+r['bathwork']+r['heat']==r['E']
                assert r['F0']+r['inF']-r['outF']-r['F1']==r['fwd']-r['rev']
                assert r['linked']<=r['wide']<=r['success']<=min(r['both'],r['afterT'])<=r['adopt']
                assert r['linked']<=r['bothLinked']<=r['adoptLinked']<=r['adopt']
                assert not r['success'] or r['tgone'] and r['igone']
                assert not r['wideLost'] or 0<r['chainLost']<=r['wideLost']
                for k in events:cum[k]+=r[k]
                scores={k:int(cum[k]>0) for k in events}
                scores.update({'period_'+k:int(r[k]>0) for k in events})
                scores.update(recover=int(bool(r['recover'])),Iexit=int(bool(r['igone'])),Texit=int(bool(r['tgone'])),exit2=int(bool(r['tgone'] and r['igone'])),
                              chain=int(bool(r['recover'] and not r['chainLost'])),loose=int(bool(r['recover'] and not r['wideLost'])),
                              net=r['fwd']-r['rev'],inF=r['inF'],outF=r['outF'],nSuccess=cum['success'],nLinked=cum['linked'])
                total[key].update(scores);nn[key]+=1
                for k,v in scores.items():raw[bath,u,m,k]+=v
                raw[bath,u,m,'n']+=1
                if r['linked'] or (u==262144 and r['success']): examples.append(row)
            assert set(before)==used and len(before)*4==index+1
            for (u,m),c in total.items():
                v={k:x/nn[u,m] for k,x in c.items()}
                world.append(dict(seed=seed,bath=bath,u=u,mode=m,n=nn[u,m],**v))
                for k,x in v.items():D[bath,u,str(m),k][seed]=x
    assert verified==31816
    for u in tim:
        for k in scores:
            for a in [1,3]:D[a,u,'delta',k]=sub(D[a,u,'3',k],D[a,u,'0',k])
            D[13,u,'delta',k]=sub(D[1,u,'delta',k],D[3,u,'delta',k])
    for (a,u,m,k),d in sorted(D.items()):
        vals=ci(d)
        if not any(d.values()):vals['lo']=vals['hi']=''
        summ.append(dict(bath=a,u=u,mode=m,metric=k,**vals))
        if m=='delta' and (a==1 and k in ['adopt','success','exit2','chain','loose','linked','adoptLinked','wide','both'] or u==262144 and k in ['success','linked','wide','period_success','newF','bothLinked','net','recover']):
            print(a,u,k, *([round(st.mean(D[a,u,t,k].values()),6) for t in '03'] if a!=13 else []),*[round(vals[z],7) if vals[z]!='' else '-' for z in ('mean','lo','hi')],*([raw[a,u,t,k] for t in [0,3]] if a!=13 else []))
    save('l_summary',summ);save('l_worlds',world)
    save('l_count',[dict(bath=a,u=u,mode=m,metric=k,value=x) for (a,u,m,k),x in sorted(raw.items())])
    if examples:save('l_examples',examples)
    print('J-L matches',verified)
if __name__=='__main__':evaluate()

