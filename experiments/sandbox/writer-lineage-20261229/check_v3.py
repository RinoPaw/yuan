"""Read-only ledger and provenance audit. Does not import the simulation."""
import csv, gzip, json, sys, statistics
from pathlib import Path
from collections import Counter, deque

D=Path(sys.argv[1])
arms=('light','birth','hybrid','both')
orders=('010','101')
audit={a:Counter() for a in arms}
example=[]
stock_stats={a:[] for a in arms}
outdir=Path(sys.argv[2])
outdir.mkdir()
checked=Counter()


def cd(rows,last,stat,events,cuts,q):
    wallet=26*64
    stock=deque()
    due=0
    for j,(r,z,o,harm,after,x,ok,mem) in enumerate(rows):
        t,a,hit,paid,e,n,reader,writer,v,item,retired,shared=r
        target,bad,off,lucky,coin,jump=events[j]
        dry=off and q[int(j>=cuts[0])+int(j>=cuts[1])]=='1'
        assert t==17+j and hit==int(a is not None and (a in (target,bad) or lucky) and not dry)
        assert harm==int(hit and a==bad) and z[0]==min(due,wallet)
        due=harm*192
        assert mem==o[0]+(o[13]+z[1])*64+(o[4]+o[12]+z[7])*8+o[11]+z[6]
        wallet+=192*hit-64*(paid+bool(item)+bool(shared))-mem-z[0]-z[2]-o[8]*8
        if hit: stock.append(str(t))
        if item: assert item[4]==stock.popleft()
        assert len(stock)==n and wallet==after>=0 and e==wallet//64
    assert len(rows)==114 and last[0]==min(wallet,due)
    wallet-=last[0]+last[1]*64+last[2]+last[6]+last[7]*8
    assert stat['cutoff']==wallet>=0
    checked['cd']+=len(rows)
    return wallet,list(stock)


def replay(base,tokens,wallet,trail,lo,goals,gate):
    # Reconstruct the expiry queue and the active E/F read cell independently.
    stock=deque(tokens)
    live={s:deque([list(p[:4])+[list(p[4])] for p in q]) for s,q in base.items()}
    notes=[]
    pre=None
    for j,r in enumerate(trail):
        t,a,hit,paid,e,n,reader,writer,v,item,retired,shared=r
        assert t==lo+j
        k=j%2
        if j==len(trail)-2:
            pre=live['R2'][0][-1][:] if live['R2'] else [None,None]
        old=live['R2'][0] if live['R2'] else None
        spare=live['R2'][1] if len(live['R2'])==2 else None
        assert reader==(old[0] if old else None) and a==(old[-1][k] if old else None)
        assert hit==int(a==goals[k])
        if hit:
            stock.append(str(t))
            wallet+=192
        assert paid==int(wallet>=64)
        wallet-=64*paid
        w=live.get('W'+str(a)) if paid and old else None
        if w:
            tag,src,raw,end,values=w[0]
            born=end-48
            raw=int(raw)
            assert writer==tag and tag==str(born)+'W'+str(a)
            assert 0<raw<=born and values==[(a+1)%8,a]
            block=(gate=='all' or (gate=='born' and 131<=born<=146) or
                   (gate=='earned' and 131<=raw<=146) or (gate=='cd' and 17<=raw<=130))
            expected=a if block or (hit and gate!='blind') else (a+1)%8
            assert expected==v
            old[-1][k]=v
            notes.append((t,tag,born,raw,int(a!=v)))
        else:
            assert writer is None and v is None
        if item:
            slot,tag,src,maker,raw,_,code,link,value,fault=item
            assert wallet>=64 and raw==stock.popleft() and tag==str(t)+slot
            assert live['M'][0][0]==maker and code==link=='01'
            rack=live[slot]
            assert len(rack)==1 and rack[0][0]==src and rack[0][3]-t<16
            assert item[5]==value==''.join(map(str,rack[0][-1]))
            rack.append([tag,src,raw,t+48,rack[0][-1][:]])
            wallet-=64
        expired=[]
        for rack in live.values():
            while rack and rack[0][3]<=t: expired.append(rack.popleft()[0])
        assert sorted(retired)==sorted(expired)
        sync=bool(spare and len(live['R2'])==2 and v is not None and v!=a and wallet>=64)
        assert shared==(spare[0] if sync else None)
        if sync:
            spare[-1][k]=v
            wallet-=64
        assert e==wallet//64 and wallet>=0 and n==len(stock)
        checked['ef']+=1
    return {s:list(q) for s,q in live.items()},list(stock),wallet,notes,pre


