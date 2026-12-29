"""Fixed calendar extension of the original light histories, with paired interventions."""
import csv, gzip, hashlib, json, math, random, statistics, sys
from collections import Counter, deque
from copy import deepcopy
from pathlib import Path
import probe

checked=Counter()
DURATION=35
CYCLES=7
GATES=('native','sham','earned','all')


# Same ledger as check_v3, now E/F indexed by absolute time, preview after 16.
def replay(base,tokens,wallet,trail,lo,goals,gate):
    # Reconstruct the expiry queue and the active E/F read cell independently.
    stock=deque(tokens)
    live={s:deque([list(p[:4])+[list(p[4])] for p in q]) for s,q in base.items()}
    notes=[]
    pre=None
    for j,r in enumerate(trail):
        t,a,hit,paid,e,n,reader,writer,v,item,retired,shared=r
        assert t==lo+j
        k=(t-1)%2
        if j==16:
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


def serial(x):
    return json.dumps(x,separators=(',',':'))


def main(prev,out):
    assert probe.digest(prev/'events.jsonl.gz')=='24ef1171c461a80720d09e4a45a364ae860d8a48e9e0f5d0abda629a12f29fc4'
    out.mkdir()
    H,E=probe.bootstrap(out)
    E.SCRIPT+=('EF'*123)[:245]
    assert len(E.SCRIPT)==425

    class Observer(H.s.Agent):
        def signal(self,a,flow):
            tag,value=super().signal(a,flow)
            if not tag: return tag,value
            w=self.part('W'+str(a))
            assert w.tag==tag
            stop=self.gate=='all' or (self.gate=='earned' and 131<=int(w.raw)<=146)
            return tag,a if stop else value

    def run(b,goal,lo,learn,end):
        rows=E.span(b,'abundant',goal,lo,lo+learn-1)
        ans=[b.act('E'),b.act('F')]
        rows+=E.span(b,'abundant',goal,lo+learn,end)
        return [ans,[H.s.P.pack(r) for r in rows],int(ans==[goal['E'],goal['F']] and rows[learn][3] and rows[learn+1][3])]

    def continue_body(base,mode,goals,builds):
        b=deepcopy(base)
        if mode!='native':
            b.__class__=Observer
            b.gate=mode
        rec=[]
        relevant=[]
        created=dict(builds)
        for j,goal in enumerate(goals):
            start=181+j*DURATION
            raw=probe.parts(b)
            seed=deepcopy(raw)
            stock=list(b.stock)
            wallet=b.balance()
            ans,rows,ok=run(b,goal,start,16,start+34)
            state,queue,money,notes,pre=replay(seed,stock,wallet,rows,start,[goal['E'],goal['F']],mode)
            assert serial(state)==serial(probe.parts(b)) and queue==list(b.stock)
            assert money==b.balance() and pre==ans
            rec.append([ans,rows,ok])
            for p in rows:
                if p[9]: created[p[9][1]]=p[9]
            for t,tag,born,token,change in notes:
                if 131<=token<=146:
                    assert created[tag][4]==str(token)
                    relevant.append([t,tag,born,token,change,created[tag][3]])
        made=[x for x in created.values() if x[0].startswith('W') and 131<=int(x[4])<=146]
        return rec,relevant,made

    starts=[0,1]*256
    random.Random('handoff-v1-80000').shuffle(starts)
    case_rows=[]
    example=None
    with gzip.open(prev/'events.jsonl.gz','rt') as f, (prev/'cases.csv').open() as g, \
         (out/'cases.csv').open('w',newline='') as c, \
         gzip.GzipFile(filename=str(out/'events.jsonl.gz'),mode='wb',mtime=0,compresslevel=2) as log:
        oldcsv=csv.DictReader(g)
        for i,start in enumerate(starts):
            unit=json.loads(next(f))
            ident=400000+i
            assert unit[0]=='unit' and unit[1]['id']==ident
            oldgoal=unit[5]
            rng=random.Random('writer-delay-v1-'+str(ident))
            goals=[]
            for j in range(CYCLES):
                last=goals[-1] if j else oldgoal
                goals.append({k:(last[k]+rng.randrange(1,8))%8 for k in 'EF'})
            for q in probe.ORDERS:
                line=json.loads(next(f))
                old=next(oldcsv)
                assert old['arm']=='light' and old['order']==q and int(old['world'])==ident
                for _ in range(3): next(f); next(oldcsv)
                d,events,cuts,head,stat,stream,bill,pre,tail,b=probe.history(H,E,i,start,q,'light')
                assert serial(['unit',d,events,cuts,head,oldgoal])==serial(unit)
                assert serial(['case',q,'light',stat,stream,bill,probe.parts(b),list(b.stock)])==serial(line[:8])
                target=dict(zip('EF',map(int,d['ef'])))
                first=run(b,target,131,14,146)
                assert serial(first)==serial(line[8]['native'])
                bridge=[H.s.P.pack(r) for r in E.span(b,'abundant',target,147,162)]
                assert serial([bridge,probe.parts(b),list(b.stock)])==serial(line[9:12])
                second=run(b,oldgoal,163,16,180)
                assert serial(second)==serial(line[12]['native'])
                origin=int(old['next_native'])
                assert origin==stat['joint']*second[2]
                builds={p[9][1]:p[9] for p in first[1]+bridge+second[1] if p[9]}
                data={}
                row=dict(world=ident,order=q,prior=origin)
                for mode in GATES:
                    result,used,created=continue_body(b,mode,goals,builds)
                    data[mode]=result
                    row[mode]=int(origin and all(y[2] for y in result))
                    if mode=='native':
                        active=used
                        made=created
                assert data['native']==data['sham']
                assert all(first[1][int(x[4])-131][2] for x in made)
                row.update(formed=int(bool(made)),called=int(bool(active)),changed=int(any(r[4] for r in active)),
                           n_made=len(made),n_calls=len(active),n_edits=sum(r[4] for r in active))
                diff=None
                for j,(x,y) in enumerate(zip(data['native'],data['earned'])):
                    for p,r in zip(x[1],y[1]):
                        if p==r: continue
                        assert p[:4]==r[:4] and p[5:8]==r[5:8] and p[8]!=r[8]
                        assert p[4]+bool(p[11])==r[4]+bool(r[11])
                        note=next(z for z in active if z[0]==p[0])
                        assert note[4] and note[1]==p[7] and r[8]==p[1]
                        diff=dict(note=note,action=p[1],update=p[8],blocked=r[8])
                        break
                    if diff: break
                assert bool(diff)==bool(row['changed'])
                row['chain']=int(row['native'] and not int(old['first_cd']) and not row['earned'])
                row['loss_cycle']=next((j+1 for j,(x,y) in enumerate(zip(data['native'],data['earned'])) if x[2] and not y[2]),0)
                if row['chain'] and not example:
                    assert diff and row['loss_cycle']
                    ex=next((p for p,r in zip(first[1],line[8]['cd'][1]) if p!=r))
                    oldpart=next(r[0][9] for r in stream if r[0][9] and r[0][9][1]==ex[7])
                    intake=first[1][diff['note'][3]-131]
                    assert intake[2]
                    example=dict(id=ident,order=q,early=[oldpart[4],oldpart[3],ex[7],ex[0],ex[1],ex[8]],
                                 receipt=intake[:3],late=diff,loss_cycle=row['loss_cycle'])
                if not case_rows:
                    writer=csv.DictWriter(c,fieldnames=list(row))
                    writer.writeheader()
                writer.writerow(row)
                case_rows.append(row)
                log.write((serial([ident,q,goals,data,active,made])+'\n').encode())
            if (i+1)%64==0: print(i+1,flush=True)
        assert not f.readline() and next(oldcsv,None) is None
    assert len(case_rows)==1024 and checked['ef']==1024*245*4
    def totals(rows):
        return {k:sum(r[k] for r in rows) for k in case_rows[0] if k not in ('world','order','loss_cycle')}
    scores=totals(case_rows)
    detailed={q:totals([r for r in case_rows if r['order']==q]) for q in probe.ORDERS}
    prior=totals([r for r in case_rows if r['prior']])
    assert prior['prior']==751
    delta=[r['native']-r['earned'] for r in case_rows]
    v=[(delta[i]+delta[i+1])/2 for i in range(0,1024,2)]
    mean,se=statistics.mean(v),statistics.stdev(v)/math.sqrt(512)
    flag=bool(mean>=.02 and mean>2.5*se and scores['chain'])
    report=dict(checked=checked,totals=scores,by_order=detailed,prior_passed=prior,
                mean=mean,se=se,loss=delta.count(1),gain=delta.count(-1),support=flag,example=example,
                loss_cycle=Counter(r['loss_cycle'] for r in case_rows if r['chain']))
    (out/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print('complete',len(case_rows))


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
