"""Independent arithmetic, environmental, turnover and endpoint checks from emitted event logs.
Use python3 -B audit.py RUN_DIR. Post-run summaries do not alter any scores.
"""
import sys, csv, gzip, json
from collections import defaultdict,Counter
from pathlib import Path
D=Path(sys.argv[1])
mismatch=Counter()
gated=defaultdict(Counter)
num=0
seen=set()
checks=Counter()
with gzip.open(D/'events.jsonl.gz','rt') as f,(D/'cases.csv').open() as c:
    rows=csv.DictReader(c)
    for i in range(384):
        kind,d,events,head=json.loads(next(f))
        assert kind=='unit' and len(events)==114 and len(head)==16 and d['id']==310000+i
        assert head[-1][5:7]==[26,0] and head[-1][11][1]=='16M'
        assert all('0'+s in head[-1][12] for s in ['M','R1','R2','R3']+['W'+str(k) for k in range(8)])
        for z in range(28):
            kind,env,arm,records,last,end,pre=json.loads(next(f))
            row=next(rows)
            assert kind=='case' and (str(i),env,arm)==(row['unit'],row['condition'],row['arm'])
            assert env==format(4+z//7,'03b') and (i,env,arm) not in seen
            seen.add((i,env,arm))
            assert len(records)==114 and len(end)==16
            E=26*64
            stock=0
            live={'16M'}
            n=Counter()
            due=0
            for j,(r,s,ob,h,e) in enumerate(records):
                t,a,hit,paid,eu,bins,reader,writer,v,made,gone,shared=r
                assert t==j+17
                g,risk,off,bonus,coin,jump=events[j]
                assert g!=risk
                assert hit==int(a!=None and (a in (g,risk) or env[0]=='1' and bonus) and not(env[1]=='1' and off))
                assert s[0]==min(E,due)
                assert h==int(hit and a==risk and env[2]=='1')
                due=192*h
                rent,route,bit,eligible,query,tag,hold,signal,changed,mask,alert=ob
                assert (not query and tag==-1) or (query and tag in (0,1,2))
                assert not query or not hit or eligible
                assert not query or not hit or (tag==2)==bool(alert)
                assert signal==alert*query and hold==int(not hit and tag==1)
                if eligible:
                    got=arm=='all' or (arm in ('adaptive','masked','inverse') and
                        (coin<.25 or (bit==1 and arm=='adaptive') or (bit==0 and arm=='inverse')))
                    assert query==int(got)
                    if env=='111':
                        m=gated[arm+'_'+str(bit)]
                        m.update(eligible=1,warning=alert,reads=query,read_warn=signal,
                            moves=changed*signal,new_bill=h,more=int(query and coin>=.25),
                            more_warn=int(signal and coin>=.25))
                if arm=='hybrid': assert not (hit and query or mask or route)
                if arm in ('native','reflex'):
                    assert not rent+route+mask+query+s[1]
                base=64*(paid+int(bool(made))+int(bool(shared)))
                fee=s[1]*64+s[2]+rent+route+8*(query+changed)+64*mask
                E+=hit*192-base-fee-s[0]
                stock+=hit-int(bool(made))
                assert e==E>=0 and E//64==eu and bins==stock>=0
                if made and made[0]=='M':
                    assert made[3] in live and made[8]=='01'
                    live.add(made[1])
                    n['turns']+=1
                if gone: live.difference_update(gone)
                n.update(income=hit,base=base,charges=fee,drain=s[0],bills=h,extra_lookup=hit*query,
                   useful=signal,eligible=eligible,available=alert,avoid=changed*signal)
            assert last[0]==min(E,due)
            E-=sum((last[0],last[1]*64,last[2]))
            n.update(cutoff=E,charges=last[1]*64+last[2],drain=last[0],
                ready=int(bool(live) and n['turns']>=2))
            late=False
            for j,r in enumerate(end):
                assert r[0]==131+j and r[2]==int(r[1]==int(d['ef'][j%2]))
                E+=192*r[2]-64*(r[3]+int(bool(r[9]))+int(bool(r[11])))
                stock+=r[2]-int(bool(r[9]))
                assert E>=0 and E//64==r[4] and stock==r[5]
                if r[9]:
                    part=r[9]
                    assert part[3] in live
                    if part[0]=='M': live.add(part[1])
                    elif part[3] not in ('0M','16M'): late=True
                live.difference_update(r[10])
            ef=(pre==list(map(int,d['ef'])) and end[-1][2] and end[-2][2])
            changed=int(pre[1]!=end[-1][1])
            if changed:
                mismatch['between']+=1
                mismatch['expired']+=int(any(p.endswith('R2') for p in end[-2][10]))
                mismatch['good_pre']+=int(pre==list(map(int,d['ef'])))
            n.update(prod=int(late),ef=int(ef),joint=int(ef and late and n['ready']),changed_at_test=changed)
            for k,v in n.items():
                assert int(row[k])==v,(i,arm,env,k,row[k],v)
            checks['records']+=len(records)+len(end)
            checks['paths']+=1
            checks['both_skills']+=int(ef)
            checks['joint']+=n['joint']
    assert next(rows,None)==None and not f.readline()
print(json.dumps(dict(checked=checks,mismatch=mismatch,all_on=gated),indent=2))