def assess(base,stock,money,group,lo,targets):
    native=group['native'][1]
    assert group['sham']==group['native']
    got={}
    for gate,(pre,trail,ok) in group.items():
        assert len(trail)==(16 if lo==131 else 18)
        r=replay(base,stock,money,trail,lo,targets,gate)
        assert pre==r[-1] and ok==int(pre==targets and trail[-2][2] and trail[-1][2])
        got[gate]=r
        diff=next((i for i,p in enumerate(trail) if p!=native[i]),None)
        if diff is not None:
            x,y=native[diff],trail[diff]
            assert x[:4]==y[:4] and x[5:8]==y[5:8] and x[8]!=y[8]
            # Field 4 is END energy after any paid relay in field 11.
            # replay() has checked paid, wallet and relay against each ledger.
            assert x[4]+bool(x[11])==y[4]+bool(y[11])
            if x[4]!=y[4]: checked['same_tick_fees']+=1
            assert x[10]==y[10]
            # The write precedes assembly. replay() independently checks BOTH
            # copies against their updated parent. The other fields must match.
            if x[9]!=y[9]:
                u,v=x[9],y[9]
                assert u and v and u[0]==v[0]=='R2'
                assert [k for k in range(10) if u[k]!=v[k]]==[5,8]
                assert u[5][diff%2]==str(x[8]) and v[5][diff%2]==str(y[8])
                checked['same_tick_copies']+=1
        checked['branches']+=1
    return got['native']


with gzip.open(D/'events.jsonl.gz','rt') as f, (D/'cases.csv').open() as g:
    rows=csv.DictReader(g)
    for i in range(512):
        tag,d,events,cuts,head,goal=json.loads(next(f))
        assert tag=='unit' and d['id']==400000+i and head[-1][5:7]==[26,0]
        target=list(map(int,d['ef']))
        other=[goal[k] for k in 'EF']
        assert all(x!=y and 0<=y<=7 for x,y in zip(target,other))
        for q in orders:
            for a in arms:
                tag,seq,arm,stat,stream,last,base,stock,one,bridge,active,tokens,two=json.loads(next(f))
                row=next(rows)
                assert (tag,seq,arm)==('case',q,a)
                assert (int(row['world']),row['order'],row['arm'])==(d['id'],q,a)
                w,t=cd(stream,last,stat,events,cuts,q)
                assert stock==t
                assert stat['ready']==int(bool(base['M']) and sum(bool(x[0][9] and x[0][9][0]=='M') for x in stream)>=2)
                assert set(one)=={'native','sham','born','cd','all'}
                assert set(two)=={'native','sham','born','earned','blind','all'}
                p,s,ew,early,_=assess(base,stock,w,one,131,target)
                assert len(bridge)==16
                act,tok,money,_,_=replay(p,s,ew,bridge,147,target,'native')
                assert active==act and tok==tokens
                _,_,_,late,_=assess(active,tokens,money,two,163,other)
                for gate,(_,trace,ok) in one.items():
                    prod=any(r[9] and r[9][0]!='M' and r[9][3] not in ('0M','16M') for r in trace)
                    assert int(row['first_'+gate])==int(prod and ok and stat['ready'])
                assert int(row['joint'])==stat['joint']==int(row['first_native'])
                for gate,(_,trace,ok) in two.items():
                    assert int(row['next_'+gate])==stat['joint']*ok
                C=audit[a]
                C.update({k:int(v) for k,v in row.items() if k not in ('world','order','arm')})
                C['paths']+=1
                builds={r[9][1]:r[9] for r in [x[0] for x in stream]+one['native'][1]+bridge+two['native'][1] if r[9]}
                for phase,records in [('first',early),('next',late)]:
                    for gate in (['born','cd'] if phase=='first' else ['born','earned']):
                        def selected(t,raw):
                            return 131<=t<=146 if gate=='born' else (17<=raw<=130 if gate=='cd' else 131<=raw<=146)
                        rel=[r for r in records if selected(r[2],r[3])]
                        name=phase+'_'+gate
                        C[name+'_called']+=bool(rel)
                        C[name+'_changed']+=any(r[-1] for r in rel)
                        eligible=[u for u in builds.values() if u[0].startswith('W') and
                                  int(u[1].split('W')[0])<=(146 if phase=='first' else 180)
                                  and selected(int(u[1].split('W')[0]),int(u[4]))]
                        C[name+'_made']+=bool(eligible)
                        if int(row[phase+'_native'])!=int(row[name]):
                            assert any(r[-1] for r in rel)
                chain=int(row['next_native']) and not int(row['first_cd']) and not int(row['next_earned'])
                assert int(row['chain'])==int(chain)
                assert int(row['chain_blind'])==int(chain and not int(row['next_blind']))
                if stat['joint']:
                    bk=list(one['native'][1])+bridge+list(two['native'][1])
                    uses=[(r[0],int(r[9][4]),r[9][0]) for r in bk if r[9]]
                    actual=sum(131<=t<=146 for t,raw,slot in uses)
                    old_only=int(all(raw<=130 for t,raw,slot in uses))
                    used=int(any(131<=raw<=146 for t,raw,slot in uses))
                    C['joint_with_old_supply_only']+=old_only
                    C['joint_used_ef_token']+=used
                    C['joint_made_w_from_ef']+=int(any(slot.startswith('W') and 131<=raw<=146
                                                         for t,raw,slot in uses))
                    C['joint_called_w_from_ef']+=int(any(131<=r[3]<=146 for r in late))
                    C['joint_changed_w_from_ef']+=int(any(131<=r[3]<=146 and r[-1] for r in late))
                    C['joint_ef_intake']+=sum(r[2] for r in one['native'][1])
                    C['joint_ef_spent']+=sum(131<=raw<=146 for t,raw,slot in uses)
                    C['joint_made_window']+=actual
                    C['joint_made_window_cd']+=sum(131<=t<=146 and 17<=raw<=130 for t,raw,slot in uses)
                    C['joint_made_window_w']+=sum(131<=t<=146 and slot.startswith('W') for t,raw,slot in uses)
                    C['joint_made_window_w_cd']+=sum(131<=t<=146 and 17<=raw<=130 and slot.startswith('W') for t,raw,slot in uses)
                    assert [raw for _,raw,_ in uses[:len(stock)]]==list(map(int,stock[:len(uses)]))
                    stock_stats[a].append((len(stock),len(uses),len(stock)-len(uses)))
                if a=='light' and int(row['next_native']) and not int(row['first_cd']) and not int(row['next_born']) and not example:
                    for group,gate,records in [(one,'cd',early),(two,'born',late)]:
                        diff=next(j for j,x in enumerate(group['native'][1]) if x!=group[gate][1][j])
                        r=group['native'][1][diff]
                        item=builds[r[7]]
                        example.append(dict(id=d['id'],order=q,gate=gate,token=item[4],maker=item[3],
                                            writer=r[7],at=r[0],action=r[1],value=r[8],
                                            blocked=group[gate][1][diff][8]))
        if (i+1)%128==0: print(i+1,flush=True)
    assert not f.readline() and next(rows,None) is None
summary=json.loads((D/'summary.json').read_text())
for a in arms:
    for k,v in summary[a]['counts'].items(): assert audit[a][k]==v
assert checked['cd']==4096*114 and checked['ef']==4096*(16*5+16+18*6)
assert checked['branches']==4096*11
report={}
for a,stats in stock_stats.items():
    report[a]={k:[min(x),statistics.median(x),max(x)] for k,x in
               zip(('stock_130','assembly_131_180','initial_minus_uses'),zip(*stats))}
(outdir/'audit.json').write_text(json.dumps(dict(counts=audit,checked=checked,example=example,inventory=report),indent=2)+'\n')
print('verified',dict(checked))
